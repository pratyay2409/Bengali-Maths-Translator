# M5 evaluation protocol

Use the same 15 private, reviewed English–Bengali pairs for all systems.
Use a separate development smoke run to check the evaluator before starting
the held-out comparison. Keep the prompts, references, model versions,
generation options, and pipeline fixed during the held-out run.

| System | Model | What is enabled |
| --- | --- | --- |
| A | Original ai4bharat/indictrans2-en-indic-dist-200M, revision 2cfd0a20057756d756bf3e53528f492afc52f91a | Direct translation. |
| B | Verified step-100 merged export of the same model | Direct translation, to isolate the change from fine-tuning. |
| C | Same verified step-100 export as B | The live app's formula markers, standalone-equation handling, approved like-terms correction, and solve-for wording rule. |

The separate two-example LoRA experiment stays outside the comparison.
All three systems use the same source content and model generation options
(five beams, at most 256 new tokens, cache disabled). A and B see the source
text with the outer dollar markers removed. C uses those markers to protect
the same formulas. The input is the reviewed text, so M5 measures
translation and formula handling. PDF extraction has its own M4 checks.

## Scoring

| Measure | How it is recorded |
| --- | --- |
| chrF++ | Corpus-level SacreBLEU chrF with word order 2. It measures character and word overlap with the reviewed Bengali references. Higher is better. |
| BLEU | Case-sensitive corpus BLEU with SacreBLEU's international tokenizer (intl). Report the metric signature for reproducibility. |
| Exact maths | Count literal copies of each marked source span, with distinct matches required for repeats. Keep digits, operators, spaces, and exponents exact. A change in span order can suit Bengali word order, so separately review whether each expression still has the right role in the sentence. |
| Time and failures | Report seconds per item and the mean, using the same laptop CPU. Model loading is outside the translation timer. Record rejected outputs, count their marked spans as missed, and include the empty prediction in the corpus score. |

The language metrics remove dollar markers and use NFC and normalized
whitespace. Formula comparison uses the original characters. The exact
math metric detects literal occurrences. A reviewer also checks altered,
added, or misattached maths in context.
[SacreBLEU metrics and signatures](https://github.com/mjpost/sacrebleu#usage).

## Bengali review rubric

Review the shuffled candidates alongside the English and approved Bengali
reference. Each candidate has an ID. Keep the system key closed until the
review scores and notes are entered.

| Score | Meaning | Fluency | Terminology |
| ---: | --- | --- | --- |
| 5 | All instructions and maths relationships are correct. | Clear, natural classroom Bengali. | Applicable maths terms fit the context and approved glossary. |
| 4 | Meaning is clear with minor wording imprecision. | Readable with minor awkwardness. | One minor term or phrasing issue. |
| 3 | Main task is understandable, but a detail is ambiguous. | Understandable with effort or some rewriting. | One important term is vague or inconsistent. |
| 2 | A key condition, operation, or quantity is wrong or missing. | Broken phrasing makes the task difficult to follow. | Multiple important terms are wrong or misleading. |
| 1 | The requested task is missing or fundamentally wrong. | Unreadable or no translation. | Relevant terminology is missing or unusable. |

Use N/A for terminology when a prompt has no applicable maths term.
Record formula issues and noteworthy alternate translations in the notes.
Report the mean of each review dimension by system, with the denominator
shown for terminology. With 15 items, report paired examples and counts
alongside averages.

## Running the evaluation

Use [the evaluator](../../bengali_math_translator/scripts/evaluate_m5.py) in
the local app Python environment with SacreBLEU installed. Run the command
from bengali_math_translator. By default it reads only two approved
development examples and compares B and C.

~~~bash
python -m scripts.evaluate_m5 --merged-model "/path/to/exported/model"
~~~

For the approved held-out run, the evaluator additionally needs the original
model snapshot directory (named with the pinned revision above), and requires
both the test split and the explicit private-run flag. The original checkpoint
may need a Hugging Face read token for the initial download. The evaluator
loads both models from local files.

Each run saves its predictions, automatic scores and signatures, a shuffled
human review sheet, and the system key under the Git-ignored
bengali_math_translator/outputs/m5 directory. The receipt records the example
IDs, source IDs, dataset and model hashes, generation options, and software
versions.
