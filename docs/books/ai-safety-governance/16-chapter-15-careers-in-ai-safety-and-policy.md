# Chapter 15. Careers in AI safety and policy


AI safety and governance is a small, fast-growing field that needs engineers, researchers, lawyers, policy analysts and operators, and people can enter it from many backgrounds. The most valued trait across all roles is the ability to produce concrete, checkable work on a real problem.

## 15.1 The main career tracks

| Track | What the work looks like | Typical employers | Core skills |
| --- | --- | --- | --- |
| Alignment and interpretability research | Run experiments on training methods, oversight and model internals; write papers | Frontier labs, academic groups, non-profit research organizations | Strong ML engineering, PyTorch, experimental design, linear algebra |
| Evaluations and red-teaming | Design and run capability and safety tests; build evaluation infrastructure | Labs, government AI institutes, independent evaluators such as METR and Apollo Research | Software engineering, domain expertise (bio, cyber), statistics, adversarial thinking |
| AI security | Protect weights and infrastructure; defend against prompt injection and abuse | Labs, cloud providers, security firms | Security engineering, threat modelling, systems |
| Safety engineering and trust and safety | Build classifiers, monitoring, abuse detection and incident response in production | Labs and any company deploying AI | Production ML, data analysis, operations |
| Governance and policy research | Analyse policy options, write reports, advise governments | Think tanks, university centres, government | Policy analysis, writing, technical literacy, institutional knowledge |
| Government and regulation | Draft or enforce rules; run evaluations for the state | AI Security Institute (UK), CAISI (US), EU AI Office, national regulators, legislative staff | Law or policy plus enough technical depth to question developers |
| Compliance and responsible AI | Run AI governance programmes, impact assessments and audits inside companies | Enterprises, consultancies, audit firms | Standards (NIST AI RMF, ISO/IEC 42001), law, risk management, project management |

## 15.2 Building the skills

For technical roles:

1. Get fluent in deep learning engineering: train and fine-tune transformers, and read and reproduce papers. *The AI Specialist’s Handbook* and its companion volumes cover the foundations.
2. Reproduce a published safety result end to end, such as a sparse autoencoder on a small model, a jailbreak benchmark run, or a reward-hacking demonstration.
3. Extend it with a small original contribution and write it up publicly.
4. Use open tools that the field uses: TransformerLens and SAE libraries for interpretability, the UK AI Security Institute’s Inspect framework for evaluations, and standard benchmarks such as HarmBench.

For policy roles:

1. Learn how the technology works well enough to read a system card critically.
2. Read the primary texts: the EU AI Act, California’s SB 53, NIST AI RMF, and leading frontier safety frameworks (Chapters 9 to 13).
3. Write short, specific policy analyses on a live question and publish them.
4. Learn how your target institution actually makes decisions; for government roles, that often matters more than subject knowledge.

## 15.3 Entry routes

- **Structured programmes.** Research mentorship programmes such as MATS, technical bootcamps such as ARENA, and introductory courses such as those run by BlueDot Impact are common entry points. Policy fellowships, including those run by the Centre for the Governance of AI and placement programmes for technologists in legislatures, help people move into government.
- **Lab fellowships and residencies.** Several frontier labs run fellowships that fund external researchers to work on safety projects with mentorship.
- **Lateral moves.** Experienced software engineers, security professionals, lawyers, scientists in biology or chemistry, and auditors are in demand; domain expertise is often the bottleneck for evaluations.
- **Academia.** PhDs remain valuable for research leadership roles, though many research engineers enter without one.

Check each programme’s current status and application dates, since programmes in this field change often.

## 15.4 Professional standards

Work in this field carries particular responsibilities:

- **Information hazards.** Do not publish detailed methods that would meaningfully help someone cause mass harm, such as specific weapons uplift or novel attack chains. Follow responsible disclosure for vulnerabilities in models and products.
- **Conflicts of interest.** Funding, equity and employment shape views. Disclose them, especially in policy work.
- **Intellectual honesty.** Report negative results and limitations. Overstating either risks or safety damages the field’s credibility.
- **Whistleblowing.** Know your legal protections. California’s SB 53 and New York’s RAISE Act protect employees of frontier developers who report catastrophic-risk concerns (Chapter 11).

## 15.5 Practical guidance

- Pick one track and produce one public piece of work in it within three months; it will teach you more than reading.
- Build relationships through research collaborations, reading groups and conferences such as NeurIPS, ICML, ICLR and FAccT workshops on safety and governance.
- Keep breadth: technical people who understand policy, and policy people who understand the technology, are the scarcest profiles in the field.
