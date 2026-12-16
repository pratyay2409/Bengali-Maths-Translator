# Bengali Maths Translator

An M.Tech project by Pratyay Samanta on English-to-Bengali translation of Class 8 algebraic expressions, linear equations, and word problems. The project tests whether a maths-specific adaptation of IndicTrans2 can improve Bengali wording while preserving equations and mathematical meaning.

## Project progress

| Milestone | Status | Evidence |
| --- | --- | --- |
| M0 — Setup | Complete on Colab CPU | [Setup guide](Bengali_Maths_Setup.md) and [baseline notebook](01_baseline_colab.ipynb) |
| M1 — Baseline | Complete on Colab CPU | [Baseline translations](baseline_review.csv) and [formula protection experiment](math_protected_review.csv) |
| M2 — Dataset and glossary | 100 training, 15 development, and 15 test pairs. 50 approved glossary terms. | [Reviewed data](#reviewed-data) |
| M3 — Fine-tuning | 10-step LoRA trial passed on a Tesla T4. Controlled run pending. | [Colab trial notebook](02_lora_smoke_colab.ipynb), [run summary](results/lora_smoke/2026-12-16/run_summary.json), [translation samples](results/lora_smoke/2026-12-16/dev_translation_samples.csv) |
| M4–M6 — PDF pipeline, evaluation, and offline app | Pending | [Project roadmap](Bengali_Maths_Project_Roadmap.md) |

## Baseline results

Both runs used the same 12 demo questions and the pretrained IndicTrans2 English-to-Indic checkpoint. Formula preservation counts exact matches of math spans within each question, including whitespace. Translation time is the sum of the recorded per-example times for each CPU run.

| Run | Demo questions | Exact math spans | Translation time |
| --- | ---: | ---: | ---: |
| [Baseline](baseline_review.csv) | 12 | 0 of 10 | 94.0 s |
| [Formula protection](math_protected_review.csv) | 12 | 10 of 10 | 66.9 s |

Formula protection copies marked math spans intact and translates the surrounding fragments separately. It preserved all 10 spans in this pilot. Some translated sentences became harder to follow, particularly the question that asks whether a value satisfies an equation. The demo references are draft translations. The next evaluation will measure Bengali wording and mathematical meaning alongside exact formula preservation on held-out questions.

## LoRA smoke trial

The adapter completed 10 optimizer updates. Development loss on 15 pairs went from
**1.5898 to 1.5384**. In the three inspected translations, LoRA preserved the variable
`k` in D07. D01 and D13 were unchanged. The test set is reserved for the final comparison.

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
| Test set | 15 approved Illustrative Mathematics pairs kept private until final evaluation |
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
