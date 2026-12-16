# Laptop CPU inference benchmark

The benchmark ran on 17 December 2026 in Ubuntu 24.04 under WSL 2 using
Python 3.12.3, PyTorch 2.12.1+cpu with four CPU threads, and Transformers
4.57.1. It loaded the verified step-100 export from the Windows Downloads
folder with Hugging Face offline mode and local-only loading enabled.
The run used float32 weights and the [export's generation settings](export_verification.json).

Model and tokenizer load time was **8.37 seconds**.

| Development question | Translation time | Exact match with Colab export |
| --- | ---: | --- |
| D01 | 8.97 s | Yes |
| D07 | 16.14 s | Yes |
| D13 | 6.31 s | Yes |

All three translations matched the [Colab comparison](export_translation_comparison.csv).
Each question was timed once in the order shown, with no separate warm-up.
