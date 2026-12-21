# Part XII: Ethics, law and policy


AI systems make or shape decisions about people, so an AI specialist must understand fairness, privacy, accountability and the fast-changing legal rules that govern them. This part is a practitioner’s orientation, not legal advice; laws differ by jurisdiction and change often, so confirm current requirements with counsel and the primary text.

## 1. Fairness and bias

- **Sources of bias:** unrepresentative data, historical discrimination encoded in labels, measurement differences across groups, and deployment in contexts the model was not built for. Buolamwini and Gebru’s *Gender Shades* (FAT\* 2018) showed commercial face analysis performed far worse on darker-skinned women.
- **Formal definitions:** demographic parity (equal positive rates), equalized odds (equal true- and false-positive rates; Hardt et al., arXiv:1610.02413) and calibration within groups. Except in special cases these cannot all hold at once (Kleinberg et al., arXiv:1609.05807; Chouldechova, arXiv:1703.00056), so choosing a criterion is a value judgment that should be made explicitly with stakeholders.
- **Mitigation:** better data collection, reweighting, constrained training, threshold adjustment per group where lawful, and ongoing slice monitoring. Tools include Fairlearn and AIF360.
- **Language models** can reproduce stereotypes and uneven quality across languages and dialects; evaluate on representative inputs (Bender et al., *On the Dangers of Stochastic Parrots*, FAccT 2021).

## 2. Privacy, transparency and accountability

- **Privacy:** training data may contain personal information that models can memorize and reveal (Carlini et al., *Extracting Training Data from Large Language Models*, arXiv:2012.07805). Apply data minimization, consent, retention limits and privacy-preserving techniques.
- **Transparency:** tell people when they are interacting with AI or seeing AI-generated content, and explain significant automated decisions in terms they can act on.
- **Accountability:** keep documentation, human oversight for high-stakes decisions, audit trails and clear ownership of each system.
- **Environmental cost:** training and serving large models consume significant energy and water (Strubell et al., arXiv:1906.02243; Patterson et al., arXiv:2104.10350). Measure and report it, and prefer efficient models where they suffice.
- **Labour and social effects:** consider effects on workers whose jobs change, on data annotators, and on the creators whose work trains models.

## 3. The legal landscape (as of December 2026)

| Jurisdiction | Instrument | What a practitioner needs to know |
| --- | --- | --- |
| European Union | AI Act, Regulation (EU) 2024/1689 | Risk-based rules. Prohibited practices apply from 2 February 2025; general-purpose AI model obligations from 2 August 2025; transparency duties and enforcement from 2 August 2026. The 2026 Digital Omnibus amendment, agreed in May and passed by Parliament on 16 June 2026, moved high-risk (Annex III) obligations to 2 December 2027 and AI in regulated products to 2 August 2028, and bans AI tools that generate non-consensual intimate imagery from 2 December 2026 ([National Law Review](https://natlawreview.com/article/eu-ai-act-amended-parliament-votes-delay-key-deadlines)). |
| European Union | GDPR | Lawful basis for processing personal data, data subject rights, and Article 22 limits on solely automated decisions with significant effects. |
| United States (federal) | Executive orders and agency guidance | No comprehensive federal AI statute. Executive Order 14365 of 11 December 2025, *Ensuring a National Policy Framework for Artificial Intelligence*, directs a Justice Department task force to challenge state AI laws that conflict with federal policy and asks for preemptive federal legislation ([White House](https://www.whitehouse.gov/presidential-actions/2025/12/eliminating-state-law-obstruction-of-national-artificial-intelligence-policy/)). Existing laws on consumer protection, civil rights, credit and employment still apply to AI. |
| United States (states) | California SB 53 (frontier model transparency, 2025), Colorado AI Act (SB 24-205), others | A growing patchwork on frontier model safety disclosures, algorithmic discrimination, deepfakes and chatbots. Effective dates and enforceability are in flux given federal preemption efforts and litigation; check current status. |
| China | Generative AI Interim Measures (2023), deep synthesis rules, AI content labelling measures (effective 1 September 2025) | Registration and security assessments for public-facing generative AI, plus mandatory labelling of synthetic content. |
| United Kingdom | Sector-regulator approach; AI Security Institute | No AI-specific statute; existing regulators apply principles. The AI Security Institute evaluates frontier models. |
| International | OECD AI Principles (2019, updated 2024); Council of Europe Framework Convention on AI (opened for signature September 2024) | Shared principles and the first binding international AI treaty. |

## 4. Intellectual property

Whether training on copyrighted material is lawful is being decided in courts around the world. In the United States, 2025 rulings in *Bartz v. Anthropic* and *Kadrey v. Meta* held that the model training at issue was fair use on the records before those courts, but the Anthropic court ruled that keeping a library of pirated books was not; that case later settled. Other suits, including *The New York Times v. Microsoft and OpenAI*, continue. Outputs raise separate questions: purely AI-generated works generally cannot be copyrighted in the United States without human authorship (U.S. Copyright Office, *Copyright and Artificial Intelligence, Part 2*, January 2025). Practically: record data provenance and licences, respect opt-outs, filter memorized outputs and follow your organization’s policy.

## 5. Standards and governance frameworks

- **NIST AI Risk Management Framework 1.0** (January 2023) with its *Generative AI Profile*, NIST AI 600-1 (July 2024): Govern, Map, Measure, Manage.
- **ISO/IEC 42001:2023**, a certifiable AI management system standard, and ISO/IEC 23894 on AI risk management.
- **Internal governance:** an AI inventory, risk tiers, review boards for high-risk uses, model documentation and incident reporting.

## 6. A practical ethics checklist for any project

1. Who is affected, and could they be harmed by errors, bias or misuse?
2. Is the data lawfully and ethically sourced, with consent where needed?
3. Have you measured performance across relevant groups and contexts?
4. Is there meaningful human oversight and a way for people to contest decisions?
5. Are users told they are dealing with AI?
6. What is the plan if the system fails or is misused?

## Summary

- Fairness criteria conflict; choose one deliberately and monitor it.
- The EU AI Act is the most comprehensive law, with staged deadlines through 2028; the US relies on existing law, executive action and a contested state patchwork.
- Copyright for training data and outputs is unsettled; document provenance.

## Further reading

- Barocas, Hardt and Narayanan, *Fairness and Machine Learning* (MIT Press, 2023; free online at fairmlbook.org).
- The EU AI Act text on EUR-Lex and the European Commission’s AI Act guidance pages.
- NIST AI RMF and AI 600-1 (free at nist.gov).
- Crawford, *Atlas of AI* (Yale University Press, 2021).
