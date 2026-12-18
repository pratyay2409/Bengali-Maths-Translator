"""Run a local two-example LoRA experiment without modifying the step-100 export."""

import argparse
import json
from pathlib import Path

from app import GENERATION, load_local_model
from IndicTransToolkit import IndicProcessor
from peft import LoraConfig, PeftModel, TaskType, get_peft_model
import torch


PAIRS = [
    ("Solve the equation for x.", "x এর জন্য সমীকরণটি সমাধান করুন।"),
    ("Solve the equation for y.", "y এর জন্য সমীকরণটি সমাধান করুন।"),
]
PROBE = "Solve the equation for z."
LEARNING_RATE = 0.001


def encode_pairs(tokenizer):
    processor = IndicProcessor(inference=False)
    english, bengali = zip(*PAIRS)
    sources = processor.preprocess_batch(list(english), src_lang="eng_Latn", tgt_lang="ben_Beng")
    targets = processor.preprocess_batch(list(bengali), src_lang="ben_Beng", tgt_lang="eng_Latn", is_target=True)
    features = []
    for source, target in zip(sources, targets, strict=True):
        inputs = tokenizer(source, return_tensors="pt")
        with tokenizer.as_target_tokenizer():
            labels = tokenizer(target, return_tensors="pt")["input_ids"]
        features.append({
            "input_ids": inputs["input_ids"],
            "attention_mask": inputs["attention_mask"],
            "labels": labels,
        })
    return features


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--steps", type=int, default=32)
    args = parser.parse_args()
    if args.steps < 1:
        parser.error("--steps must be positive")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    torch.manual_seed(42)
    torch.set_num_threads(4)
    base, tokenizer, translate, _ = load_local_model(args.model.resolve())
    base.config.use_cache = False
    base.set_label_smoothing(0.0)
    features = encode_pairs(tokenizer)
    inputs = [source for source, _ in PAIRS] + [PROBE]
    generation = {**GENERATION, "max_new_tokens": 48}
    before = [translate(base, tokenizer, source, generation) for source in inputs]
    print(json.dumps({"baseline": before}, ensure_ascii=False), flush=True)

    config = LoraConfig(
        task_type=TaskType.SEQ_2_SEQ_LM, r=8, lora_alpha=16, lora_dropout=0.0,
        bias="none", target_modules=["q_proj", "v_proj"],
    )
    model = get_peft_model(base, config)
    trainable = [parameter for parameter in model.parameters() if parameter.requires_grad]
    if not trainable or any(
        "lora_" not in name for name, parameter in model.named_parameters() if parameter.requires_grad
    ):
        raise RuntimeError("Expected only LoRA parameters to be trainable.")
    optimizer = torch.optim.AdamW(trainable, lr=LEARNING_RATE)
    losses = []
    model.train()
    for step in range(args.steps):
        optimizer.zero_grad(set_to_none=True)
        loss = model(**features[step % len(features)], use_cache=False).loss
        if not torch.isfinite(loss):
            raise RuntimeError(f"Non-finite loss at update {step + 1}.")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(trainable, 1.0, error_if_nonfinite=True)
        optimizer.step()
        losses.append(loss.item())
        if step == 0 or (step + 1) % 4 == 0 or step + 1 == args.steps:
            print(f"Update {step + 1}/{args.steps}: loss {loss.item():.4f}", flush=True)

    if not any(torch.count_nonzero(parameter).item() for name, parameter in model.named_parameters()
               if "lora_B" in name):
        raise RuntimeError("No LoRA update was recorded.")
    model.save_pretrained(output / "adapter", safe_serialization=True)
    del model, base, optimizer, trainable, loss
    load_local_model.clear()
    base, _, _, _ = load_local_model(args.model.resolve())
    reloaded = PeftModel.from_pretrained(base, output / "adapter", is_trainable=False).eval()
    after = [translate(reloaded, tokenizer, source, generation) for source in inputs]
    results = {
        "optimizer_updates": args.steps,
        "learning_rate": LEARNING_RATE,
        "seed": 42,
        "training_losses": losses,
        "training_examples": [
            {"english": source, "target": target, "before": old, "after": new, "exact": target == new}
            for (source, target), old, new in zip(PAIRS, before[:2], after[:2], strict=True)
        ],
        "unseen_probe": {"english": PROBE, "before": before[-1], "after": after[-1]},
    }
    (output / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
