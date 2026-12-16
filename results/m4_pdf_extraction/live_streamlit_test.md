# M4 live Streamlit test

The [Streamlit app](../../bengali_math_translator/app.py) used the exported
step-100 IndicTrans2 model in Ubuntu 24.04 on WSL 2, with Streamlit 1.68.0,
PyTorch 2.12.1+cpu, and Transformers 4.57.1. The app loaded the tokenizer
and model from local files and reused them through Streamlit's resource
cache. The test server allowed loopback connections only, and the Chrome
test blocked external web requests. Both translations were generated live.

| Input | Bengali shown in Streamlit | Exact marked spans | UTF-8 download |
| --- | --- | ---: | --- |
| Use $x = 2$ to find the value of $(8x^2 + 2x + 4)/(2x)$. | (8x^2 + 2x + 4)/(2x)-এর মান খুঁজে বের করতে x = 2 ব্যবহার করুন। | 2/2 | 121 bytes, exact text match plus one newline |
| Find the value of $3y^2 − 2y$ when $y = −4$. | y = −4 হলে 3y^2 − 2y-এর মান খুঁজে বের করুন। | 2/2 | 90 bytes, exact text match plus one newline |

Chrome verified the side-by-side layout and downloaded
bengali-translation.txt for each input. Both files decoded as valid UTF-8.
All four formulas matched the input spans, including the Unicode minus
signs in the new example. The result for 7(a) matched the
[previously verified preview](translation_preview_test.md).

This test covered the editable text input, live translation, and download.
PDF upload and standalone equation lines were outside this run.
