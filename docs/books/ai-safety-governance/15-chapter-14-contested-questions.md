# Chapter 14. Contested questions


Informed experts still disagree sharply about how dangerous advanced AI is, how fast it is improving, and what to do about it. A professional in this field should be able to state each major position in terms its holders would accept, and know what evidence would change the debate. This chapter presents the main positions without choosing among them.

## 14.1 How large are catastrophic risks?

- **Serious concern.** In May 2023, hundreds of researchers and executives signed the Center for AI Safety’s one-sentence statement that mitigating the risk of extinction from AI should be a global priority alongside pandemics and nuclear war ([CAIS](https://www.safe.ai/work/statement-on-ai-risk)). A 2023 survey of 2,778 published AI researchers found a median 5 percent probability of extremely bad outcomes such as human extinction ([Grace et al., arXiv:2401.02843](https://arxiv.org/abs/2401.02843)). Holders of this view point to rapid capability gains, early evidence of deceptive behaviour in tests (Chapter 2), and the difficulty of oversight (Chapter 4).
- **Skepticism.** Others argue these risks are speculative and that AI is better understood as a normal, if transformative, technology whose effects will unfold over decades through gradual adoption, giving institutions time to adapt. Narayanan and Kapoor make this case in *AI as Normal Technology* ([Knight First Amendment Institute, 2025](https://knightcolumbia.org/content/ai-as-normal-technology)). Skeptics note that the same survey showed very wide disagreement and that forecasts by researchers have a poor track record.

What would move the debate: evidence about whether misaligned behaviour emerges in realistic deployments rather than constructed tests, and whether capability trends such as METR’s task-horizon doubling continue (Chapter 7).

## 14.2 Present harms versus future risks

One camp, often associated with AI ethics, argues that focus on hypothetical catastrophe distracts from documented harms happening now: discrimination, surveillance, labour exploitation and concentration of power (Chapter 8). Another, often associated with AI safety, argues that the stakes of catastrophic risk justify attention even at low probability. Many practitioners reject the split, noting that the same tools, such as evaluations, transparency, incident reporting and accountability, address both, and that both communities share an interest in holding developers to account.

## 14.3 Open versus closed model weights

| Position | Main arguments |
| --- | --- |
| For open weights | Enables independent research, auditing and interpretability; prevents concentration of power in a few firms; lets organizations run models privately; the marginal risk over closed models and existing tools is often small ([Kapoor et al., arXiv:2403.07918](https://arxiv.org/abs/2403.07918)) |
| For restricting release of the most capable models | Safeguards can be removed cheaply once weights are public (Chapters 5 and 6); release is irreversible; models at dangerous-capability thresholds should not be freely available ([Seger et al., arXiv:2311.09227](https://arxiv.org/abs/2311.09227)) |

Kapoor et al. propose judging openness by marginal risk: how much a release adds to what attackers could already do with closed models, search engines and other tools. A growing middle position supports open release for most models while applying staged or restricted access above specific capability thresholds.

## 14.4 Should regulation be based on compute?

Laws such as the EU AI Act (10^25 operations) and California’s SB 53 (10^26) use training compute as a trigger. Heim and Koessler argue compute is a useful initial filter because it is measurable, quantifiable before training, and correlated with capability ([arXiv:2405.10799](https://arxiv.org/abs/2405.10799)). Hooker argues compute is a poor proxy, because efficiency gains, distillation and inference-time compute let smaller training runs achieve high capability ([arXiv:2407.05694](https://arxiv.org/abs/2407.05694)). Most proposals now treat compute as a first screen combined with capability evaluations.

## 14.5 How fast is AI progressing?

Forecasts range widely. Scenarios such as *AI 2027* by Kokotajlo and colleagues describe AI systems automating AI research within a few years ([ai-2027.com](https://ai-2027.com/)), while the normal-technology view expects slow diffusion through the economy. Agreement exists on narrower facts: benchmark performance and task horizons have risen fast, and real-world adoption and reliability lag behind benchmark results. The International AI Safety Report describes this as an evidence dilemma: acting early risks wasted effort on risks that do not materialize, while waiting for clear evidence may leave too little time to respond.

## 14.6 Regulation and competition

Some argue that strict rules hand advantage to less careful competitors, including other countries, and that innovation should come first with regulation targeted at proven harms. Others argue that clear rules build public trust, prevent a race to the bottom on safety, and that unregulated races are themselves a risk factor ([Hendrycks et al., arXiv:2306.12001](https://arxiv.org/abs/2306.12001)). The 2025 to 2026 shift in US policy toward deregulation and the EU’s postponement of high-risk obligations both reflect this debate (Chapters 10 and 11).

## 14.7 Other open questions

- **Whose values?** Alignment to whom, when people disagree? Approaches range from developer-written specifications to public input processes such as Collective Constitutional AI (Chapter 3).
- **Training data and copyright.** Whether training on copyrighted works without permission is lawful is being decided in courts in several countries, with differing early outcomes.
- **AI welfare.** Some philosophers and researchers argue that the possibility of AI systems having morally relevant experiences deserves serious study now ([Long, Sebo et al., arXiv:2411.00986](https://arxiv.org/abs/2411.00986)); others consider this premature.

## 14.8 How to engage these debates

- State the strongest version of a view you disagree with before arguing against it.
- Separate empirical disagreements, which evidence can settle, from value disagreements, which it cannot.
- Prefer policies that are robust across positions, such as transparency and incident reporting, when uncertainty is high.
