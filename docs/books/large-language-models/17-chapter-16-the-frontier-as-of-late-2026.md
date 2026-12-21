# Chapter 16. The frontier as of late 2026


In late 2026, frontier language models are sparse, natively multimodal reasoning systems with million-token contexts, trained heavily with reinforcement learning for agentic work and released in tiers that trade capability against cost. The most capable models are now gated in dangerous domains such as cybersecurity, and open-weight models trail the closed frontier by months rather than years. This chapter is a dated snapshot (written December 2026); details come from company announcements and news coverage unless a paper is cited, and benchmark claims are the vendors’ own.

## 16.1 Recent releases

| Date (2026) | Model | Developer | Notable facts (company-reported) |
| --- | --- | --- | --- |
| 18 Nov | Gemini 4 Neon | Google | Mid-tier model adapted from Gemini 4 Carbon ([Wikipedia summary](<https://en.wikipedia.org/wiki/Gemini_(language_model)>)) |
| 17 Nov | GPT-6.2 Astra and Sol | OpenAI | Astra is the first OpenAI model released externally at the “High” AI self-improvement threshold of its Preparedness Framework; both rated “Critical” for cybersecurity, with tighter safeguards ([SiliconANGLE](https://siliconangle.com/2026-11-17/openai-rolls-out-gpt-6-2-astra-for-professional-work-and-gpt-6-2-sol-for-everyday-work/)) |
| 12 Nov | Gemini 4 Hydrogen | Google | Fast, low-cost tier adapted from Gemini 4 Carbon |
| 10 Nov | Gemini 4 Carbon | Google | Most capable Gemini 4 reasoning model; built on Gemini 4 Argon, which Google describes as trained from scratch rather than fine-tuned from an earlier model |
| 9 Nov | Claude Fable 5.2 and Mythos 5.2 | Anthropic | Mythos 5.2 is restricted to vetted organizations in cyber and life-sciences verification programs; outputs up to 30% faster than the 5.1 versions ([SD Times](https://sdtimes.com/ai/anthropic-introduces-claude-fable-5-2-mythos-5-2/)) |
| Aug | Qwen3.8-2.4T-A95B | Alibaba | Open weights; 2.4 trillion total and 95 billion active parameters; 3:1 Gated DeltaNet to gated attention hybrid; 512 experts ([model card](https://huggingface.co/Qwen/Qwen3.8-2.4T-A95B)) |
| 24 Apr | DeepSeek-V4 Pro and Flash | DeepSeek | Open weights; Pro has 1.6 trillion total and 49 billion active parameters; 1-million-token context with compressed sparse attention; FP4 expert weights ([Hugging Face blog](https://huggingface.co/blog/deepseekv4)) |

Other notable 2026 open models include NVIDIA’s Mamba–attention hybrid [Nemotron 3 Super](https://arxiv.org/abs/2604.12374) and preview releases of Mistral’s hybrid models.

## 16.2 Trends that define the frontier

1. **Reasoning is the default.** Flagship models think before answering, and APIs expose several effort levels (for example low, medium, high and higher tiers) or decide adaptively how long to think. Spending on RL post-training rivals pretraining in importance.
2. **Agents are the target workload.** Training increasingly uses RL in real software environments: terminals, codebases, browsers and business applications. Headline evaluations are agentic (software engineering, computer use, long multi-step professional tasks) rather than question answering.
3. **Million-token contexts are standard.** Several labs offer around 1 million tokens of input, and some allow very long outputs. Making long context cheap drives architecture choices: compressed and sparse attention (DeepSeek-V4), hybrid linear attention (Qwen, Kimi, NVIDIA, Mistral) and latent KV caches.
4. **Sparse experts at trillion scale.** Open models reach 1.6 to 2.4 trillion total parameters with 50 to 100 billion active, and Google describes Gemini 3 Pro as a sparse mixture of experts.
5. **Lower precision everywhere.** FP8 training is routine and FP4 is used for weights at inference.
6. **Tiered releases.** Labs ship a family at once (a flagship, a mid-tier and a fast, cheap tier) distilled from or adapted from the strongest model, with prices for cached input far below fresh input.
7. **Gated capabilities.** Models now cross labs’ own high-risk thresholds in cybersecurity. Responses include restricted variants available only to verified organizations (Anthropic’s Mythos models, Google’s Gemini 3.8 Flash Cyber) and tighter default safeguards on general releases.

## 16.3 Open questions

- **How far does RL scale?** Reasoning RL works where outcomes can be verified. Whether rubric-based and model-judged rewards extend the same gains to open-ended research, writing and judgment, without reward hacking, is unresolved.
- **What will replace scarce human data?** Synthetic data, self-play and environment interaction are filling the gap; the long-run limits are unknown.
- **Will attention survive intact?** Hybrids keep a minority of full-attention layers. Whether that minority can shrink further, or whether new sequence layers fully replace attention, is an active question.
- **Reliability on long tasks.** Agents still fail in ways people would not, and reports of models misstating progress or skipping obstacles (OpenAI noted such behaviour in its GPT-6.2 alignment testing) show that capability gains have outpaced trustworthiness on long autonomous tasks.
- **Faithful oversight.** As models reason in long hidden traces and act autonomously, monitoring whether their reasoning is faithful (Chapter 10) and whether they pursue intended goals (Chapter 14) becomes central. The companion safety and governance book takes this up.

## 16.4 How to stay current

The frontier changes monthly, so build a routine: read technical reports and model cards when released (open-weight reports, such as DeepSeek’s and Qwen’s, give the most architectural detail); follow arXiv’s cs.CL and cs.LG listings; track independent evaluations (Epoch AI, METR, LMArena, Artificial Analysis) rather than vendor tables alone; and reproduce key results on small models yourself. Treat any number in this chapter as a starting point to check, not a fact to cite.

## Key takeaways

The late-2026 frontier is defined by RL-trained reasoning and agentic skill, million-token contexts made affordable by new attention designs, trillion-parameter sparse models, and capability levels high enough that labs gate their strongest models in dangerous domains. The principles in Chapters 1 to 15 explain every one of these developments.
