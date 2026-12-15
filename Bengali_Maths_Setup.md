# Setup and first run

The workspace now contains the baseline notebook and its starter ZIP. Run section A first.
Sections B and C describe later milestones. The training notebook and local app are pending.

## Where to work

| Work | Location |
| --- | --- |
| GPU baseline and fine-tuning | Google Colab notebook, with outputs/checkpoints in your Google Drive |
| Data review, source tracking, glossary | Laptop editor/spreadsheet; UTF-8 CSV files |
| Final application and offline test | Laptop, Python 3.11 virtual environment |

No paid API, hosting or Colab subscription is required by the starter. Free GPU availability is not
guaranteed. Initial model/package downloads and Colab require internet; the prepared local app can later
use offline mode. Save checkpoints to Drive because Colab VMs are temporary.

## A. First Colab session

1. Use `Bengali_Maths_Project_Starter.zip` and `01_baseline_colab.ipynb` from the project folder.
2. Open https://colab.research.google.com/ → File → Upload notebook → select notebook 01.
3. Runtime → Change runtime type → select an available GPU. A CPU baseline is possible but slower.
4. Sign in at https://huggingface.co and open
   https://huggingface.co/ai4bharat/indictrans2-en-indic-dist-200M . Review/accept its access conditions.
5. Create a read-only or appropriately scoped token at https://huggingface.co/settings/tokens .
   Use the notebook's hidden login prompt; never put the token into source code or send it in chat.
6. Run cells in order. Mount your own Drive when prompted. The upload cell asks for the starter ZIP.
   Files are extracted under `MyDrive/BengaliMaths/bengali_math_translator` without replacing existing files.
7. Run dependency installation. If Colab requests a session restart, restart and rerun the Drive/setup cells,
   then continue. Do not repeatedly change versions inside a running session.
8. Run authentication and baseline cells. Model loading executes upstream custom model/tokenizer code,
   as required by this checkpoint. The snapshot revision is recorded in the run metadata.
9. Open the `baseline_review.csv` path printed by the notebook. Correct the draft references and note translation quality.
   Included references are AI-authored drafts, not independently verified gold translations.
10. Keep the review sheet and environment receipt. Baseline completion requires actual successful translations.

The starter dependency ranges are provisional until verified in Colab.
The notebook checks Python and saves `pip freeze`; any installation failure needs diagnosis before training.
Do not force FlashAttention or half precision on your GTX 1650 Ti; default inference uses eager attention
and float32 for a conservative CPU/GPU starting point.

## B. Training session (after reviewed data exists)

1. Fill `data/reviewed.csv` using `data/training_template.csv` as the schema.
2. Required fields: `id,source_id,split,topic,english,bengali,review_status,permission_basis`.
   Use `train`, `dev`, `test`; each source_id belongs to exactly one split. Source IDs must reflect actual
   independent books/groups, not invented labels for adjacent passages.
3. Put only human-reviewed rows in the approved dataset. Run the preparation script.
4. Open notebook 02; mount the same Drive folder, install the same dependencies, authenticate.
5. Run 10-step smoke training. Then choose the full step budget based on GPU memory, dev loss and time.
6. Keep adapter checkpoints; merge/export the selected adapter only after training.
7. Evaluate baseline and adapted model with `scripts/evaluate.py` on the same untouched test CSV.

## C. Windows local app (later milestone)

The upstream IndicTransToolkit currently documents Linux and macOS support.
The native Windows commands below are provisional. Evaluate WSL for the laptop deployment.

Use **Python 3.11**, not the authoring workspace's Python 3.14. Install Python 3.11 from python.org if needed.
Extract the project ZIP into a folder such as `Documents\BengaliMaths`, open PowerShell there and enter:

```powershell
cd .\bengali_math_translator
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install "torch>=2.6,<3" --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install "git+https://github.com/VarunGumma/IndicTransToolkit.git"
.\.venv\Scripts\python.exe -c "from huggingface_hub import login; login()"
.\.venv\Scripts\python.exe scripts\download_model.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Git is needed for the toolkit install. This initial setup uses the internet. For GPU inference later,
use a separate environment and the appropriate command from https://pytorch.org/get-started/locally/ .
We must benchmark GPU compatibility/performance before changing the CPU baseline environment.

In the app select **Offline mode**, leave model folder as `models/base`, disconnect the internet and
translate a fresh sentence. This is the actual offline acceptance test. Offline mode requires the
downloaded weights, tokenizer, custom Python code and all installed processor dependencies. A LoRA
adapter alone is insufficient: keep the base model or use the merged export from notebook 02.

## Troubleshooting

| Symptom | Next action |
| --- | --- |
| 401/403 or gated-repository error | Accept model access using the same HF account, then authenticate again |
| Toolkit cannot import | Install the toolkit in the active runtime; restart if installation changed loaded packages |
| CUDA out of memory | Baseline batch size 1; training batch size 1 and shorter sequences; restart runtime if stale models remain |
| No GPU in Colab | Try CPU baseline; save work and retry training later without assuming a GPU quota |
| Empty or unreadable PDF text | It may be scanned or have broken text encoding; use a different supported excerpt |
| Formula symbols disappear | PDF extraction has lost information; inspect/correct extraction before translation |
| Offline model import fails | Reconnect temporarily and complete snapshot/package preparation; do not claim offline readiness |
| Training refuses draft data | Review references and permission/source metadata, then approve genuinely checked rows |

Do not upload RD Sharma material as an assumed reusable dataset. We have not obtained or included that book.
