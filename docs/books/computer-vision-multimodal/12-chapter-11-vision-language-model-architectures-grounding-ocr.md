# Chapter 11. Vision-language model architectures, grounding, OCR and documents


A vision-language model (VLM) takes images or video plus text and produces text, and increasingly coordinates, boxes or actions. The dominant 2026 recipe connects a pretrained vision encoder to a pretrained large language model through a small connector, then trains in stages. Natively multimodal models trained on interleaved data from the start sit at the frontier.

## 11.1 Three architectural patterns

| Pattern | How vision enters the LLM | Examples |
| --- | --- | --- |
| Cross-attention fusion | Visual features enter through new cross-attention layers inserted into a frozen LLM | Flamingo (Alayrac et al., NeurIPS 2022), Llama 3.2 Vision |
| Query-based bottleneck | A small set of learned queries attends to image features and outputs a fixed number of tokens | BLIP-2 Q-Former (Li et al., ICML 2023), Flamingo’s Perceiver Resampler |
| Projector into the token stream (“LLaVA-style”) | An MLP maps each visual patch embedding into the LLM embedding space; visual tokens are concatenated with text tokens | LLaVA (Liu et al., NeurIPS 2023), LLaVA-1.5, Qwen-VL series, InternVL, PaliGemma, Molmo |
| Native early fusion | Images are tokenized (discrete or continuous) and trained jointly with text from scratch | Chameleon (Meta, 2024); frontier proprietary models describe themselves as natively multimodal |

The projector pattern won for open models because it is simple, preserves spatial detail and lets the LLM attend to every visual token. Its cost is token count, which drives most VLM engineering.

## 11.2 Visual tokens, resolution and compression

**Worked example: the visual token budget.** A 336×336 image through a ViT-L/14 encoder gives (336/14)² = 576 tokens (LLaVA-1.5). Document reading needs higher resolution, so “AnyRes” tiling (LLaVA-NeXT) splits a high-resolution image into, say, four 336×336 tiles plus a downsampled global view: 5 × 576 = 2,880 tokens. Qwen2-VL (Wang et al., arXiv:2409.12191, 2024) instead processes images at native resolution and merges each 2×2 group of adjacent 14×14 patches into one token, so each token covers 28×28 pixels; a 1,344×896 page then costs 48 × 32 = 1,536 tokens. At a few thousand tokens per image, a 100-frame video would cost hundreds of thousands of tokens, which is why video VLMs sample frames sparsely and pool aggressively.

Techniques to control the budget:

- **Dynamic or native resolution** with 2D rotary position embeddings (Qwen2-VL’s M-RoPE, extended in Qwen2.5-VL and Qwen3-VL).
- **Token merging** inside the connector (2×2 pixel-shuffle or pooling), used by InternVL and Qwen.
- **Resamplers** that emit a fixed number of tokens regardless of input size.
- **Efficient high-resolution encoders.** FastVLM (Vasu et al., CVPR 2025) uses a hybrid convolutional–transformer encoder (FastViTHD) that outputs fewer tokens at high resolution, cutting time to first token substantially on-device.
- **Developer-facing controls.** Commercial APIs expose a resolution or detail setting that trades accuracy for cost, for example Gemini 3’s media\_resolution parameter.

## 11.3 Training stages

1. **Connector alignment:** freeze encoder and LLM; train the projector on image–caption pairs so visual tokens land in the LLM’s embedding space.
2. **Multimodal pretraining:** unfreeze more parameters and train on large interleaved image–text documents, OCR data, charts, grounding data and video.
3. **Visual instruction tuning:** train on (image, instruction, response) conversations. LLaVA bootstrapped this data by prompting a text-only LLM with image captions and boxes; later work uses human-written and model-generated data at scale. Molmo (Deitke et al., CVPR 2025) showed that high-quality human-annotated data (PixMo, including dense spoken descriptions and pointing data) lets fully open models compete without distilling from proprietary VLMs.
4. **Preference optimization and reinforcement learning:** DPO or RL with verifiable rewards (for example correct answers to visual math or grounding tasks) to reduce hallucination and add step-by-step visual reasoning (“thinking” modes).

## 11.4 Grounding: connecting words to pixels

Grounding means linking language to specific image regions: referring expression comprehension (“the mug left of the laptop” → box), phrase grounding, pointing and segmentation.

