"""Local Streamlit preview for the exported IndicTrans2 model."""

from html import escape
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
from safetensors.torch import load_model
from transformers import AutoConfig, AutoModelForSeq2SeqLM, AutoTokenizer, GenerationConfig

from scripts.baseline import MATH_SPANS


EXAMPLE = "Use $x = 2$ to find the value of $(8x^2 + 2x + 4)/(2x)$."
MODEL_DIR = Path(
    os.environ.get("BENGALI_MATH_MODEL_DIR", Path(__file__).parent / "models" / "merged")
).expanduser().resolve()
MARKER_PREFIX = "https://mathslot.invalid/"
MARKER = re.compile(r"https://mathslot\.invalid/[a-z]+")
GENERATION = {"num_beams": 5, "max_new_tokens": 256, "use_cache": False}


@st.cache_resource(show_spinner=False)
def load_local_model(model_dir):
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
    load_model(model, str(weights), strict=True, device="cpu")
    model.generation_config = GenerationConfig.from_pretrained(model_dir, local_files_only=True)
    model.eval()
    translate = runpy.run_path(str(model_dir / "inference_helpers.py"))["translate"]
    return model, tokenizer, translate, Lock()


def translate_with_markers(source):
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
    model, tokenizer, translate, lock = load_local_model(MODEL_DIR)
    # The exported helper temporarily switches the shared tokenizer into target mode.
    with lock:
        translated = translate(model, tokenizer, masked, GENERATION)
    if sorted(MARKER.findall(translated)) != sorted(markers):
        raise ValueError("A formula marker changed during translation. Try a shorter input.")
    result = MARKER.sub(lambda match: markers[match[0]], translated)
    if sorted(MATH_SPANS.findall(result)) != sorted(markers.values()):
        raise ValueError("The translated formula spans could not be verified. Try a shorter input.")
    return result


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
        [data-testid="stAppViewContainer"] { background: #f5f3ed; color: #252724; }
        [data-testid="stTextArea"] [data-testid="stWidgetLabel"],
        [data-testid="stTextArea"] [data-testid="stWidgetLabel"] p { color: #252724; }
        [data-testid="stTextAreaRootElement"] {
            background-color: #fffefa;
            border-color: #747b75;
        }
        [data-testid="stTextArea"] textarea {
            background-color: #fffefa;
            color: #252724;
            caret-color: #252724;
        }
        [data-testid="stTextAreaRootElement"]:focus-within {
            border-color: #245644;
            box-shadow: 0 0 0 2px #245644;
        }
        h1 { font-family: Georgia, serif; }
        .passage {
            white-space: pre-wrap;
            overflow-wrap: anywhere;
            font-size: 1.2rem;
            line-height: 1.85;
            margin: 0;
        }
        .passage[lang="bn"] { font-family: "Nirmala UI", "Noto Sans Bengali", "Vrinda", sans-serif; }
        .formula { font-family: Consolas, monospace; background: #e3ede4; border-radius: .2em; padding: .1em .2em; }
        </style>
        """)
    st.title("Bengali Maths Translator")
    st.caption("Local model · CPU")
    with st.form("translate-input"):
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
                    st.session_state.result = (source, translate_with_markers(source))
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
