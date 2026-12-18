# Bengali maths translation baseline

Upload the packaged starter when notebook 01 prompts for it. Run the notebook cells in order. The baseline creates a review CSV, model and runtime metadata, and a package receipt. Each rerun gets its own output directory and prints its location.

The demo references are drafts for review. Use independently sourced and reviewed examples for training and held-out evaluation.

## Run the local app

Use the Python environment with the exported model's dependencies already
installed. From the repository root, run:

~~~bash
python -m pip install -r bengali_math_translator/requirements-app.txt
BENGALI_MATH_MODEL_DIR="/path/to/exported/model" python -m streamlit run \
  bengali_math_translator/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
~~~

The app accepts typed English or a one-page, text-based PDF. Compare the
editable extraction with the PDF before translating. Repair any missing or
reordered maths and mark formulas with $ signs. A marked formula on its own
line stays in place. The app does not perform OCR or reconstruct equations
from PDF layout. The Bengali result can be downloaded as UTF-8 text.
