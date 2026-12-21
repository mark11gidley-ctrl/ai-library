# Chapter 1: Choosing models


Choose the model last, by evaluation, not first, by reputation. Start with the strongest hosted model you can afford to prove the task is possible. Then move down to cheaper, faster or self-hosted models until your evaluation scores start to fall.

## 1.1 The six questions

Every model choice trades off the same six factors. Write your answer to each before you compare vendors.

1. **Capability:** what is the hardest input the system must handle correctly? Test on that, not on average inputs.
2. **Latency:** what time to first token and total response time will users accept? A chat reply and an overnight batch job have different budgets.
3. **Cost:** what is the budget per request or per user per month? Multiply expected tokens by price (Chapter 10).
4. **Data control:** may this data leave your network? Are there residency, retention or contractual limits?
5. **Customisation:** will prompting and retrieval be enough, or do you need to change the weights (Chapter 5)?
6. **Operations:** who will run GPUs, patch inference servers and carry the pager?

## 1.2 Hosted APIs versus open weights

Hosted APIs give you the strongest models with no infrastructure. Open-weight models give you control, privacy and a fixed cost at high volume. Most mature teams use both, routing each request to the cheapest model that passes the evaluation for that request type.

| Factor | Hosted API | Open weights, self-hosted |
| --- | --- | --- |
| Peak capability | Highest available | Strong; usually behind the frontier |
| Time to first prototype | Minutes | Hours to days |
| Cost shape | Per token; scales linearly with use | Per GPU-hour; cheaper at sustained high volume |
| Data control | Contract and vendor settings | Full; data never leaves your hardware |
| Customisation | Prompting, retrieval, some vendor fine-tuning | Any fine-tuning, quantization, decoding change |
| Operational burden | Low; vendor handles scaling and uptime | High; you own serving, scaling and security patches |
| Change risk | Vendor may deprecate or update models | You pin the exact weights |

A common middle path is an open-weight model on a managed inference platform. You keep the ability to move the weights elsewhere while someone else runs the GPUs.

## 1.3 What to check in a model card

- **Context window and maximum output length.** Large windows are useful, but long inputs cost more and models use the middle of a long context less reliably than its start and end ([Liu et al., 2023](https://arxiv.org/abs/2307.03172)).
- **Reasoning modes.** Many current models can spend extra “thinking” tokens before answering. This raises accuracy on multi-step problems and raises cost and latency. Make it a per-request setting, not a global one.
- **Structured output and tool use.** Check for schema-constrained decoding (Chapter 2) and native tool calling (Chapter 4).
- **Modalities.** Images, audio, documents and video input; image or audio output.
- **Licence.** For open weights, read the licence itself. Apache 2.0 and MIT allow broad commercial use. Custom licences may restrict use cases, user counts or use of outputs to train other models.
- **Deprecation policy.** Know how long a model version will stay available and plan the migration path.

## 1.4 The landscape in December 2026

The table is a snapshot to orient you, not a ranking. Rankings change monthly; run your own evaluation.

| Family | Access | Recent releases (as stated by the vendor) | Source |
| --- | --- | --- | --- |
| Anthropic Claude | Hosted API | Fable 5.2, Opus 5.5 (announced 2026-09-22), Sonnet 5.5, Haiku 5.5; 1M-token context | [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview) |
| OpenAI GPT | Hosted API | GPT-6.3 Astra (2026) | [OpenAI announcement](https://openai.com/index/introducing-gpt-6-3-astra/) |
| Google Gemini | Hosted API | Gemini 4 family, listed in Google’s November 2026 update | [Google AI updates, Nov 2026](https://blog.google/innovation-and-ai/technology/ai/google-ai-updates-november-2026/) |
| Google Gemma 4 | Open weights, Apache 2.0 | E2B, E4B, 26B mixture-of-experts, 31B dense (2026-04-02) | [Gemma 4 announcement](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) |
| Alibaba Qwen3.8 | Open weights | Qwen3.8-27B (Apache 2.0) and an open-weight flagship (2026-08-17) | [Alibaba Cloud blog](https://www.alibabacloud.com/blog/alibaba-unveils-qwen3-8-27b-and-releases-weights-of-qwen3-8-flagship-model_603463) |
| DeepSeek V4 | Open weights (V4-Pro, V4-Flash) and API | V4 (2026-04-24); V4.1-Flash API updates through 2026-12-14 | [DeepSeek news](https://www.deepseek.com/en/news/v4-preview/) |
| Mistral 5 | API (open-weight status unverified) | Mistral 5 Nano and Flash public preview (2026-12-17) | [Mistral changelog](https://docs.mistral.ai/resources/changelogs) |

Meta has moved from the Llama brand to a model line called Muse; reports of open-weight Muse releases were not confirmed on an official page at the time of writing.

## 1.5 A selection process that works

1. Write 50 to 200 evaluation cases from real or realistic inputs, including the hard ones (Chapter 6).
2. Run them on the strongest model available to establish a quality ceiling. If it fails, fix the task design before trying other models.
3. Run the same cases on two or three cheaper or self-hostable candidates.
4. Plot quality against cost per 1,000 requests and against p95 latency. Pick the cheapest model within your quality tolerance.
5. Re-run the comparison whenever a vendor releases a new model or you change the prompt.

## 1.6 Keep the model swappable

Wrap every model call behind one interface in your code, so a model change is a configuration change. Log the exact model identifier with every request. Pin model versions in production and never point production at an alias that a vendor can silently update.

The call below uses the Anthropic Python SDK. It is **not run** here because it needs an API key.

```python
from anthropic import Anthropic

client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment
response = client.messages.create(
    model="claude-opus-5-5",          # pin an exact model id from config, not code
    max_tokens=1024,
    system="You are a concise support assistant.",
    messages=[{"role": "user", "content": "How do I reset my password?"}],
)
print(response.content[0].text, response.usage.input_tokens, response.usage.output_tokens)
```
