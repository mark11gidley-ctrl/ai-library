# Chapter 8: Serving and inference optimization


Serving a language model is mostly a memory problem. Generating each new token requires reading all the model weights and the growing key-value (KV) cache from GPU memory, so throughput is limited by memory bandwidth and capacity more than by arithmetic. Nearly every optimisation in this chapter either shrinks what must be read or reads it once for many requests.

## 8.1 Two phases, four metrics

Inference has two phases. **Prefill** processes the whole prompt in parallel and is compute-bound. **Decode** produces one token at a time per sequence and is memory-bound. Measure them separately:

- **Time to first token (TTFT):** dominated by queueing and prefill. Drives perceived responsiveness.
- **Inter-token latency:** the gap between streamed tokens during decode. Users notice when it drops below reading speed.
- **Throughput:** tokens per second across all users. Drives cost.
- **Goodput:** requests per second that meet your latency targets. This is the number to optimise, because throughput gained by breaking latency targets is not a win.

## 8.2 The KV cache

For every token in every active sequence, each layer stores a key and a value vector. Its size is 2 × layers × KV heads × head dimension × sequence length × batch × bytes per value. For a model with 32 layers, 8 KV heads and head dimension 128, serving 8 concurrent 32,000-token contexts in 16-bit precision, that is about 34 GB, on top of the weights (computed in the example below). Long contexts and high concurrency are therefore memory-expensive. Grouped-query attention, which shares KV heads across query heads, KV-cache quantization and prefix sharing all attack this cost.

## 8.3 Batching and memory management

