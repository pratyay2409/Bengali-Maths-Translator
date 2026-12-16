# M4 translation comparison on one algebra page

Source: [Siyavula Grade 8 Mathematics, Book A, printed page 159](https://www.siyavula.com/downloads/books/maths/Gr8A_Mathematics_Learner_Eng.pdf#page=165).
We paraphrased the instructions and manually transcribed the maths for
questions 6–9. In the transcription, `^` denotes a superscript, `/` a
fraction bar, and `12 1/10` a mixed number. The PDF extraction check found
scrambled numerators, missing fraction bars, and interleaved worked examples.

Both experiments used the verified step-100 IndicTrans2 export on the laptop
CPU under WSL 2, with five beams, caching disabled, and a 48-token generation
limit per model call. The experiment used nine inputs and twelve marked math
spans.

| Method | Exact span matches | Bengali wording |
| --- | ---: | --- |
| Translate fragments between marked formulas, leaving punctuation-only fragments in place | 12/12 | Several instructions broke into fragments. The wording in 7(a) and 7(b) blurred the distinction between the substitution value and the expression to evaluate. |
| Translate each input in one call using temporary markers, then restore the formulas by marker identity | 12/12 | The six instructions in 6–8 and the main prompt in 9 read more naturally on inspection. Both worked-calculation captions remained stiff. |

The full-input method restored every marker exactly once. In 7(a) and 7(b),
the expression moved before the substitution value in the Bengali sentence.
The characters inside both spans stayed intact. Exact-match counts compare
the tracked spans, so a change in their order does not count as a mismatch.

## Math checked

| Input | Marked spans in English input order | Fragment | Full input |
| --- | --- | ---: | ---: |
| 6(a) | `(8x^2 + 2x + 4)/(2x)` | 1/1 | 1/1 |
| 6(b) | `(4n + 1)/n` | 1/1 | 1/1 |
| 7(a) | `x = 2`, `(8x^2 + 2x + 4)/(2x)` | 2/2 | 2/2 |
| 7(b) | `n = 4`, `(4n + 1)/n` | 2/2 | 2/2 |
| 8(a) | `(6x^4 − 12x^3 + 2)/(2x)` | 1/1 | 1/1 |
| 8(b) | `(−6n^4 − 4n)/(6n)` | 1/1 | 1/1 |
| 9 prompt | `x = 10`, `(x^2 + 2x + 1)/x` | 2/2 | 2/2 |
| 9 Natasha | `10 + 2 + 1/10 = 12 1/10` | 1/1 | 1/1 |
| 9 Lebogang | `(100 + 20 + 1)/10 = 121/10 = 12 1/10` | 1/1 | 1/1 |

## Actual output for 7(a)

**Fragment translation**

> ব্যবহার করুন। `x = 2` এর মান খুঁজে বের করতে `(8x^2 + 2x + 4)/(2x)`.

**Full-input translation**

> `(8x^2 + 2x + 4)/(2x)`-এর মান খুঁজে বের করতে `x = 2` ব্যবহার করুন।

The full-input result clearly identifies the expression to evaluate and the
value to substitute. Readability was assessed qualitatively on this manually
marked page. Automated formula recovery from PDF text remains unverified.
