# Appendix B: About the code


All offline examples were run on 2026-12-19 with Python 3.13.18, NumPy 2.5.3 and Pydantic 2.13.5; every assertion passed.

| Example | Section | Status |
| --- | --- | --- |
| Validate-and-repair structured output | 2.5 | Tested offline with a scripted model |
| Chunking, BM25, dense search and RRF | 3.3 | Tested offline; hashing embedder is a placeholder |
| Guarded agent loop | 4.4 | Tested offline with a scripted model |
| LoRA arithmetic | 5.3 | Tested |
| Evaluation harness with release gate | 6.3 | Tested |
| Normalise, redact and MinHash dedup | 7.3 | Tested |
| int8 quantization, KV-cache sizing, micro-batcher | 8.6 | Tested |
| PSI drift and span logger | 9.3 | Tested |
| Cost model | 10.3 | Tested |
| Taint gate and Markdown sanitiser | 11.3 | Tested |
| On-device memory estimate | 12.2 | Tested |
| Anthropic Messages API call | 1.6 | Not run: needs an API key; follows the official SDK docs |
| Anthropic structured output with Pydantic | 2.4 | Not run: needs an API key; adapted from the official docs example |
| PEFT and TRL LoRA fine-tune | 5.4 | Not run: needs PyTorch and a GPU |

The examples are teaching code. Before production use, add logging, timeouts, input limits and tests for your own data.
