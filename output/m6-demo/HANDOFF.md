# Bengali Maths Translator demo

The demo translates Class 8 algebra into Bengali on a laptop CPU. The
Streamlit app displays the English source and Bengali result side by side.
Marked formulas are preserved, and the Bengali result can be downloaded
as UTF-8 text.

## Demo files

| Input | Verified Bengali download | What to check |
| --- | --- | --- |
| [Typed algebra question](examples/typed-english.txt) | [Typed result](examples/expected-typed-bengali.txt) | Both marked expressions stay intact. |
| [One-page worksheet](examples/worksheet.pdf) | [Worksheet result](examples/expected-pdf-bengali.txt) | All eight marked expressions stay intact and five standalone math lines remain separate and in order. |

The app, its formula-matching helper, and the approved glossary are included.
The private test data, model weights, and credentials stay outside the bundle.

## Setup on the demo laptop

Use Ubuntu in WSL 2 with Python 3.12. Extract this bundle and open its
m6-demo folder in an Ubuntu terminal. The previously tested environment
was Python 3.12.3 with PyTorch 2.12.1+cpu.

Use the existing benchmark environment if it is already set up:

~~~bash
source ~/bengali-maths-bench/bin/activate
~~~

On a fresh setup, install the dependencies with Internet access first.
Install the CPU build of PyTorch from its CPU wheel index, then install
the pinned demo dependencies. [PyTorch CPU installation reference](https://pytorch.org/get-started/previous-versions/#v2121)

~~~bash
sudo apt update
sudo apt install -y python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.12.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements-demo.txt
~~~

Set the path to the authorized copy of the verified step-100 export. Use
the entire exported model folder, including model.safetensors, the
configuration and tokenizer files, and inference_helpers.py. You can
check the weight file against the original export's recorded SHA-256.

~~~bash
export BENGALI_MATH_MODEL_DIR="/path/to/exported/model"
sha256sum "$BENGALI_MATH_MODEL_DIR/model.safetensors"
~~~

Expected SHA-256:

~~~text
5411c6e62ed1dfdd9f511296e0f41e3a05b0293fb2153cbf6187ec8626a4bc50
~~~

Launch the packaged app. The demo runs on port 8769 so it can coexist with
the project preview on port 8768. With dependencies and the model already
available, the launch and translation can run offline. [Streamlit launch reference](https://docs.streamlit.io/develop/concepts/architecture/run-your-app)

~~~bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 python -m streamlit run app.py \
  --server.address 127.0.0.1 --server.port 8769 --server.headless true \
  --browser.gatherUsageStats false
~~~

Open http://127.0.0.1:8769 in your browser.

## What to demonstrate

1. Choose **Text** and paste the contents of [typed-english.txt](examples/typed-english.txt).
   Leave the dollar signs around the maths. Click **Translate** and point
   out that both marked expressions appear unchanged in Bengali.
2. Click **Download Bengali text**. Compare it with the
   [verified typed result](examples/expected-typed-bengali.txt).
3. Choose **PDF** and upload [worksheet.pdf](examples/worksheet.pdf).
   Inspect the editable preview against the original PDF. On this sample,
   the 11 extracted lines matched the source. The formulas are already
   marked.
4. Translate and download. Compare the result with the
   [verified worksheet result](examples/expected-pdf-bengali.txt) and
   check that the five standalone math lines still appear on their own lines.

In the recorded M6 test, the first translation took 17.19 seconds, including
the initial model load. Both downloaded files matched the displayed
results, followed by one newline.

## Limits to explain

- PDF input supports one page with extractable text. Correct missing or
  reordered maths in the preview before translating. Scans require OCR
  outside the app, and stacked fractions may need manual transcription.
- The app preserves marked maths. Bengali grammar and specialized terms
  still need review, even when the formulas match exactly.
- Keep the model folder available locally. A fresh download may require
  Hugging Face access, while an already prepared demo uses local files.
