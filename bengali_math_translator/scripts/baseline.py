import argparse
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
from time import perf_counter


MODEL = "ai4bharat/indictrans2-en-indic-dist-200M"
ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "data" / "demo.csv"
MATH_SPANS = re.compile(r"(\$[^$\n]+\$)")


def translate_with_math(text, translate):
    parts = MATH_SPANS.split(text)
    for index in range(0, len(parts), 2):
        part = parts[index]
        if part.strip():
            leading = len(part) - len(part.lstrip())
            trailing = len(part) - len(part.rstrip())
            end = len(part) - trailing
            parts[index] = part[:leading] + translate(part.strip()) + part[end:]
    return "".join(parts)


def load_translator(revision):
    import torch
    from IndicTransToolkit import IndicProcessor
    from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=revision, trust_remote_code=True)
    model = AutoModelForSeq2SeqLM.from_pretrained(
        MODEL, revision=revision, trust_remote_code=True, attn_implementation="eager"
    ).to(device).eval()
    processor = IndicProcessor(inference=True)

    def translate(text):
        batch = processor.preprocess_batch(
            [text], src_lang="eng_Latn", tgt_lang="ben_Beng", visualize=False
        )
        inputs = tokenizer(batch, return_tensors="pt").to(device)
        if inputs["input_ids"].shape[-1] > 256:
            raise ValueError("Baseline example exceeds the 256-token input budget.")
        with torch.inference_mode():
            # This checkpoint's decoder expects a legacy cache layout.
            generated = model.generate(**inputs, num_beams=5, max_new_tokens=256, use_cache=False)
        decoded = tokenizer.batch_decode(generated, skip_special_tokens=True)
        prediction = processor.postprocess_batch(decoded, lang="ben_Beng")[0]
        if not prediction.strip():
            raise RuntimeError("The model returned an empty translation.")
        return prediction

    return translate, device


def main():
    parser = argparse.ArgumentParser(description="Run the IndicTrans2 Bengali maths baseline.")
    parser.add_argument("--protect-math", action="store_true")
    parser.add_argument("--output", type=Path, default=ROOT / "outputs" / "baseline_review.csv")
    parser.add_argument("--revision", default="main")
    args = parser.parse_args()

    from huggingface_hub import HfApi
    import torch

    started = datetime.now(timezone.utc)
    revision = HfApi().model_info(MODEL, revision=args.revision).sha
    if not revision:
        raise RuntimeError("Could not resolve the checkpoint revision.")
    load_start = perf_counter()
    translate, device = load_translator(revision)
    load_seconds = perf_counter() - load_start
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()

    results = []
    with DEMO.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            print(f"Translating {row['id']}", flush=True)
            start = perf_counter()
            if args.protect_math:
                prediction = translate_with_math(row["english"], translate)
            else:
                prediction = translate(row["english"])
            results.append({
                **row,
                "prediction": prediction,
                "seconds": round(perf_counter() - start, 3),
                "corrected_reference": "",
                "review_notes": "",
            })

    output = args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    receipt = output.with_suffix(".json")
    packages = output.with_name(output.stem + "_pip_freeze.txt")
    if any(path.exists() for path in (output, receipt, packages)):
        output_dir = output.parent / "runs" / started.strftime("%Y%m%dT%H%M%S%fZ")
        output_dir.mkdir(parents=True)
        output, receipt, packages = (output_dir / path.name for path in (output, receipt, packages))

    metadata = {
        "model": MODEL,
        "revision": revision,
        "started_utc": started.isoformat(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "torch": str(torch.__version__),
        "transformers": version("transformers"),
        "indictranstoolkit": version("indictranstoolkit"),
        "device": torch.cuda.get_device_name(0) if device == "cuda" else device,
        "peak_cuda_allocated_bytes": torch.cuda.max_memory_allocated() if device == "cuda" else None,
        "model_load_seconds": round(load_seconds, 3),
        "translation_seconds": round(sum(row["seconds"] for row in results), 3),
        "sample_count": len(results),
        "demo_sha256": hashlib.sha256(DEMO.read_bytes()).hexdigest(),
        "protect_math": args.protect_math,
        "generation": {"num_beams": 5, "max_new_tokens": 256, "use_cache": False},
    }
    packages.write_bytes(subprocess.check_output([sys.executable, "-m", "pip", "freeze"]))
    receipt.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    with output.open("x", encoding="utf-8-sig", newline="") as destination:
        writer = csv.DictWriter(destination, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    print(output.resolve())


if __name__ == "__main__":
    main()
