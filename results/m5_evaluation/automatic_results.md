# M5 automatic evaluation results

The [M5 protocol](evaluation_protocol.md) was run locally on 18 December
2026 against the same 15 private, reviewed English–Bengali pairs for all three
systems. The set contained 29 marked math spans across 13 of the 15 inputs.
All 45 translations completed with zero rejected outputs.

| System | chrF++ | BLEU | Exact math spans | Inputs with all marked maths exact | Mean CPU seconds per input |
| --- | ---: | ---: | ---: | ---: | ---: |
| A — Original IndicTrans2, direct | 42.27 | 31.51 | 12/29 | 1/13 | 13.13 |
| B — Verified step-100 export, direct | 44.75 | 34.20 | 12/29 | 1/13 | 13.01 |
| C — Step-100 export with the app pipeline | 48.80 | 41.78 | 29/29 | 13/13 | 9.72 |

Fine-tuning increased overlap with the reviewed Bengali references in both
language metrics. Exact formula preservation stayed at 12 of 29 spans in
direct translation. The app pipeline increased the count to 29 of 29
and had the highest BLEU and chrF++ on these 15 inputs.

## Reproducibility

- Original model revision: 2cfd0a20057756d756bf3e53528f492afc52f91a.
- Generation: five beams, at most 256 new tokens, cache disabled.
- Device: laptop CPU under WSL 2, using four PyTorch threads. Per-input
  translation timing excludes model loading.
- Test source ID: im-6-8-math-grade-8-kendall-hunt.
- BLEU signature: nrefs:1|case:mixed|eff:no|tok:intl|smooth:exp|version:2.6.0.
- chrF++ signature: nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0.

The original checkpoint stores identical copies of a tied embedding under
two names. Its loader verified their equality before loading all weights
strictly.

The scores receipt, per-input predictions, shuffled review sheet, and blind
key are in the Git-ignored local run directory
bengali_math_translator/outputs/m5/test-20261218T133022748194Z.
The blind review of meaning, fluency, and terminology is pending.
