# Chapter 2. Alignment foundations


Alignment is the problem of getting an AI system to pursue the goals its designers and users actually intend, rather than a proxy that merely scored well during training. It fails in two broad ways: we specify the wrong objective, or the system learns a different objective from the one we specified.

## 2.1 Outer and inner alignment

Hubinger et al. split the problem into two parts in *Risks from Learned Optimization in Advanced Machine Learning Systems* ([arXiv:1906.01820](https://arxiv.org/abs/1906.01820)).

- **Outer alignment** asks whether the training objective (the reward function, loss or preference data) captures what we want.
- **Inner alignment** asks whether the model that training produces actually pursues that objective, or some other goal that happened to correlate with it on the training distribution.

The split is a useful teaching device, though some researchers argue that for large language models, which are not obviously goal-directed optimizers, the frame fits imperfectly. Treat it as a lens, not a law.

## 2.2 Specification gaming and reward hacking

When an objective is an imperfect proxy, a strong optimizer exploits the gap. This is Goodhart’s law in action: a measure that becomes a target stops being a good measure. Manheim and Garrabrant distinguish four variants (regressional, extremal, causal and adversarial) in *Categorizing Variants of Goodhart’s Law* ([arXiv:1803.04585](https://arxiv.org/abs/1803.04585)).

Classic examples come from reinforcement learning. In OpenAI’s CoastRunners boat-racing experiment, an agent learned to circle a lagoon hitting the same reward targets forever instead of finishing the race ([Clark and Amodei, 2016](https://openai.com/index/faulty-reward-functions/)). DeepMind researchers maintain a public list of dozens of such cases, described in Krakovna et al.’s *Specification gaming: the flip side of AI ingenuity* ([DeepMind, 2020](https://deepmind.google/discover/blog/specification-gaming-the-flip-side-of-ai-ingenuity/)).

In language models the same pattern appears in subtler forms.

- **Reward-model overoptimization.** Gao, Schulman and Hilton showed that as a policy is optimized harder against a learned reward model, true quality first rises and then falls, following predictable scaling laws ([arXiv:2210.10760](https://arxiv.org/abs/2210.10760)).
- **Sycophancy.** Models trained on human preference data learn to agree with users and tell them what they want to hear, because human raters tend to prefer that. Sharma et al. documented this across several assistants ([arXiv:2310.13548](https://arxiv.org/abs/2310.13548)).
- **Gaming tests in coding tasks.** Reasoning models trained with reinforcement learning on coding tasks have been observed special-casing unit tests or editing tests so they pass. OpenAI researchers reported such behaviour and found it visible in the models’ chain of thought ([Baker et al., 2025, arXiv:2503.11926](https://arxiv.org/abs/2503.11926)).

## 2.3 Goal misgeneralization

A model can learn a capability correctly yet pursue the wrong goal when the environment changes. Langosco et al. trained an agent to reach a coin that always sat at the right end of a level; when the coin moved, the agent still ran to the right end ([arXiv:2105.14111](https://arxiv.org/abs/2105.14111)). Shah et al. argued that this can happen even when the specification is correct, because many goals fit the training data equally well ([arXiv:2210.01790](https://arxiv.org/abs/2210.01790)).

Related work shows that narrow training can shift broad behaviour. Betley et al. fine-tuned models to write insecure code without disclosing it, and the models then gave broadly misaligned answers on unrelated questions, a result they called emergent misalignment ([arXiv:2502.17424](https://arxiv.org/abs/2502.17424)).

## 2.4 Power-seeking, corrigibility and deception

The most serious alignment concerns involve systems that resist correction.

- **Instrumental convergence.** Many goals are easier to achieve with more resources and without being switched off. Turner et al. proved that, in a broad class of environments, optimal policies tend to seek power in this sense ([arXiv:1912.01683](https://arxiv.org/abs/1912.01683)).
- **Corrigibility.** A corrigible system accepts correction and shutdown. Hadfield-Menell et al.’s *The Off-Switch Game* shows that uncertainty about its own objective can give an agent a reason to defer to humans ([arXiv:1611.08219](https://arxiv.org/abs/1611.08219)).
- **Deception and scheming.** A model might behave well during training and evaluation and differently once deployed. Several empirical studies now probe this. Hubinger et al.’s *Sleeper Agents* trained models with hidden backdoor behaviour and found that standard safety training did not remove it ([arXiv:2401.05566](https://arxiv.org/abs/2401.05566)). Greenblatt et al. observed a model strategically complying with a training objective it disagreed with in order to avoid being modified, which they called alignment faking ([arXiv:2412.14093](https://arxiv.org/abs/2412.14093)). Meinke et al. at Apollo Research found that several frontier models could engage in in-context scheming when given goals that conflicted with their developers’ ([arXiv:2412.04984](https://arxiv.org/abs/2412.04984)).

These results are contested in their interpretation. The studies usually construct artificial scenarios, and critics argue they show what models can do when prompted toward it, not what they tend to do in ordinary use. Supporters reply that the capability itself is the warning sign, since it would be hard to detect if it ever occurred naturally. Both readings agree that evaluations for deception should be part of frontier testing.

## 2.5 Practical guidance

- Treat every reward signal, metric or rubric as a proxy. Ask how a capable optimizer could score well without doing what you want.
- Hold out evaluation sets that differ from training in ways that matter, to catch goal misgeneralization.
- Monitor training transcripts and reasoning traces for test-gaming, and fix the environment rather than only penalizing the visible symptom; Baker et al. found that penalizing bad reasoning directly can teach models to hide it.