- **Coordinates as text.** Kosmos-2 (Peng et al., 2023), Shikra (Chen et al., 2023) and Qwen-VL output boxes as tokens, either quantized location tokens or plain numbers. Qwen2.5-VL emits absolute pixel coordinates; check each model’s convention (absolute pixels, normalized 0–1, or 0–1000) before parsing.
- **Pointing.** Molmo outputs 2D points, which are cheaper to annotate than boxes and useful for counting (“point to every apple”) and for robot or UI targets.
- **Segmentation via a mask decoder.** LISA (Lai et al., CVPR 2024) adds a special token whose embedding prompts a SAM-style decoder, producing masks from reasoning queries.
- **GUI grounding.** Computer-use agents must locate buttons and fields on screenshots; benchmarks such as ScreenSpot measure click accuracy. Frontier models in late 2025 marketed screen understanding and pixel-precise pointing as headline features.

## 11.5 OCR and document understanding

Documents combine text, layout, tables, charts and figures. Approaches evolved in three steps:

1. **OCR pipelines plus layout models.** A text detector and recognizer extract words and boxes; LayoutLM (Xu et al., KDD 2020) and LayoutLMv3 (Huang et al., 2022) jointly encode text, position and image patches for forms and receipts.
2. **OCR-free models.** Donut (Kim et al., ECCV 2022) and Pix2Struct (Lee et al., ICML 2023) read pixels directly and generate structured output; Nougat (Blecher et al., 2023) converts scientific PDFs to markup including LaTeX.
3. **General VLMs at high resolution.** Modern VLMs read dense documents, answer questions across pages, and *derender* pages, charts and tables into HTML, Markdown or LaTeX.

| Benchmark | Tests |
| --- | --- |
| DocVQA (Mathew et al., WACV 2021) | Questions on scanned documents (ANLS metric) |
| ChartQA (Masry et al., 2022) | Reasoning over chart values |
| InfographicVQA | Layout-heavy graphics |
| OCRBench (Liu et al., 2024) | Broad text recognition and text-centric QA |
| CharXiv (Wang et al., NeurIPS 2024) | Realistic charts from scientific papers; descriptive and reasoning questions |

Production advice: for regulated workflows (invoices, claims, medical records), keep a deterministic OCR layer whose output can be audited, use the VLM for structure and reasoning, and validate extracted fields against business rules.

## 11.6 Hallucination and reliability

VLMs describe objects that are not present, misread numbers and over-trust text priors. Measure object hallucination with POPE (Li et al., EMNLP 2023) and CHAIR (Rohrbach et al., EMNLP 2018). Mitigations include higher input resolution, grounding outputs in coordinates that can be checked, preference training on hallucination pairs, and asking the model to cite regions. See the companion *Large Language Models in Depth* volume for decoding and alignment methods that carry over.

## 11.7 Representative open model families (late 2025)

| Family | Notable traits |
| --- | --- |
| Qwen3-VL (Alibaba; [arXiv:2511.21631](https://arxiv.org/abs/2511.21631), November 2025) | Dense 2B–32B and MoE 30B-A3B and 235B-A22B models; native 256K context for interleaved text, images and video; interleaved-MRoPE, DeepStack multi-level vision features, text timestamps for video grounding |
| InternVL series (Shanghai AI Lab) | Large InternViT encoders, dynamic tiling, strong benchmark results |
| Molmo (Ai2) | Fully open weights and data, pointing outputs |
| PaliGemma 2 (Google, 2024) | SigLIP plus Gemma 2; built for fine-tuning on specific tasks |
| Llama 3.2 Vision (Meta, 2024) | Cross-attention adapters on Llama 3.1 |

## Chapter summary

- Most VLMs connect a ViT encoder to an LLM through an MLP projector; cross-attention and resamplers are alternatives.
- Visual token count is the central cost; native resolution, merging and efficient encoders control it.
- Training runs alignment, multimodal pretraining, instruction tuning and preference or RL stages.
- Grounding outputs (boxes, points, masks) make answers checkable and enable agents and robots.
- Document AI moved from OCR pipelines to OCR-free models to high-resolution general VLMs; keep auditable OCR where regulation demands.

## Reading list

- Alayrac, J.-B. et al. “Flamingo: a Visual Language Model for Few-Shot Learning.” *NeurIPS*, 2022.
- Li, J. et al. “BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models.” *ICML*, 2023.
- Liu, H. et al. “Visual Instruction Tuning.” *NeurIPS*, 2023.
- Wang, P. et al. “Qwen2-VL: Enhancing Vision-Language Model’s Perception of the World at Any Resolution.” arXiv:2409.12191, 2024.
- Deitke, M. et al. “Molmo and PixMo: Open Weights and Open Data for State-of-the-Art Vision-Language Models.” *CVPR*, 2025.
- Kim, G. et al. “OCR-free Document Understanding Transformer.” *ECCV*, 2022.
- Qwen Team. “Qwen3-VL Technical Report.” [arXiv:2511.21631](https://arxiv.org/abs/2511.21631), 2025.
