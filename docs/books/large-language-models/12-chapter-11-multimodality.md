# Chapter 11. Multimodality


A multimodal model turns images, audio and video into sequences of vectors that live in the same space as text token embeddings, then lets the transformer attend over all of them together. Frontier models in 2026 accept text, images, audio and video natively, and some also generate images and speech.

## 11.1 Turning images into tokens

The Vision Transformer ([ViT, Dosovitskiy et al., 2020](https://arxiv.org/abs/2010.11929)) cuts an image into fixed-size patches, flattens each patch, projects it to a vector and adds a position embedding, then runs a standard transformer encoder over the patch sequence.

**Worked example.** A 336 × 336 pixel image with 14 × 14 patches gives 24 × 24 = 576 patches, so 576 visual tokens, as in LLaVA-1.5. Doubling the resolution to 672 × 672 quadruples the count to 2,304. This quadratic growth is why image tokens dominate context in document and screenshot tasks, and why models tile large images, downsample, or merge neighbouring patch tokens before passing them to the language model.

[CLIP (Radford et al., 2021)](https://arxiv.org/abs/2103.00020) trained an image encoder and a text encoder together on 400 million image–caption pairs with a contrastive loss: matching pairs are pulled together, mismatched pairs pushed apart. The resulting encoders understand images in language-aligned terms, and CLIP-style encoders became the standard vision front end for multimodal LLMs.

## 11.2 Connecting vision to a language model

| Design | How images enter | Examples |
| --- | --- | --- |
| Projector (late fusion) | A pretrained vision encoder’s patch features pass through a small MLP into the LLM’s embedding space and are inserted among text tokens | [LLaVA (Liu et al., 2023)](https://arxiv.org/abs/2304.08485) and most open vision-language models |
| Query bottleneck | A small set of learned queries attends to image features and passes a fixed number of tokens to the LLM | [BLIP-2 (Li et al., 2023)](https://arxiv.org/abs/2301.12597) |
| Cross-attention layers | New layers inside the LLM attend to image features; the LLM’s text path is left mostly unchanged | [Flamingo (Alayrac et al., 2022)](https://arxiv.org/abs/2204.14198) |
| Native early fusion | Images are tokenized (often into discrete codes) and trained jointly with text from the start, in one transformer | [Chameleon (Meta, 2024)](https://arxiv.org/abs/2405.09818); Google describes Gemini 3 as natively multimodal |

A typical projector recipe has two stages: align (train only the projector on image–caption pairs, with encoder and LLM frozen), then instruction-tune (unfreeze the LLM, and sometimes the encoder, on visual question answering, charts, documents, screenshots and multi-image conversations). Native models instead include image, audio and video data throughout pretraining, which tends to give better cross-modal reasoning at much greater cost.

## 11.3 Audio and speech

Speech input is converted to a spectrogram and encoded into frames. [Whisper (Radford et al., 2022)](https://arxiv.org/abs/2212.04356), an encoder–decoder trained on 680,000 hours of weakly labelled audio, became the common speech encoder and a strong standalone recognizer. Early voice assistants chained three models: speech recognition, an LLM and text-to-speech, losing tone and adding latency at each hop. Since GPT-4o (May 2024), leading systems process and produce audio within one model, using audio tokenizers (neural codecs that compress audio into discrete tokens) so the model can hear emotion and interruptions and respond in a few hundred milliseconds.

## 11.4 Video

Video is a sequence of images plus audio, which makes it the most token-hungry modality. Models sample frames (often one or two per second), encode each frame, compress tokens across neighbouring frames, and attach timestamps so the model can answer “when” questions. Long video understanding is largely a long-context problem (Chapter 5).

## 11.5 Generating images and other media

Two routes coexist. In the modular route, the LLM writes a prompt or conditioning vector for a separate diffusion model. In the unified route, the model generates image tokens autoregressively (or with a diffusion head) inside the same transformer, which allows precise editing through conversation and accurate text rendering in images. Several 2025–2026 products, such as Google’s Gemini image models, follow the unified or tightly coupled approach, though most labs do not publish full details.

## 11.6 Distinct failure modes

- **Resolution limits.** Small text, dense tables and fine detail are lost when images are downsampled.
- **Counting and spatial relations.** Models still miscount objects and confuse left and right more often than people.
- **Visual hallucination.** Models describe objects that are not there, often ones that are typically present in similar scenes.
- **Prompt injection through images.** Text hidden in an image or a web page screenshot can carry instructions the model may follow, a security problem for agents that read screens (Chapter 15).

## Key takeaways

Every modality is turned into vectors in the model’s embedding space: patches for images, frames or codec tokens for audio, sampled frames for video. Most open models attach a pretrained encoder through a projector; frontier models increasingly train on all modalities natively. Token count per image and per second of video is the main cost driver.
