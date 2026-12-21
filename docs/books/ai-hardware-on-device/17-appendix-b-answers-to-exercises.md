# Appendix B. Answers to exercises


1. Exercise 1.1: ridge point = 45 × 10^12 / 77 × 10^9 ≈ 584 operations per byte. Weights are 1.5 GB, so decode is at most 77 / 1.5 ≈ 51 tokens per second.
2. Exercise 1.2: at 25% MFU, effective throughput is 0.625 PFLOP/s per GPU, so 6.3 × 10^24 / 6.25 × 10^14 ≈ 1.0 × 10^10 GPU-seconds ≈ 2.8 million GPU-hours, about 1.05 million more.
3. Exercise 5.1: weights are 0.25 GB, so the decode ceiling rises to about 307 tokens per second (in practice other overheads dominate). Prefill for 1,000 tokens drops to 2 × 10^12 operations, about 0.1 s at 20 TOPS.
4. Exercise 5.2: 8 billion parameters at 4 bits is 4 GB, so the ceiling is 135 / 4 ≈ 34 tokens per second.
