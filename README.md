# Bengali Maths Translator

An M.Tech project by Pratyay Samanta on English-to-Bengali translation of Class 8 algebraic expressions, linear equations, and word problems. The project tests whether a maths-specific adaptation of IndicTrans2 can improve Bengali wording while preserving equations and mathematical meaning.

The offline laptop demo is ready. Start with the [handoff guide](output/m6-demo/HANDOFF.md)
or download the [demo ZIP](output/bengali-maths-m6-demo.zip), which contains
the Streamlit app, a typed example, a one-page PDF, and their verified
Bengali outputs. Running the app requires an authorized local copy of the
step-100 model export.

## Project progress

| Milestone | Status | Evidence |
| --- | --- | --- |
| M0 — Setup | Complete on Colab CPU | [Setup guide](Bengali_Maths_Setup.md) and [baseline notebook](01_baseline_colab.ipynb) |
| M1 — Baseline | Complete on Colab CPU | [Baseline translations](baseline_review.csv) and [formula protection experiment](math_protected_review.csv) |
| M2 — Dataset and glossary | 100 training, 15 development, and 15 test pairs. 50 approved glossary terms. | [Reviewed data](#reviewed-data) |
| M3 — Fine-tuning | 10-step trial and 100-step run completed. Step-100 inference export verified on a Tesla T4 and benchmarked on the laptop CPU. | [Colab trial](02_lora_smoke_colab.ipynb), [100-step notebook](03_lora_100_steps_colab.ipynb), [100-step results](#100-step-lora-run), [export verification and benchmark](#inference-export) |
| M4 — PDF and terminology pilot | One-page PDF preview and correction, protected formulas, and UTF-8 download verified on the laptop CPU. | [App setup](bengali_math_translator/README.md#run-the-local-app), [PDF upload test](results/m4_pdf_extraction/pdf_upload_test.md), [glossary comparison](results/m4_pdf_extraction/development_glossary_comparison.md) |
| M5 — Evaluation | Three systems evaluated on 15 private questions. The full pipeline led the automatic and AI-assisted blind reviews and preserved 29/29 marked math spans. | [Automatic results](results/m5_evaluation/automatic_results.md) and [blind review](results/m5_evaluation/blind_review_results.md) |
| M6 — Offline app and demo | Both examples passed the offline restart test and the rehearsal from a fresh extraction of the demo ZIP. | [Offline restart test](results/m6_offline_acceptance/offline_restart_test.md) and [demo rehearsal](results/m6_offline_acceptance/demo_rehearsal.md) |

## Baseline results

Both runs used the same 12 demo questions and the pretrained IndicTrans2 English-to-Indic checkpoint. Formula preservation counts exact matches of math spans within each question, including whitespace. Translation time is the sum of the recorded per-example times for each CPU run.

| Run | Demo questions | Exact math spans | Translation time |
| --- | ---: | ---: | ---: |
| [Baseline](baseline_review.csv) | 12 | 0 of 10 | 94.0 s |
| [Formula protection](math_protected_review.csv) | 12 | 10 of 10 | 66.9 s |

The baseline protection pilot translated the fragments around marked math spans and preserved all 10 spans. Some instructions became harder to follow. The final app translates full sentences with temporary formula markers, as tested in the [M4 comparison](results/m4_pdf_extraction/page_159_translation_comparison.md).

## LoRA smoke trial

The adapter completed 10 optimizer updates. Development loss on 15 pairs went from
**1.5898 to 1.5384**. In the three inspected translations, LoRA preserved the variable
`k` in D07. D01 and D13 were unchanged. This trial used the development split.

## 100-step LoRA run

The controlled run used the same IndicTrans2 revision as the smoke trial and trained on
100 question pairs. Development loss was measured on the same 15 pairs at each checkpoint.

| Step | Development loss |
| ---: | ---: |
| 0 (base model) | 1.5898 |
| 25 | 1.4639 |
| 50 | 1.3900 |
| 100 (selected) | 1.2428 |

Reloading `adapter_step_100` reproduced the selected development loss, a **21.8% reduction**
from the base model on this set. In the three inspected translations, D07 kept the variable
`k` and clarified the reference to sweets. D13 kept the equation's numbers and operators
with spacing changes. D01 still lost its superscripts and mistranslated *like terms*.
Both systems preserved **0 of 6** marked math spans character for character in these samples.
The [held-out evaluation](results/m5_evaluation/automatic_results.md) compares this checkpoint with the original model and the full pipeline.

[Run summary](results/lora_100_steps/2026-12-16/run_summary.json),
[checkpoint losses](results/lora_100_steps/2026-12-16/checkpoint_dev_loss.csv),
and [translation samples](results/lora_100_steps/2026-12-16/dev_translation_samples.csv).

## Inference export

[Notebook 04](04_export_inference_colab.ipynb) merged the selected step-100 adapter into
the pinned IndicTrans2 base model. The merged model reloaded from local files in a fresh
Colab GPU process with an empty Hugging Face cache. Its translations matched the adapter
character for character on all three development examples (D01, D07, and D13).
On the laptop CPU under WSL 2, the model and tokenizer loaded in **8.37 seconds**.
The same three questions took **6.31–16.14 seconds** each and all three translations
matched the Colab outputs exactly.

[Verification report](results/lora_inference_exports/2026-12-17/export_verification.json),
[translation comparison](results/lora_inference_exports/2026-12-17/export_translation_comparison.csv),
and [laptop CPU benchmark](results/lora_inference_exports/2026-12-17/laptop_cpu_benchmark.md).

## Reviewed data

The 100 training pairs are original project exercises with AI-drafted Bengali translations reviewed and approved by the project owner. The approved development and test pairs use two independent textbooks. The CSVs record review status and provenance.

| File | Contents |
| --- | --- |
| [Questions 1–10](bengali_math_translator/data/m2_draft_batch_01.csv) | 10 approved pairs |
| [Questions 11–25](bengali_math_translator/data/m2_reviewed_q11_25.csv) | 15 approved pairs |
| [Questions 26–50](bengali_math_translator/data/m2_reviewed_q26_50.csv) | 25 approved pairs |
| [Questions 51–75](bengali_math_translator/data/m2_reviewed_q51_75.csv) | 25 approved pairs |
| [Questions 76–100](bengali_math_translator/data/m2_reviewed_q76_100.csv) | 25 approved pairs |
| [Development set](bengali_math_translator/data/m2_development_reviewed.csv) | 15 approved Siyavula pairs |
| Test set | 15 approved Illustrative Mathematics pairs used for M5 and kept private |
| [Glossary](bengali_math_translator/data/glossary_draft.csv) | 50 approved terms |

The [dataset validator](bengali_math_translator/scripts/prepare_data.py) screens the splits for shared source IDs, duplicate prompts, and similar wording or formula patterns. The [review decisions](bengali_math_translator/data/overlap_review.csv) explain why two similarly worded development and training pairs are distinct.
The full three-way export in the setup guide requires the project’s private test CSV.

## Run the baseline

Follow [section A of the setup guide](Bengali_Maths_Setup.md). Open [notebook 01](01_baseline_colab.ipynb) in Colab and upload the [starter ZIP](Bengali_Maths_Project_Starter.zip) when prompted. The notebook uses the IndicTrans2 checkpoint and requires a Hugging Face account with model access.

To check the local demo data and formula wrapper without downloading the model, run from the repository root:

```powershell
cd bengali_math_translator
python -B -m unittest discover -s tests -v
```
