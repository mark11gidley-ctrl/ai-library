# Chapter 6. Robustness and security


AI systems have an attack surface that ordinary software lacks: an attacker can manipulate inputs, training data or the surrounding context to change what the model does. No current defence is complete, so security for AI means layered safeguards, constant testing and limiting what a compromised model can reach.

## 6.1 A map of attacks

NIST’s *Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations* (NIST AI 100-2 E2025, March 2025) is the standard vocabulary, covering predictive and generative AI ([NIST](https://csrc.nist.gov/pubs/ai/100/2/e2025/final)). MITRE ATLAS catalogues real-world attack techniques against AI systems ([atlas.mitre.org](https://atlas.mitre.org/)), and the OWASP Top 10 for LLM Applications lists the most common application-level risks, with prompt injection first ([OWASP GenAI](https://genai.owasp.org/llm-top-10/)).

| Attack | When it happens | Attacker’s goal | Example |
| --- | --- | --- | --- |
| Adversarial examples | Inference | Cause a misclassification | Imperceptible pixel changes flip an image label |
| Jailbreaks | Inference | Bypass a model’s safety training | Role-play or optimized suffixes elicit harmful instructions |
| Prompt injection | Inference, via data the model reads | Hijack an application or agent | A web page tells an agent to email the user’s files elsewhere |
| Data poisoning and backdoors | Training | Plant hidden behaviour | A trigger phrase makes the model produce gibberish or leak data |
| Model extraction and weight theft | Any time | Steal the model | Querying an API to copy behaviour, or breaching servers that hold weights |
| Privacy attacks | Inference | Recover training data | Extracting memorized personal information (Chapter 8) |

## 6.2 Adversarial examples

Szegedy et al. discovered that small, targeted perturbations can fool image classifiers ([arXiv:1312.6199](https://arxiv.org/abs/1312.6199)). Goodfellow et al. explained this as a consequence of near-linearity and introduced the fast gradient sign method ([arXiv:1412.6572](https://arxiv.org/abs/1412.6572)). Madry et al. framed robustness as a min-max problem and made adversarial training with projected gradient descent the strongest standard defence ([arXiv:1706.06083](https://arxiv.org/abs/1706.06083)). Athalye et al. showed many proposed defences only hid gradients and could be broken by adaptive attacks ([arXiv:1802.00420](https://arxiv.org/abs/1802.00420)). Randomized smoothing gives certified robustness within a bounded radius ([Cohen et al., arXiv:1902.02918](https://arxiv.org/abs/1902.02918)).

The lasting lesson is methodological: evaluate a defence against an attacker who knows about it.

## 6.3 Jailbreaks

A jailbreak gets a model to produce content its safety training was meant to prevent. Wei, Haghtalab and Steinhardt traced jailbreaks to two failure modes: competing objectives, where helpfulness overrides safety, and mismatched generalization, where safety training does not cover unusual inputs such as encoded text ([arXiv:2307.02483](https://arxiv.org/abs/2307.02483)).

Attack styles have multiplied:

- **Optimized suffixes.** Zou et al.’s GCG attack searches for token strings that cause a model to comply, and the strings transfer across models ([arXiv:2307.15043](https://arxiv.org/abs/2307.15043)).
- **Automated attackers.** PAIR uses one model to iteratively refine jailbreak prompts against another ([Chao et al., arXiv:2310.08419](https://arxiv.org/abs/2310.08419)).
- **Long-context attacks.** Many-shot jailbreaking fills a long context window with fake dialogue examples of compliance ([Anil et al., Anthropic, 2024](https://www.anthropic.com/research/many-shot-jailbreaking)).

HarmBench provides a standardized benchmark for comparing attacks and defences ([Mazeika et al., arXiv:2402.04249](https://arxiv.org/abs/2402.04249)). Defences include adversarial training, representation-level methods such as circuit breakers that interrupt harmful internal states ([Zou et al., arXiv:2406.04313](https://arxiv.org/abs/2406.04313)), and separate input and output classifiers. Anthropic’s Constitutional Classifiers, trained on synthetic data generated from a written list of allowed and disallowed content, withstood thousands of hours of bug-bounty red-teaming against universal jailbreaks in its reported tests, at a modest cost in over-refusal ([Sharma et al., arXiv:2501.18837](https://arxiv.org/abs/2501.18837)).

## 6.4 Prompt injection

Prompt injection is the defining security problem of LLM applications and agents. The model cannot reliably tell instructions from its developer or user apart from instructions embedded in data it processes. Perez and Ribeiro demonstrated direct injection ([arXiv:2211.09527](https://arxiv.org/abs/2211.09527)); Greshake et al. showed indirect injection, where malicious instructions hidden in web pages, emails or documents hijack an application that reads them ([arXiv:2302.12173](https://arxiv.org/abs/2302.12173)).

The risk grows with agents that have tools. A common framing is that danger peaks when one system combines access to private data, exposure to untrusted content, and the ability to communicate externally. Benchmarks such as AgentDojo measure how often agents are hijacked ([Debenedetti et al., arXiv:2406.13352](https://arxiv.org/abs/2406.13352)).

Defences fall into two groups:

- **Model-level.** Training models to follow an instruction hierarchy that ranks system, user and tool inputs ([Wallace et al., arXiv:2404.13208](https://arxiv.org/abs/2404.13208)), plus injection classifiers. These reduce attack success but do not eliminate it.
- **System-level.** Designing the application so a hijacked model cannot do much harm: least-privilege tool access, human confirmation for consequential actions, and separating control flow from untrusted data. CaMeL, for example, has a privileged model write a plan that an interpreter enforces, so untrusted data cannot change which actions run ([Debenedetti et al., arXiv:2503.18813](https://arxiv.org/abs/2503.18813)).

## 6.5 Data poisoning and backdoors

An attacker who influences training data can plant behaviour that appears only on a trigger. Gu et al.’s BadNets showed this for image models ([arXiv:1708.06733](https://arxiv.org/abs/1708.06733)). Carlini et al. showed it is practical at web scale, for example by buying expired domains that appear in dataset URL lists ([arXiv:2302.10149](https://arxiv.org/abs/2302.10149)). A 2025 study by Anthropic, the UK AI Security Institute and the Alan Turing Institute found that around 250 poisoned documents were enough to backdoor models from 600 million to 13 billion parameters, roughly independent of model and dataset size ([Souly et al., arXiv:2510.07192](https://arxiv.org/abs/2510.07192)). That result means poisoning does not get harder as training corpora grow. The *Sleeper Agents* work in Chapter 2 showed that backdoors can survive standard safety training.

## 6.6 Model theft and weight security

Model weights are the most valuable and most dangerous asset an AI developer holds: whoever has them can run the model and remove its safeguards. Attacks range from API-based extraction ([Tramèr et al., arXiv:1609.02943](https://arxiv.org/abs/1609.02943); Carlini et al. recovered the embedding projection layer of production models in [arXiv:2403.06634](https://arxiv.org/abs/2403.06634)) to insider threats and nation-state intrusion.

RAND’s *Securing AI Model Weights* (Nevo et al., 2024) defines five security levels, from SL1, which stops amateur attackers, to SL5, intended to resist the most capable state actors, and lists concrete controls for each ([RAND RR-A2849-1](https://www.rand.org/pubs/research_reports/RRA2849-1.html)). Frontier safety frameworks increasingly tie required security levels to capability thresholds (Chapter 9).

Open-weight release is a special case. Once weights are public, safety fine-tuning can be removed cheaply. Research on tamper-resistant safeguards tries to make that harder ([Tamirisa et al., arXiv:2408.00761](https://arxiv.org/abs/2408.00761)), but no method is yet robust. The open-versus-closed debate is covered in Chapter 14.

## 6.7 Practical guidance

- Threat-model every AI application: what the model can read, what it can do, and who controls each input.
- Assume prompt injection will succeed sometimes; limit tool permissions and require confirmation for irreversible actions.
- Track provenance for training and fine-tuning data, and test for backdoor triggers.
- Protect weights with the same seriousness as cryptographic keys, scaled to the model’s risk.
- Test defences with adaptive attackers and standard benchmarks, not just the attacks they were built for.
