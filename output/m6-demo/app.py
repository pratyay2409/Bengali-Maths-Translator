"""Local Streamlit translator for English text and reviewed PDF text."""

import csv
from html import escape
from io import BytesIO
import os
from pathlib import Path
import re
import runpy
from threading import Lock

import streamlit as st

# Hugging Face reads its offline settings when imported.
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"

import torch
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from safetensors import safe_open
from safetensors.torch import load_file, load_model
from transformers import AutoConfig, AutoModelForSeq2SeqLM, AutoTokenizer, GenerationConfig

from scripts.baseline import MATH_SPANS


EXAMPLE = "Use $x = 2$ to find the value of $(8x^2 + 2x + 4)/(2x)$."
MODEL_DIR = Path(
    os.environ.get("BENGALI_MATH_MODEL_DIR", Path(__file__).parent / "models" / "merged")
).expanduser().resolve()
MARKER_PREFIX = "https://mathslot.invalid/"
MARKER = re.compile(r"https://mathslot\.invalid/[a-z]+")
EQUATION_LINE = re.compile(r"(?m)^([ \t]*\$[^$\r\n]+\$[ \t]*)(?=\r?$)")
QUESTION_NUMBER = r"[0-9]+[.)][ \t]+"
QUESTION_START = re.compile(rf"(?m)(?=^[ \t]*{QUESTION_NUMBER})")
SOLVE_FOR = re.compile(r"Solve the equation for (\$[A-Za-z]\$|[A-Za-z])\.?", re.IGNORECASE)
LIKE_TERMS = re.compile(r"\blike\s+terms\b", re.IGNORECASE)
LIKE_TERMS_VARIANTS = re.compile(r"(?:সমশব্দ|অনুরূপ পদ)(গুলিকে|গুলোকে|গুলি|গুলো)?")
GLOSSARY_PATH = Path(__file__).with_name("data") / "glossary_draft.csv"
GENERATION = {"num_beams": 5, "max_new_tokens": 256, "use_cache": False}


def load_indictrans_weights(model, weights):
    head = "lm_head.weight"
    decoder = "model.decoder.embed_tokens.weight"
    with safe_open(weights, framework="pt", device="cpu") as checkpoint:
        keys = checkpoint.keys()
    if model.model.decoder.embed_tokens.weight is model.lm_head.weight and head in keys and decoder in keys:
        # The original export serializes both names of this tied parameter.
        state = load_file(weights, device="cpu")
        if not torch.equal(state[head], state[decoder]):
            raise ValueError("The tied decoder and output weights differ in the checkpoint.")
        model.load_state_dict(state, strict=True)
    else:
        load_model(model, str(weights), strict=True, device="cpu")


@st.cache_resource(show_spinner=False)
def load_local_model(model_dir, helper_path=None):
    weights = model_dir / "model.safetensors"
    if not weights.is_file():
        raise FileNotFoundError(f"Set BENGALI_MATH_MODEL_DIR to the exported model folder. No weights found in {model_dir}")

    local = {"local_files_only": True, "trust_remote_code": True}
    tokenizer = AutoTokenizer.from_pretrained(model_dir, **local)
    config = AutoConfig.from_pretrained(model_dir, **local)
    with torch.device("cpu"):
        model = AutoModelForSeq2SeqLM.from_config(
            config, trust_remote_code=True, attn_implementation="eager", dtype=torch.float32
        )
    load_indictrans_weights(model, weights)
    model.generation_config = GenerationConfig.from_pretrained(model_dir, local_files_only=True)
    model.eval()
    translate = runpy.run_path(str(helper_path or model_dir / "inference_helpers.py"))["translate"]
    return model, tokenizer, translate, Lock()


