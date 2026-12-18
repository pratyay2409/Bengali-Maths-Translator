"""Run the M5 comparison locally. The default run uses two development examples."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import random
import re
from time import perf_counter
import unicodedata

from scripts.baseline import MATH_SPANS, ROOT


EXPORT_RECEIPT = ROOT.parent / "results/lora_inference_exports/2026-12-17/export_verification.json"
GLOSSARY = ROOT / "data/glossary_draft.csv"
MATH_WORD_CHARS = r"A-Za-z0-9_⁰¹²³⁴⁵⁶⁷⁸⁹"
SYSTEMS = {
    "A": "Original IndicTrans2, direct translation",
    "B": "Verified step-100 IndicTrans2, direct translation",
    "C": "Same step-100 model with the Streamlit math and terminology rules",
}


def digest(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def plain(text):
    return MATH_SPANS.sub(lambda match: match[0][1:-1], text)


def metric_text(text):
    return " ".join(unicodedata.normalize("NFC", plain(text)).split())


def exact_formula_counts(source, prediction):
    """Count literal math occurrences once each, independent of Bengali word order."""
    spans = [span[1:-1] for span in MATH_SPANS.findall(source)]
    candidate = plain(prediction)
    matched = 0
    for span in sorted(spans, key=len, reverse=True):
        pattern = rf"(?<![{MATH_WORD_CHARS}]){re.escape(span)}(?![{MATH_WORD_CHARS}])"
        hit = re.search(pattern, candidate)
        if hit:
            matched += 1
            candidate = candidate[:hit.start()] + "\0" * len(span) + candidate[hit.end():]
    return matched, len(spans)


def load_examples(path, split):
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows or any(
        row.get("split") != split or row.get("review_status") != "approved"
        or not all(row.get(key, "").strip() for key in ("id", "source_id", "english", "bengali"))
        for row in rows
    ):
        raise ValueError(f"Expected approved {split} examples with a source and Bengali reference.")
    if len({row["id"] for row in rows}) != len(rows):
        raise ValueError("Duplicate example IDs.")
    if split == "test" and len(rows) != 15:
        raise ValueError("M5 requires the complete, approved set of 15 private test pairs.")
    return rows if split == "test" else rows[:2]


def run_system(system, rows, model_dir, helper_path, generation):
    from app import load_local_model, translate_document

    if helper_path:
        model, tokenizer, translate, _ = load_local_model(model_dir, helper_path)
    else:
        model, tokenizer, translate, _ = load_local_model(model_dir)
    output = []
    for row in rows:
        print(f"{system} {row['id']}", flush=True)
        start = perf_counter()
        error = ""
        if system == "C":
            try:
                prediction = translate_document(row["english"], model_dir)
            except ValueError as exc:
                prediction = ""
                error = str(exc)
        else:
            prediction = translate(model, tokenizer, plain(row["english"]), generation)
        seconds = perf_counter() - start
        matched, total = exact_formula_counts(row["english"], prediction)
        output.append({
            "id": row["id"], "source_id": row["source_id"], "system": system,
            "english": row["english"], "reference": row["bengali"],
            "prediction": prediction, "seconds": round(seconds, 4),
            "formula_matches": matched, "formula_total": total, "error": error,
        })
    return output


def score(rows):
    from sacrebleu.metrics import BLEU, CHRF

    references = [[metric_text(row["reference"]) for row in rows]]
    predictions = [metric_text(row["prediction"]) for row in rows]
    bleu, chrf = BLEU(tokenize="intl"), CHRF(word_order=2)
    bleu_score = bleu.corpus_score(predictions, references).score
    chrf_score = chrf.corpus_score(predictions, references).score
    return {
        "bleu": {"score": bleu_score, "signature": str(bleu.get_signature())},
        "chrf_plus_plus": {"score": chrf_score, "signature": str(chrf.get_signature())},
        "formula_matches": sum(row["formula_matches"] for row in rows),
        "formula_total": sum(row["formula_total"] for row in rows),
        "formula_items_exact": sum(
            row["formula_matches"] == row["formula_total"] for row in rows if row["formula_total"]
        ),
        "items_with_formulas": sum(bool(row["formula_total"]) for row in rows),
        "mean_seconds": sum(row["seconds"] for row in rows) / len(rows),
        "rejected": sum(bool(row["error"]) for row in rows),
    }


def save_csv(path, rows):
    with path.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def save_blind_review(run_dir, examples, predictions):
    rng = random.Random(42)
    reviews, key = [], []
    for example in examples:
        candidates = [row for row in predictions if row["id"] == example["id"]]
        rng.shuffle(candidates)
        for index, row in enumerate(candidates, start=1):
            candidate = f"{row['id']}-{index}"
            reviews.append({
                "candidate": candidate, "english": plain(row["english"]),
                "reference": plain(row["reference"]), "translation": plain(row["prediction"]),
                "meaning_1_to_5": "", "fluency_1_to_5": "", "terminology_1_to_5": "",
                "math_notes": "", "review_notes": "",
            })
            key.append({"candidate": candidate, "system": row["system"]})
    save_csv(run_dir / "human_review.csv", reviews)
    save_csv(run_dir / "blind_key.csv", key)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--approved-test-run", action="store_true",
                        help="Run the complete private split only after explicit approval.")
    parser.add_argument("--merged-model", type=Path, required=True)
    parser.add_argument("--base-snapshot", type=Path, help="The pinned original Hugging Face snapshot directory.")
    args = parser.parse_args()

    if args.split == "test" and (not args.approved_test_run or not args.base_snapshot):
        parser.error("The private split requires --approved-test-run and --base-snapshot.")
    if args.approved_test_run and args.split != "test":
        parser.error("--approved-test-run is only valid with --split test.")

    receipt = json.loads(EXPORT_RECEIPT.read_text(encoding="utf-8"))
    merged = args.merged_model.resolve()
    merged_hash = digest(merged / "model.safetensors")
    if merged_hash != receipt["merged_weights_sha256"]:
        raise ValueError("Merged weights do not match the verified step-100 export.")
    configs = {"B": merged, "C": merged}
    weight_hashes = {"B": merged_hash, "C": merged_hash}
    if args.base_snapshot:
        base = args.base_snapshot.resolve()
        if base.name != receipt["revision"]:
            raise ValueError(f"Use the original snapshot named {receipt['revision']}.")
        base_hash = digest(base / "model.safetensors")
        if base_hash == merged_hash:
            raise ValueError("System A requires the original model weights.")
        configs = {"A": base, **configs}
        weight_hashes["A"] = base_hash

    dataset = ROOT / "data" / {
        "dev": "m2_development_reviewed.csv", "test": "m2_test_reviewed.csv",
    }[args.split]
    examples = load_examples(dataset, args.split)

    from app import GENERATION, load_local_model
    import torch

    if GENERATION != receipt["generation"]:
        raise ValueError("Evaluation settings differ from the verified export.")
    torch.set_num_threads(4)
    predictions, scores = [], {}
    for system, model_dir in configs.items():
        helper_path = merged / "inference_helpers.py" if system == "A" else None
        rows = run_system(system, examples, model_dir, helper_path, GENERATION)
        predictions.extend(rows)
        scores[system] = score(rows)
        if system == "A":
            load_local_model.clear()

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    run_dir = ROOT / "outputs" / "m5" / f"{args.split}-{stamp}"
    run_dir.mkdir(parents=True, exist_ok=False)
    save_csv(run_dir / "predictions.csv", predictions)
    save_blind_review(run_dir, examples, predictions)
    summary = {
        "split": args.split, "count": len(examples),
        "example_ids": [row["id"] for row in examples],
        "source_ids": sorted({row["source_id"] for row in examples}),
        "dataset_sha256": digest(dataset), "base_revision": receipt["revision"],
        "weights_sha256": weight_hashes, "generation": GENERATION,
        "app_sha256": digest(ROOT / "app.py"), "glossary_sha256": digest(GLOSSARY),
        "evaluator_sha256": digest(Path(__file__)),
        "inference_helper_sha256": digest(merged / "inference_helpers.py"),
        "python": platform.python_version(),
        "versions": {name: version(name) for name in ("sacrebleu", "torch", "transformers", "indictranstoolkit")},
        "device": "cpu", "cpu_threads": torch.get_num_threads(),
        "systems": {system: SYSTEMS[system] for system in configs},
        "scores": scores,
    }
    (run_dir / "scores.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {args.split} evaluation to {run_dir}")


if __name__ == "__main__":
    main()
