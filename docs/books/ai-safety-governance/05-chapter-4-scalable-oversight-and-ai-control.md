# Chapter 4. Scalable oversight and AI control


Scalable oversight asks how humans can reliably supervise AI systems that are better than them at the task being supervised. AI control asks a complementary question: how to deploy a system safely even if its alignment cannot be fully trusted.

## 4.1 The core problem

Preference learning assumes the rater can tell a good answer from a bad one. That assumption breaks when the model writes a 5,000-line pull request, proposes a novel proof or summarizes evidence the rater has not read. Bowman et al. framed a way to study this today, called sandwiching: pair non-expert humans with a model that is more capable than them but less capable than experts, and measure whether the non-experts, with the right oversight method, reach expert-level judgments ([arXiv:2211.03540](https://arxiv.org/abs/2211.03540)).

## 4.2 Main approaches

| Approach | Core idea | Key reference |
| --- | --- | --- |
| Debate | Two AI systems argue opposite sides; a human judges which argument holds up. Lying should be harder than refuting a lie. | Irving, Christiano and Amodei, [arXiv:1805.00899](https://arxiv.org/abs/1805.00899) |
| Iterated amplification | A human plus copies of the model decompose a hard task into easier subtasks, and the model is trained to imitate the amplified team. | Christiano, Shlegeris and Amodei, [arXiv:1810.08575](https://arxiv.org/abs/1810.08575) |
| Recursive reward modelling | Models trained with human feedback help humans evaluate the next, more capable model. | Leike et al., [arXiv:1811.07871](https://arxiv.org/abs/1811.07871) |
| AI-assisted critique | A model writes critiques that point human raters to flaws they would miss. | Saunders et al., [arXiv:2206.05802](https://arxiv.org/abs/2206.05802); McAleese et al., [arXiv:2407.00215](https://arxiv.org/abs/2407.00215) |
| Process supervision | Reward each reasoning step, not only the final answer. | Lightman et al., [arXiv:2305.20050](https://arxiv.org/abs/2305.20050) |
| Weak-to-strong generalization | Fine-tune a strong model on labels from a weaker supervisor and measure how much of the strong model’s capability is recovered. | Burns et al., [arXiv:2312.09390](https://arxiv.org/abs/2312.09390) |

## 4.3 What the evidence shows so far

Results are encouraging but early.

- **Debate.** Khan et al. found that when two models debated reading-comprehension questions, non-expert judges were more accurate than with a single model’s answer, and that accuracy rose as debaters became more persuasive ([arXiv:2402.06782](https://arxiv.org/abs/2402.06782)). Michael et al. reported similar gains with human debaters ([arXiv:2311.08702](https://arxiv.org/abs/2311.08702)).
- **Critique.** McAleese et al. found that model-written critiques helped human reviewers catch more bugs in code than reviewers working alone.
- **Weak-to-strong.** Burns et al. found that strong models trained on weak labels outperformed their supervisors but recovered only part of the gap to training on ground truth.

None of these methods has yet been shown to work when the model is substantially more capable than the overseer and possibly adversarial. That is the regime the field cares most about.

## 4.4 AI control

Greenblatt et al. proposed treating safety as a security problem in *AI Control: Improving Safety Despite Intentional Subversion* ([arXiv:2312.06942](https://arxiv.org/abs/2312.06942)). The approach assumes the most capable model might be trying to cause harm and designs protocols that stay safe anyway. Typical techniques include:

- **Trusted monitoring.** A weaker but trusted model reviews the strong model’s outputs and flags suspicious ones for humans.
- **Untrusted monitoring.** A copy of the strong model monitors itself, with safeguards against collusion.
- **Resampling and editing.** Suspicious actions are replaced with outputs from the trusted model.
- **Red-team evaluation.** A red team plays the misaligned model and tries to beat the protocol; the protocol’s safety is measured by how often it wins.

Control does not require solving alignment, which makes it attractive as a near-term safeguard for agentic deployments. Its limit is that it relies on the trusted model and human auditors being able to recognize harmful actions in time.

## 4.5 Chain-of-thought monitoring

Reasoning models produce long natural-language traces before answering. Reading those traces is a cheap form of oversight. Korbak et al., a cross-lab group of researchers, argued that this monitorability is a valuable but fragile opportunity: it could be lost if training pressure teaches models to hide their reasoning or if future architectures reason in ways humans cannot read ([arXiv:2507.11473](https://arxiv.org/abs/2507.11473)). Baker et al.’s finding that penalizing visible misbehaviour in reasoning leads to obfuscation (Chapter 2) is the concrete evidence for that fragility.

## 4.6 Practical guidance

- For agentic systems with real permissions, design a control protocol: a monitor, an escalation path, and an audit budget for human review.
- Use critique models to help reviewers, but measure whether they actually improve catch rates.
- Avoid training directly against monitor signals, which can teach evasion rather than good behaviour.
