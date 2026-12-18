# M6 demo bundle rehearsal

The demo was rehearsed from a fresh extraction of bengali-maths-m6-demo.zip.
The launch followed the bundled handoff guide using the already prepared
Ubuntu WSL 2 Python environment and the authorized local step-100 export.
The export weight checksum matched the value in the guide. The running
Streamlit app, glossary, inputs, and expected downloads came from the
extracted ZIP.

Python's test network connections were restricted to loopback, and Chrome
blocked external browser requests. The rehearsal started with a fresh
Hugging Face cache, created no Hub cache, and observed zero external
browser requests.

| Demo path | Verification |
| --- | --- |
| Typed example | Both marked math spans matched. The 90-byte UTF-8 download matched the bundled expected file byte for byte. |
| One-page worksheet | The editable preview showed 11 lines and was submitted as extracted. All eight marked spans matched, including five standalone math lines in order. The 721-byte UTF-8 download matched the bundled expected file byte for byte. |

The rehearsal used the existing WSL environment. The guide's installation
commands for a fresh machine were outside this check.

Bundle SHA-256:

~~~text
d1c3b97b854bb0c5f87487bca39069d8dc120eab0087a3a10e2993611e5082ce
~~~
