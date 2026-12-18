# M5 blind Bengali review

One AI-assisted reviewer applied the [rubric](evaluation_protocol.md) to all
45 translations, with the same 15 test questions represented for each
system. The reviewer saw the English question, approved Bengali reference,
and shuffled candidate ID. All 135 scores were written to the local scored
sheet before the system key was opened. The separate blank sheet is
available for an independent human review.

| System | Mean meaning / 5 | Mean fluency / 5 | Mean terminology / 5 |
| --- | ---: | ---: | ---: |
| A — Original IndicTrans2, direct | 3.60 | 3.27 | 3.47 |
| B — Verified step-100 export, direct | 3.87 | 3.27 | 3.80 |
| C — Step-100 export with the app pipeline | 4.07 | 3.53 | 3.93 |

Each mean uses 15 items. All prompts contained applicable terminology.
Comparing C with B on the same questions:

| Dimension | C higher | Tied | B higher |
| --- | ---: | ---: | ---: |
| Meaning | 2 | 12 | 1 |
| Fluency | 4 | 11 | 0 |
| Terminology | 2 | 13 | 0 |

C had the highest average in all three dimensions. Its gains over B were
limited to a few items. The reviewer still found a mistranslated
simplification instruction and imprecise wording for denominators.
This complements the [automatic results](automatic_results.md), which
showed that C preserved all 29 marked math spans.

The scored sheet, its aggregate receipt and the system key remain in the
Git-ignored local run directory
bengali_math_translator/outputs/m5/test-20261218T133022748194Z.
This is a single AI-assisted review on a small test set.
