# M6 offline restart acceptance

On 18 December 2026, the running local Streamlit server was stopped and
restarted on the laptop CPU under Ubuntu WSL 2. The
[app](../../bengali_math_translator/app.py) loaded the verified step-100
export from local files with a fresh Hugging Face cache and offline loading
enabled. The test server's Python connections were restricted to loopback,
and Chrome blocked external requests. Chrome observed zero external requests.
No Hugging Face Hub cache was created.

| Check | Result |
| --- | --- |
| Fresh typed input | If p = -3, find the value of 2p^2 - 5p + 1. |
| Typed Bengali | p = -3 হলে 2p^2 - 5p + 1-এর মান খুঁজে বের করুন। |
| First translation after restart | 17.19 seconds from clicking Translate to seeing the result, including the first model load. |
| Typed formulas and download | Both marked spans matched exactly. The 90-byte UTF-8 download matched the display plus one newline. |
| One-page PDF | The five-question algebra worksheet extracted all 11 text lines. The extracted preview was submitted without edits. |
| PDF formulas and download | All 8 marked spans matched exactly. All 5 standalone math lines stayed separate and in order. The 721-byte UTF-8 download matched the display plus one newline. |

The PDF test used a prepared text-based worksheet with marked math. The
editable preview remains the place to check and correct extraction from
other PDF layouts. Copies of both verified downloads are stored locally
under bengali_math_translator/outputs/m6/offline-restart.

## Repeat the launch

From the repository root in Ubuntu WSL, use the existing app environment
and point BENGALI_MATH_MODEL_DIR to the verified exported model.

~~~bash
source ~/bengali-maths-bench/bin/activate
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
  BENGALI_MATH_MODEL_DIR="/path/to/exported/model" \
  python -m streamlit run bengali_math_translator/app.py \
  --server.address 127.0.0.1 --server.port 8768 --server.headless true \
  --browser.gatherUsageStats false
~~~

Open http://127.0.0.1:8768. Mark typed formulas with dollar signs and
check that each downloaded file matches the displayed Bengali and math.
For this test, a separate loopback guard enforced the process network limit
while keeping the laptop's usual network settings intact.