- **Continuous batching** adds and removes sequences from the running batch at every decoding step, instead of waiting for a whole batch to finish. It was introduced in the Orca serving system ([Yu et al., OSDI 2022](https://www.usenix.org/conference/osdi22/presentation/yu)) and is now standard.
- **PagedAttention** stores the KV cache in fixed-size blocks, like virtual-memory pages, eliminating most fragmentation and enabling sharing between sequences. It is the core of vLLM ([Kwon et al., 2023](https://arxiv.org/abs/2309.06180)).
- **Prefix caching** reuses the KV cache for shared prompt prefixes, such as a long system prompt, across requests. SGLang’s RadixAttention organises cached prefixes in a radix tree for automatic reuse ([Zheng et al., 2023](https://arxiv.org/abs/2312.07104)).
- **FlashAttention** computes exact attention with far less memory traffic by tiling the computation in fast on-chip memory ([Dao et al., 2022](https://arxiv.org/abs/2205.14135)).

## 8.4 Quantization

Quantization stores weights, and sometimes activations and the KV cache, in fewer bits. Going from 16-bit to 8-bit halves memory and bandwidth; 4-bit quarters them. Quality loss is usually small at 8 bits and task-dependent at 4 bits, so always re-run your evaluation on the quantized model.

| Method | Idea | Source |
| --- | --- | --- |
| LLM.int8() | 8-bit matrix multiplication, with outlier features kept in 16-bit | [Dettmers et al., 2022](https://arxiv.org/abs/2208.07339) |
| GPTQ | One-shot 3 to 4-bit weight quantization using approximate second-order information | [Frantar et al., 2022](https://arxiv.org/abs/2210.17323) |
| AWQ | Protects the most important weights, chosen by activation magnitude | [Lin et al., 2023](https://arxiv.org/abs/2306.00978) |
| SmoothQuant | Moves quantization difficulty from activations to weights, enabling 8-bit weights and activations | [Xiao et al., 2022](https://arxiv.org/abs/2211.10438) |

For CPUs, laptops and edge devices, llama.cpp and its GGUF file format offer many quantization levels (Chapter 12). On recent data-centre GPUs, 8-bit floating point (FP8) is widely supported by inference servers.

## 8.5 Speculative decoding

A small draft model proposes several tokens; the large model verifies them in one parallel pass and keeps the longest correct run. The output distribution is identical to the large model’s, and latency drops when the draft is often right ([Leviathan et al., 2022](https://arxiv.org/abs/2211.17192)). Later methods such as EAGLE draft from the large model’s own features for higher acceptance rates ([Li et al., 2024](https://arxiv.org/abs/2401.15077)). Gains are largest for predictable outputs such as code edits and structured data.

## 8.6 Worked example

This code quantizes a weight matrix to int8 with one scale per output channel, sizes a KV cache, and implements an asynchronous micro-batcher that groups concurrent requests for an embedding or classification model. **Tested** (prints a relative error of 0.0085, a 4× size reduction, a 34.4 GB KV cache and batch sizes of 16, 16 and 8):

```python
"""int8 weight quantization, KV-cache sizing and an async micro-batcher."""
import asyncio, numpy as np

def quantize_int8(W: np.ndarray):
    scale = np.abs(W).max(axis=1, keepdims=True) / 127.0      # one scale per output channel
    return np.clip(np.round(W / scale), -127, 127).astype(np.int8), scale.astype(np.float32)

def kv_cache_gb(layers, kv_heads, head_dim, seq_len, batch, bytes_per=2):
    return 2 * layers * kv_heads * head_dim * seq_len * batch * bytes_per / 1e9   # 2 = keys + values

class MicroBatcher:
    """Collect requests for up to max_wait seconds or max_batch items, then run them together."""
    def __init__(self, fn, max_batch=16, max_wait=0.01):
        self.fn, self.max_batch, self.max_wait, self.q = fn, max_batch, max_wait, asyncio.Queue()
    async def submit(self, x):
        fut = asyncio.get_running_loop().create_future(); await self.q.put((x, fut)); return await fut
    async def worker(self):
        while True:
            items = [await self.q.get()]
            deadline = asyncio.get_running_loop().time() + self.max_wait
            while len(items) < self.max_batch:
                timeout = deadline - asyncio.get_running_loop().time()
                if timeout <= 0: break
                try: items.append(await asyncio.wait_for(self.q.get(), timeout))
                except asyncio.TimeoutError: break
            for (_, fut), y in zip(items, self.fn([x for x, _ in items])): fut.set_result(y)

async def demo():
    sizes = []
    def model(batch): sizes.append(len(batch)); return [x * 2 for x in batch]
    b = MicroBatcher(model); task = asyncio.create_task(b.worker())
    out = await asyncio.gather(*(b.submit(i) for i in range(40)))
    task.cancel(); return out, sizes

if __name__ == "__main__":
    W = np.random.default_rng(0).standard_normal((1024, 1024)).astype(np.float32)
    q, s = quantize_int8(W)
    err = np.abs(W - q * s).mean() / np.abs(W).mean()
    print(f"int8 relative error {err:.4f}, size {W.nbytes/q.nbytes:.0f}x smaller"); assert err < 0.01
    # example: 32 layers, 8 KV heads (GQA), head_dim 128, 32k context, batch 8, fp16
    print(f"KV cache {kv_cache_gb(32, 8, 128, 32_768, 8):.1f} GB")
    out, sizes = asyncio.run(demo()); print("batch sizes", sizes)
    assert out == [i * 2 for i in range(40)] and max(sizes) <= 16
```

## 8.7 Choosing an inference server

| Server | Best for | Status, December 2026 |
| --- | --- | --- |
| [vLLM](https://pypi.org/project/vllm/) | General-purpose high-throughput GPU serving, many model architectures, multi-LoRA | Active; v0.35.0 released 2026-12-08 |
| [SGLang](https://pypi.org/project/sglang/) | Heavy prefix reuse, structured generation, agent workloads | Active; v1.0.0 released 2026-12-01 |
| [TensorRT-LLM](https://pypi.org/project/tensorrt-llm/) | Peak performance on NVIDIA hardware | Active; v1.3.0 released 2026-11-20 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | CPUs, Apple silicon, edge devices, GGUF quantized models | Active; frequent numbered builds |
| [Ollama](https://github.com/ollama/ollama) | Simple local development and desktop use | Active |
| [Hugging Face TGI](https://huggingface.co/docs/text-generation-inference/index) | Existing deployments only | In maintenance mode; Hugging Face recommends vLLM, SGLang, llama.cpp or MLX for new work |

All of the active servers expose an OpenAI-compatible HTTP API, so your application code can switch between them and hosted providers with a configuration change.

## 8.8 Caching above the model

- **Exact response cache:** key on a hash of the model id, prompt version and full input. Safe and simple for repeated identical requests such as classification of common inputs.
- **Semantic cache:** return a stored answer when a new query’s embedding is close to a past one. It can return a confidently wrong answer to a subtly different question, so use it only for low-risk, high-repetition traffic, with a strict similarity threshold, and never across users when answers depend on user data.
- **Provider prompt caching:** covered in Chapter 10; usually the biggest single saving for hosted models.