def translate_with_markers(source, model_dir=MODEL_DIR):
    parts = MATH_SPANS.split(source)
    if any("$" in part for part in parts[::2]):
        raise ValueError("Use a matching pair of $ marks around each formula on the same line.")
    if "mathslot.invalid" in source.lower():
        raise ValueError("Remove mathslot.invalid from the input. The app uses it for formula markers.")

    markers = {}
    for index, position in enumerate(range(1, len(parts), 2)):
        label = chr(ord("a") + index % 26) * (1 + index // 26)
        marker = MARKER_PREFIX + label
        markers[marker] = parts[position]
        parts[position] = marker
    # Keep sentence punctuation outside the URL so the processor can restore it separately.
    masked = re.sub(r"(https://mathslot\.invalid/[a-z]+)([.,!?])", r"\1 \2", "".join(parts))
    model, tokenizer, translate, lock = load_local_model(model_dir)
    # The exported helper temporarily switches the shared tokenizer into target mode.
    with lock:
        translated = translate(model, tokenizer, masked, GENERATION)
    if sorted(MARKER.findall(translated)) != sorted(markers):
        raise ValueError("A formula marker changed during translation. Try a shorter input.")
    result = MARKER.sub(lambda match: markers[match[0]], translated)
    if sorted(MATH_SPANS.findall(result)) != sorted(markers.values()):
        raise ValueError("The translated formula spans could not be verified. Try a shorter input.")
    return result


def apply_like_terms_glossary(source, translated):
    if not LIKE_TERMS.search(MATH_SPANS.sub(" ", source)):
        return translated

    with GLOSSARY_PATH.open(encoding="utf-8-sig", newline="") as glossary:
        approved_term = next(
            row["bengali"] for row in csv.DictReader(glossary)
            if row["english"] == "like terms" and row["review_status"] == "approved"
        )
    endings = {"গুলিকে": "গুলোকে", "গুলি": "গুলো"}
    parts = MATH_SPANS.split(translated)
    for index in range(0, len(parts), 2):
        parts[index] = LIKE_TERMS_VARIANTS.sub(
            lambda match: approved_term + endings.get(match[1], match[1] or ""),
            parts[index],
        )
    return "".join(parts)


def translate_prose(segment, model_dir):
    chunks = QUESTION_START.split(segment)
    for index, chunk in enumerate(chunks):
        if not chunk.strip():
            continue
        start = len(chunk) - len(chunk.lstrip())
        end = len(chunk.rstrip())
        number = re.match(QUESTION_NUMBER, chunk[start:])
        if number:
            start += number.end()
        if start >= end:
            continue
        source = chunk[start:end]
        solve_for = SOLVE_FOR.fullmatch(source)
        if solve_for:
            bengali = f"{solve_for[1]} এর জন্য সমীকরণটি সমাধান করুন।"
        else:
            bengali = apply_like_terms_glossary(source, translate_with_markers(source, model_dir))
        chunks[index] = chunk[:start] + bengali + chunk[end:]
    return "".join(chunks)


def translate_document(source, model_dir=MODEL_DIR):
    # Copy reviewed equation lines directly, keeping their line breaks and position.
    parts = EQUATION_LINE.split(source)
    parts[::2] = [translate_prose(segment, model_dir) for segment in parts[::2]]
    return "".join(parts)


def extract_pdf_text(content):
    reader = PdfReader(BytesIO(content))
    if reader.is_encrypted:
        raise ValueError("Upload an unlocked PDF.")
    if len(reader.pages) != 1:
        raise ValueError("Upload a PDF containing exactly one page.")
    extracted = reader.pages[0].extract_text().strip()
    if not extracted:
        raise ValueError("This page has no extractable text. Use a text-based PDF or paste the text.")
    return extracted


def load_pdf_preview():
    st.session_state.pop("result", None)
    st.session_state.pop("pdf_error", None)
    st.session_state.pdf_source = ""
    document = st.session_state.pdf_upload
    if document is None:
        return
    try:
        st.session_state.pdf_source = extract_pdf_text(document.getvalue())
    except PdfReadError:
        st.session_state.pdf_error = "This file could not be read as a PDF."
    except ValueError as error:
        st.session_state.pdf_error = str(error)


def passage(text, element_id, language):
    parts = MATH_SPANS.split(text)
    content = "".join(
        escape(part) if index % 2 == 0 else f'<span class="formula">{escape(part[1:-1])}</span>'
        for index, part in enumerate(parts)
    )
    st.html(f'<p id="{element_id}" lang="{language}" class="passage">{content}</p>')


def main():
    st.set_page_config(page_title="Bengali Maths Translator", layout="wide")
    st.html("""
        <style>
        .block-container { max-width: 70rem; }
        .passage {
            white-space: pre-wrap;
            overflow-wrap: anywhere;
            font-size: 1.2rem;
            line-height: 1.85;
            margin: 0;
        }
        .passage[lang="bn"] { font-family: "Nirmala UI", "Noto Sans Bengali", "Vrinda", sans-serif; }
        .formula {
            font-family: Consolas, monospace;
            background: color-mix(in srgb, currentColor 10%, transparent);
            border-radius: .2em;
            padding: .1em .2em;
        }
        </style>
        """)
    st.title("Bengali Maths Translator")
    st.caption("Local model · CPU")
    mode = st.radio(
        "Input source", ("Text", "PDF"), horizontal=True,
        on_change=lambda: st.session_state.pop("result", None),
    )
    if mode == "PDF":
        document = st.file_uploader(
            "One-page PDF", type="pdf", key="pdf_upload", on_change=load_pdf_preview
        )
        if document is None:
            return
        if "pdf_error" in st.session_state:
            st.error(st.session_state.pdf_error)
            return
        st.info(
            "Compare this text with the original PDF. Correct any reordered text or missing math, "
            "then wrap each formula in $ signs. Put a standalone equation on its own line."
        )
    with st.form("translate-input"):
        if mode == "PDF":
            source = st.text_area("Extracted English text", key="pdf_source", height=230)
        else:
            source = st.text_area(
                "English input", value=EXAMPLE, height=110,
                help="Mark formulas with $...$ to preserve their exact text.",
            )
        submitted = st.form_submit_button("Translate", type="primary")

    if submitted:
        st.session_state.pop("result", None)
        source = source.strip()
        if not source:
            st.error("Enter English text to translate.")
        else:
            try:
                with st.spinner("Translating on the laptop CPU…"):
                    st.session_state.result = (source, translate_document(source))
            except (OSError, RuntimeError, ValueError) as error:
                st.error(str(error))

    if "result" in st.session_state:
        original, translated = st.session_state.result
        english, bengali = st.columns(2)
        with english:
            st.subheader("English source")
            passage(original, "english-result", "en")
        with bengali:
            st.subheader("Bengali translation")
            passage(translated, "bengali-result", "bn")
            plain_text = MATH_SPANS.sub(lambda match: match[0][1:-1], translated)
            st.download_button(
                "Download Bengali text",
                data=(plain_text + "\n").encode("utf-8"),
                file_name="bengali-translation.txt",
                mime="text/plain;charset=utf-8",
                on_click="ignore",
            )


if __name__ == "__main__":
    main()
