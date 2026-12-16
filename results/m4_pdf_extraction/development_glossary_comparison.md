# M4 glossary comparison on development examples

The step-100 IndicTrans2 export generated the first Bengali version of six
[approved development examples](../../bengali_math_translator/data/m2_development_reviewed.csv)
on the laptop CPU under WSL 2. Each input was translated in one call with
temporary formula markers, five beams, caching disabled, and a 48-token
generation limit. The test set was reserved for final evaluation.

For the second version, the reviewer selected specific wording in context and
applied edits from the [approved glossary](../../bengali_math_translator/data/glossary_draft.csv)
to the Bengali prose outside the marked math. D04 served as a control.

| Development example | Model wording | Glossary-guided wording | Approved target terms, before → after | Exact math spans, before / after |
| --- | --- | --- | ---: | ---: |
| D01 | শব্দগুলি কি একই রকম? | কি সদৃশ পদ? The model already used সূচক. | 1/2 → 2/2 | 2/2 · 2/2 |
| D04 | ক্যালকুলেটর ছাড়াই … গণনা করুন | Same wording in the control. | — | 3/3 · 3/3 |
| D09 | প্রসারিত করতে ডিস্ট্রিবিউটিভ প্রপার্টি ব্যবহার করুন | বিস্তৃত করতে ডিস্ট্রিবিউটিভ প্রপার্টি ব্যবহার করুন | 1/2 → 2/2 | 1/1 · 1/1 |
| D11 | বন্ধনীগুলিকে গুণ করুন এবং তারপর অনুরূপ পদগুলি সংগ্রহ করুন | প্রথম বন্ধনী খুলে গুণ করুন এবং তারপর সদৃশ পদগুলো একত্র করুন | 0/2 → 2/2 | 1/1 · 1/1 |
| D13 | উভয় দিক | উভয় পক্ষ | 0/1 → 1/1 | 2/2 · 2/2 |
| D14 | ডানদিকের দিকটি | ডানপক্ষ | 0/1 → 1/1 | 2/2 · 2/2 |
| **Total** | | | **2/8 → 8/8** | **11/11 · 11/11** |

The term check counted occurrences of the approved wording for the eight
selected targets. It accepted the inflected wording বিস্তৃত করতে for
বিস্তৃত করা. The formula check compared the complete marked spans, including
their digits and symbols, with the originals. It also checked that the edits
preserved their order in the translated output.

The context-specific edits clarified D01 and D11 and removed repetition in
D14. Some phrasing remained stiff, including the instruction to find `r`
in D13 and D14. Readability was judged qualitatively. The results measure
hand-selected edits on these six examples. Automatic glossary application
on new inputs still needs testing.
