# Appendix C. Glossary


- Arithmetic intensity: FLOP performed per byte moved from a given memory level.
- BF16: 16-bit floating point with 8 exponent bits; the default training format.
- CoWoS: TSMC’s 2.5D packaging that joins compute dies and HBM on an interposer.
- Dense vs sparse peak: sparse figures assume 2:4 structured sparsity and are twice the dense figure.
- HBM: high-bandwidth memory, stacked DRAM placed beside the processor.
- KV cache: stored keys and values of past tokens used during generation.
- MFU: model FLOPs utilization, achieved model FLOP/s divided by peak.
- MX formats: OCP microscaling formats with a shared scale per 32-element block.
- NPU: neural processing unit, a low-power matrix engine in client chips.
- NVFP4: NVIDIA’s 4-bit format with an FP8 scale per 16-element block.
- PUE: power usage effectiveness, facility energy divided by IT energy.
- Roofline: performance bound set by the lower of peak compute and intensity times bandwidth.
- Scale-up / scale-out: high-bandwidth links within a rack-scale group versus the data-centre network.
- SIMT: single instruction, multiple threads; the GPU execution model.
- Systolic array: a grid of MAC cells passing data between neighbours, used in TPUs.
- Tensor core: a hardware unit performing small matrix multiply-accumulates per instruction.
- TOPS: tera (10^12) operations per second, usually INT8.
