# M4 side-by-side preview verification

The [standalone preview](../../bengali_math_translator/translation_preview.html)
displays the English prompt and the verified full-sentence Bengali output from
[question 7(a)](page_159_translation_comparison.md). It uses a saved example.

| Check | Result |
| --- | --- |
| Desktop layout in headless Chrome at 1280 px | English and Bengali panes appeared side by side. |
| Mobile layout at 320 px and 375 px | Panes stacked in reading order. The page and the formulas fit within the available width. |
| Download button | Chrome downloaded the file as bengali-maths-7a.txt. |
| UTF-8 round trip | The downloaded bytes decoded as valid UTF-8 and matched the Bengali shown on the page, followed by one newline. |
| Math preservation | Both (8x^2 + 2x + 4)/(2x) and x = 2 were present in the download exactly as displayed. |

Verified download text:

> (8x^2 + 2x + 4)/(2x)-এর মান খুঁজে বের করতে x = 2 ব্যবহার করুন।
