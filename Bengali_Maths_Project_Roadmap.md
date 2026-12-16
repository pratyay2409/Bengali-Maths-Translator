# Roadmap and progress tracker

Owner: Pratyay Samanta · Solo M.Tech project · 3–4 hours/day · Target: 24 December 2026 (IST).

Scope: Class 8 algebraic expressions, simple linear equations and related word problems;
clear Bengali, reviewed terminology, equation preservation; text input and short text-based PDFs.
Train in Colab; deliver a local application. Scanned documents, original PDF layout reconstruction,
fiction, and automated translation-error flagging are excluded from the first version.

Status: [x] completed; [ ] pending. Code prepared does not mean model behaviour is verified.

| Milestone | Dates (December 2026) | Where | Completion evidence | Status |
| --- | --- | --- | --- | --- |
| M0: Project foundation | 2–3 | Workspace + Colab | Starter files, setup instructions, local checks; Colab environment verified | Complete on Colab CPU |
| M1: Baseline | 3–5 | Colab | Successful model load; outputs, elapsed time, environment and checkpoint revision saved | Complete on Colab CPU |
| M2: Dataset and glossary | 5–10 | Laptop + Colab | Reviewed pairs, sources/permissions, glossary; book-group train/dev/test split | 100 training, 15 development, and 15 test pairs validated. 50 approved glossary terms. |
| M3: Fine-tuning | 10–14 | Colab GPU + laptop | Short LoRA smoke run, controlled run, verified inference export, and laptop benchmark | 10-step trial and 100-step run completed. Step 100 selected at development loss 1.2428. Export verified on Colab, and laptop CPU inference reproduced 3/3 Colab outputs. [Training results](README.md#100-step-lora-run) and [export results](README.md#inference-export). |
| M4: PDF and terminology pipeline | 14–18 | Laptop; inference may use Colab | Correct extraction on chosen samples; glossary strategy validated; protected spans preserved | Formula protection tested on demo text. PDF and terminology pipeline pending. |
| M5: Evaluation | 19–21 | Colab + human review | Baseline vs fine-tuned vs final pipeline on the same held-out texts | Pending |
| M6: Offline app and finish | 22–24 | Laptop | Offline restart/translation, demonstration samples, limitations and reproducible commands | Pending |

## M0–M1: What to do first (one 3–4 hour session)

- [x] Confirm scope and hardware constraints.
- [x] Package baseline translation code, 12 original demo inputs and local checks with notebook 01.
- [ ] Implement the PDF pipeline and training runner, and prepare notebook 02 at their milestones.
- [x] Create/sign in to Hugging Face and accept the checkpoint's access conditions.
- [x] Open notebook 01 in Colab and connect to a CPU runtime.
- [x] Upload the starter ZIP, mount Drive and run installation cells.
- [x] Load the model and translate the demo set. Save `outputs/baseline_review.csv`.
- [x] Review Bengali translations and identify mathematical and terminology issues.
- [ ] Record runtime versions and memory/time. Freeze a working environment before training.

## M2: Data work

The [reviewed data](README.md#reviewed-data) includes 100 original training pairs, 15 Siyavula
development pairs, 15 Illustrative Mathematics test pairs, and 50 approved glossary terms.

- [ ] Inspect BPCC Bengali subset and its component-specific licences. It is general data, not a ready mathematics dataset.
- [ ] Locate reusable English Class 8-level resources; inspect NCERT/ePathshala and West Bengal sources
  for availability, editions and reuse terms. Free download does not automatically establish training permission.
- [x] Start with original mathematical passages and human-reviewed Bengali translations.
- [x] Reach the pilot target of 100 reviewed pairs.
- [ ] Aim for a pilot of 100 reviewed pairs, then approximately 500–1,500 if feasible. These are planning targets,
  not a guarantee of sufficient data or improvement. Review 30–60 pairs per day and adjust scope if necessary.
- [x] Reach the minimum target of 50 reviewed mathematical terms.
- [x] Reserve independently sourced Siyavula development and Illustrative Mathematics test questions before training.
- [ ] Draft/generated references remain `draft`; only human-checked rows become `approved`.
- [ ] Keep separate source metadata: source ID, URL, permission basis, topic, reviewer and split.
- [x] Validate the reviewed batches and export the three splits using [the setup commands](Bengali_Maths_Setup.md#b-training-session-after-reviewed-data-exists).
- [x] Screen for cross-split overlap and inspect the closest candidates. [Review decisions](bengali_math_translator/data/overlap_review.csv).

## M3: Training and learning

- [ ] Understand tokenisation, encoder/decoder translation and LoRA trainable parameters.
- [ ] Run notebook 02 only after real reviewed splits exist (demo rows are not a training dataset).
- [x] Complete the [10-step Colab trial](02_lora_smoke_colab.ipynb) and review three before-and-after translations. Development loss went from 1.5898 to 1.5384 across 15 pairs.
- [x] Run [notebook 03](03_lora_100_steps_colab.ipynb) for one pass through the 100 training pairs. Checkpoints at steps 25, 50, and 100 reached development losses of 1.4639, 1.3900, and 1.2428. Reloading the selected step-100 adapter reproduced its score.
- [ ] Choose a modest step budget based on validation; initial defaults are experimental.
- [ ] Keep seed 42 and compare on the same examples. Save checkpoint revision, data hashes and settings.
- [ ] Save periodically to Drive. Resume only with the same data and configuration.
- [ ] Select using dev results; do not tune on the held-out test set.
- [x] Merge the selected step-100 adapter with [notebook 04](04_export_inference_colab.ipynb). The local-files reload on a Colab Tesla T4 matched the adapter on all three development examples. [Verification report](results/lora_inference_exports/2026-12-17/export_verification.json) and [translation comparison](results/lora_inference_exports/2026-12-17/export_translation_comparison.csv).
- [x] Benchmark inference on the laptop CPU under WSL 2. Model and tokenizer loaded in 8.37 seconds, and all three development outputs matched Colab. [Laptop benchmark](results/lora_inference_exports/2026-12-17/laptop_cpu_benchmark.md).

## M4: Pipeline and application

- [ ] Inspect selected PDFs manually: reading order, missing characters, symbols and equations.
- [ ] Compare extracted content with original pages. If extraction loses formulas, correct the sample or exclude it.
- [ ] Test explicit mathematical spans and standalone equation lines; label inline-PDF limitations clearly.
- [ ] Compare glossary-in-training, constrained terminology or postprocessing approaches on dev examples;
  do not blindly replace ambiguous words such as root, power or mean.
- [ ] Show original/translated text side by side; provide UTF-8 text download.
- [ ] Local Streamlit uses cached/local models, with CPU fallback; no Colab web-server tunnel.

## M5: Honest evaluation

Systems: A original model; B LoRA-fine-tuned model; C fine-tuned model + validated glossary/math pipeline.

Save corpus BLEU (explicit tokenizer) and chrF++ signatures, reference sources, model/data revisions,
translation times, and test size. For Bengali, chrF++ and human review are particularly useful alongside BLEU.
Score meaning, fluency and terminology from 1–5; record equation preservation as exact matches on correctly
extracted protected spans. Add a small student comprehension pilot only if time and participants permit.
No performance percentages should be entered before actual evaluation. If fine-tuning fails to improve,
report that result and analyse the limitations.

## Daily log

| Date | Completed | Evidence/file | Blocker | Next task |
| --- | --- | --- | --- | --- |
| 2 Dec | Scope and starter implementation | Starter ZIP and local validation receipt | Model download not possible in authoring workspace | Run notebook 01 in Colab |
| 3 Dec | CPU baseline and equation-protection comparison; M2 first draft batch | Baseline and protected review CSVs; 10 draft pairs and 16 draft glossary terms | Drafts need Bengali review and independent dev/test sources | Review the first 10 pairs |

Update this log after each session. A milestone is complete only when its evidence exists.
