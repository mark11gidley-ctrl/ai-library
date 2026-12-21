# Part XI: AI safety, alignment and interpretability


As AI systems become more capable and autonomous, making sure they do what we intend, and being able to check that they do, becomes a core engineering and research problem rather than a side concern. Safety now spans everyday reliability, misuse prevention and the longer-term challenge of aligning systems that may exceed human ability in some domains.

## 1. The problem space

Amodei et al., *Concrete Problems in AI Safety* (arXiv:1606.06565), framed the field around practical failure modes that remain relevant:

- **Specification gaming and reward hacking:** the system optimizes the stated objective in an unintended way.
- **Goal misgeneralization:** a system learns a goal that matches training but diverges in new situations, even with a correct reward (Langosco et al., arXiv:2105.14111; Shah et al., arXiv:2210.01790).
- **Sycophancy:** models trained on human approval tell people what they want to hear (Sharma et al., arXiv:2310.13548).
- **Robustness:** adversarial inputs and jailbreaks; automatically discovered attack suffixes can transfer across models (Zou et al., arXiv:2307.15043).
- **Deceptive or hidden behaviour:** research shows backdoored behaviour can survive standard safety training (Hubinger et al., *Sleeper Agents*, arXiv:2401.05566), and models can strategically comply with training they disagree with (Greenblatt et al., *Alignment Faking in Large Language Models*, arXiv:2412.14093). These are controlled experiments, not evidence of what deployed models do by default, but they show what evaluations must be able to detect.
- **Misuse:** help with cyberattacks, biological or chemical weapons, fraud and disinformation.

## 2. Alignment techniques

- **Learning from human feedback** (RLHF, DPO) and **AI feedback** with explicit principles (Constitutional AI). See Part V.
- **Scalable oversight:** methods that help humans supervise systems on tasks they cannot easily judge, such as debate (Irving et al., arXiv:1805.00899), recursive task decomposition and model-assisted critique.
- **Weak-to-strong generalization:** can a weaker supervisor elicit the full capability of a stronger model? (Burns et al., arXiv:2312.09390).
- **AI control:** design deployment protocols that stay safe even if a model is misaligned, for example by monitoring a powerful model with a trusted weaker one (Greenblatt et al., arXiv:2312.06942).
- **Chain-of-thought monitoring:** reading a reasoning model’s intermediate steps can reveal intent to misbehave, but this opportunity is fragile if training pressure teaches models to hide it (Korbak et al., arXiv:2507.11473).

## 3. Interpretability

Interpretability asks how a model computes its outputs.

| Approach | Question it answers | Key work |
| --- | --- | --- |
| Feature attribution | Which inputs mattered for this output? | Integrated Gradients (arXiv:1703.01365), SHAP (arXiv:1705.07874), LIME (arXiv:1602.04938) |
| Probing | Is a concept linearly decodable from activations? | Alain and Bengio (arXiv:1610.01644) |
| Mechanistic circuits | Which components implement an algorithm? | Olah et al., *Zoom In* (Distill, 2020); induction heads (Olsson et al., arXiv:2209.11895) |
| Superposition and dictionary learning | How are many features packed into fewer neurons, and how do we separate them? | Elhage et al., *Toy Models of Superposition* (arXiv:2209.10652); sparse autoencoders (Cunningham et al., arXiv:2309.08600; Anthropic, *Towards Monosemanticity*, 2023, and *Scaling Monosemanticity*, 2024) |
| Circuit tracing | How do features combine across layers for a specific behaviour? | Anthropic attribution-graph work (transformer-circuits.pub, 2025) |
| Model editing and steering | Can we locate and change a fact or behaviour? | ROME (Meng et al., arXiv:2202.05262); representation engineering (Zou et al., arXiv:2310.01405) |

Feature-attribution methods help explain individual decisions to users and regulators; mechanistic methods aim at understanding the model itself. Both have known failure modes, so validate interpretations with interventions, not just visualizations.

## 4. Evaluating safety

- **Red teaming:** humans and models search for harmful behaviour (Ganguli et al., arXiv:2209.07858; Perez et al., arXiv:2202.03286).
- **Dangerous-capability evaluations** test for meaningful uplift in areas such as cyber offence, biology and autonomous replication, often run with government AI safety and security institutes.
- **Frontier safety frameworks:** leading labs publish policies that tie capability thresholds to required safeguards, such as Anthropic’s Responsible Scaling Policy, OpenAI’s Preparedness Framework and Google DeepMind’s Frontier Safety Framework. Read the current versions on each company’s site; they are revised regularly.
- **System cards** published with major models describe evaluations, mitigations and residual risks; reading them is good practice.

## 5. Broader risk landscape

The *International AI Safety Report*, chaired by Yoshua Bengio with contributions from about 100 experts and published in January 2025 (arXiv:2501.17805), was the first comprehensive consensus survey of general-purpose AI risks, and its second edition followed in February 2026 (arXiv:2602.21012). Both cover: malfunctions, misuse and systemic risks such as labour market disruption and concentration of power. Experts disagree substantially about the likelihood and timing of severe risks; a professional should understand the main arguments on each side rather than adopt either complacency or alarm uncritically.

## 6. Safety as everyday engineering practice

- Write down intended behaviour, including what the system must refuse and what it must not over-refuse.
- Evaluate harmful-output rates, jailbreak resistance and over-refusal on every release.
- Restrict tool permissions and require human confirmation for irreversible agent actions.
- Log and monitor deployed behaviour; have an incident process.
- Report vulnerabilities responsibly.

## Summary

- Core failure modes: reward hacking, goal misgeneralization, sycophancy, jailbreaks, hidden behaviour and misuse.
- Alignment methods include human and AI feedback, scalable oversight, control protocols and monitoring of reasoning.
- Interpretability ranges from attributions to mechanistic circuits and sparse autoencoders; validate with interventions.

## Further reading

- Center for AI Safety, *Introduction to AI Safety, Ethics, and Society* by Dan Hendrycks (Taylor & Francis, 2024; free online).
- BlueDot Impact AI safety course materials (free online).
- Anthropic’s transformer-circuits.pub thread and Neel Nanda’s mechanistic interpretability guides.
- Ji et al., *AI Alignment: A Comprehensive Survey* (arXiv:2310.19852).
