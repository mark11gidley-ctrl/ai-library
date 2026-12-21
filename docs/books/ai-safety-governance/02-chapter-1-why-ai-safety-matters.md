# Chapter 1. Why AI safety matters


AI safety matters because general-purpose AI systems are now capable, widely deployed and hard to inspect, so their failures can be large, fast and difficult to reverse. The field exists to make those failures rare, detectable and recoverable.

## 1.1 What makes AI different from other software

Conventional software does what its code says. A modern AI model does what its training process shaped it to do, and nobody wrote those behaviours down line by line. Four properties follow from that.

- **Opacity.** Billions of learned parameters encode the behaviour. Engineers cannot read off why a model produced an answer.
- **Generality.** One model can write code, give medical information, plan a trip and draft a phishing email. Its risk surface is the union of all those uses.
- **Emergence.** Capabilities can appear at scale without being explicitly trained, and evaluations can miss them until after release.
- **Autonomy.** Agentic systems now take sequences of actions in software environments with limited human review of each step.

The *International AI Safety Report 2026*, written by more than 100 experts under the chairmanship of Yoshua Bengio and published on 3 February 2026, found that capabilities kept rising through 2025, especially through methods that spend more computation at inference time, while AI agents became more autonomous but remained unreliable on long, multi-step tasks ([arXiv:2602.21012](https://arxiv.org/abs/2602.21012)).

## 1.2 A working taxonomy of risk

The International AI Safety Report groups risks from general-purpose AI into three families. This book uses the same structure, adding a fourth category for present-day harms that the fairness and privacy literature has documented for years.

| Risk family | What goes wrong | Typical examples | Main chapters |
| --- | --- | --- | --- |
| Malicious use | A person deliberately uses AI to cause harm | Fraud and deepfakes, AI-assisted cyberattacks, uplift toward biological or chemical weapons, disinformation | 6, 7, 10 to 12 |
| Malfunctions | The system behaves in ways its developers did not intend | Hallucinated facts, reward hacking, unreliable agents, loss of control over a misaligned system | 2 to 5, 7 |
| Systemic risks | Harms that arise from widespread deployment rather than one failure | Labour-market disruption, concentration of power, erosion of human skill and autonomy, single points of failure | 9, 14 |
| Present-day harms to people | Unfair or invasive outcomes for individuals and groups | Biased hiring or lending decisions, privacy leakage, toxic content | 8 |

Two earlier works remain the standard entry points. Amodei et al.’s *Concrete Problems in AI Safety* (2016) framed accident risk as five research problems: avoiding negative side effects, avoiding reward hacking, scalable oversight, safe exploration and robustness to distributional shift ([arXiv:1606.06565](https://arxiv.org/abs/1606.06565)). Weidinger et al.’s *Ethical and Social Risks of Harm from Language Models* (2021) organized near-term harms into discrimination, information hazards, misinformation, malicious uses, human-computer interaction harms, and environmental and economic harms ([arXiv:2112.04359](https://arxiv.org/abs/2112.04359)). For catastrophic risk specifically, Hendrycks, Mazeika and Woodside’s *An Overview of Catastrophic AI Risks* (2023) distinguishes malicious use, AI race dynamics, organizational risks and rogue AIs ([arXiv:2306.12001](https://arxiv.org/abs/2306.12001)).

## 1.3 Severity, likelihood and reversibility

Practitioners rank risks on more than probability. Three dimensions matter.

1. **Severity.** How much harm one occurrence would do.
2. **Likelihood.** How probable it is in a given deployment, given the safeguards in place.
3. **Reversibility.** Whether the harm can be undone. A biased loan decision can be appealed; a released pathogen or exfiltrated model weights cannot be recalled.

Irreversible, high-severity risks justify precaution even when their probability is uncertain. That reasoning underpins the capability thresholds in the frontier safety frameworks described in Chapter 9. Critics reply that precaution applied to speculative risks can divert attention and resources from documented harms. Chapter 14 sets out that debate.

## 1.4 Defence in depth

No single technique makes a system safe. The 2026 International AI Safety Report notes that layered, defence-in-depth approaches became more common in 2025, and that the number of companies publishing frontier AI safety frameworks roughly doubled from the year before. A typical stack has several layers, each catching some failures the others miss:

- Training-time alignment (Chapters 2 to 4).
- Pre-deployment evaluation and red-teaming (Chapter 7).
- Runtime safeguards such as input and output classifiers, rate limits and monitoring (Chapter 6).
- Access controls and security for model weights (Chapter 6).
- Organizational governance, incident response and external oversight (Chapters 9 to 13).

## 1.5 Practical guidance

- For any system you build, write down its plausible misuse, malfunction and systemic risks before launch, and name the owner of each.
- Rank them by severity, likelihood and reversibility, not likelihood alone.
- Assume each safeguard will sometimes fail, and design the next layer accordingly.
