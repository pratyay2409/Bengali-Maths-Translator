# Setup and first run

The workspace contains the baseline notebook, its starter ZIP, and both M3 LoRA notebooks.
Run section A for baseline inference and section B for fine-tuning. The local app is pending.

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

From the `bengali_math_translator` directory, validate the approved CSV batches and export the splits:

```powershell
$batches = @(Get-ChildItem -LiteralPath data -Filter 'm2*.csv' | Sort-Object Name | Select-Object -ExpandProperty FullName)
python -B scripts/prepare_data.py --reviewed-overlaps data/overlap_review.csv --output-dir outputs/dataset @batches
```

This writes `train.csv`, `dev.csv`, and `test.csv` to a new output directory. Run without
`--output-dir` to validate only. Use a fresh path for a new export. The validator stops
the export if a screening candidate needs review. The recorded reviews apply to the exact prompts.

Future batches use the columns in `data/training_template.csv`. Each source ID belongs to
one split. Development and test groups come from independently authored sources.

Open [notebook 02](02_lora_smoke_colab.ipynb) in Colab and select a GPU such as a T4.
Run the numbered cells in order. Connect Google Drive in cell 3 and upload the exported
`train.csv` and `dev.csv` together in cell 4. In cell 5, enter your Hugging Face read token
in the hidden prompt. The model-loading cell prefers the revision recorded by notebook 01
when its receipt is in the default Drive location.

The trial saves adapter checkpoints at steps 5 and 10, training loss at each step,
development loss before and after training, and three before-and-after development
translations in `MyDrive/BengaliMaths/bengali_math_translator/outputs/lora_smoke`.
Cell 10 downloads the run summary and sample translations.

### Controlled 100-step run

After the smoke trial succeeds, open [notebook 03](03_lora_100_steps_colab.ipynb) in Colab.
Use a GPU, the same `train.csv` and `dev.csv` exports, and the same Hugging Face access.
Run cells 1–10 in order. Cell 8 saves adapter checkpoints at steps 25, 50, and 100
under `MyDrive/BengaliMaths/bengali_math_translator/outputs/lora_100_steps`. Cell 9 reloads
the checkpoint with the lowest development loss and checks its score before generating
three comparison samples. Cell 10 downloads `run_summary.json`,
`checkpoint_dev_loss.csv`, and `dev_translation_samples.csv`. Keep the test split for
final evaluation.

### Export the selected adapter for inference

Open [notebook 04](04_export_inference_colab.ipynb) in Colab and select a GPU. Run the
numbered cells in order. The notebook reads the verified step-100 adapter and three development
examples directly from the completed Notebook 03 run in your Google Drive. Enter your Hugging Face
read token in the hidden prompt for the initial base-model download.

The merged model is saved under
`MyDrive/BengaliMaths/bengali_math_translator/outputs/lora_inference_exports`.
Cell 8 reloads the saved model from local files in a fresh process and compares its Bengali
translations with the unmerged adapter. Cell 9 downloads the JSON verification report and CSV
comparison. The laptop benchmark is a separate step.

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
