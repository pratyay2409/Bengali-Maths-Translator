# M4 PDF upload and equation verification

The [local Streamlit app](../../bengali_math_translator/app.py) opened a one-page
extract of [Siyavula Grade 8 Mathematics, Book A, printed page 159](https://www.siyavula.com/downloads/books/maths/Gr8A_Mathematics_Learner_Eng.pdf#page=165).
Chrome was limited to local requests. The app used pypdf 7.4.1 for extraction
and the exported step-100 IndicTrans2 model on the laptop CPU under WSL 2.

| Check | Result |
| --- | --- |
| Upload and editable preview | The extraction showed question 7 and the value x = 2. The original page was rendered and inspected, then the trial text was corrected from the visible formulas. |
| Inline math | The corrected question 7(a) preserved x = 2 and (8x^2 + 2x + 4)/(2x) exactly. |
| Standalone equation line | The separately transcribed worked calculation stayed on its own line and matched exactly. |
| UTF-8 download | Chrome downloaded 158 bytes. The file matched the displayed Bengali and standalone calculation plus one newline. |
| Other inputs | Typed question 7(a) still matched the previous test. A blank PDF and a two-page PDF were rejected with an explanation. |

The PDF test translated a reviewed excerpt from the page. The preview
requires the user to compare the extraction with the source and repair
any missing or reordered symbols. A two-dimensional fraction becomes
linear notation during manual review.

Verified output:

~~~text
(8x^2 + 2x + 4)/(2x)-এর মান খুঁজে বের করতে x = 2 ব্যবহার করুন।
(100 + 20 + 1)/10 = 121/10 = 12 1/10
~~~

## Corrected full-page worksheet

The original A4 worksheet contains five algebra exercises and eleven lines of
extractable text. Chrome uploaded the same PDF again after the app's worksheet
corrections. The extracted preview needed no edits for this text-based sample.

| Check | Verified result |
| --- | --- |
| Heading and numbering | The Bengali title stayed on its own line, and question 1 started on the next line. |
| Questions 1 and 2 | The app produced x এর জন্য সমীকরণটি সমাধান করুন। and y এর জন্য সমীকরণটি সমাধান করুন। The variables kept the case used in the worksheet. |
| Question 4 | The app used the approved glossary term সদৃশ পদ. |
| Formulas | All eight marked spans matched exactly. The five standalone math lines stayed in order on their own lines. |
| UTF-8 download | The 721-byte download matched the displayed Bengali and maths plus one newline. |

The worksheet and the verified download are saved locally as
algebra-full-page-worksheet.pdf and algebra-full-page-bengali-corrected.txt
under output/pdf. In the live app, the requested solve-for phrasing is applied
by a rule. The [separate training experiment](solve_for_lora_experiment.md)
tested whether a small adapter could learn the same wording.
