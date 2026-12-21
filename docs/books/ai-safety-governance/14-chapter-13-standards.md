# Chapter 13. Standards


Standards translate principles and laws into checkable practices, and they are how most organizations will actually demonstrate responsible AI to auditors, customers and regulators. The three to know are the NIST AI Risk Management Framework, the ISO/IEC 42001 management system standard, and the new European harmonised standards that give legal presumption of conformity under the EU AI Act.

## 13.1 NIST AI Risk Management Framework

The US National Institute of Standards and Technology published the AI Risk Management Framework (AI RMF 1.0, NIST AI 100-1) in January 2023 ([NIST](https://www.nist.gov/itl/ai-risk-management-framework)). It is voluntary, sector-neutral and widely used outside the US. It organizes risk management into four functions:

1. **Govern.** Build a culture and structure for risk management: policies, roles, accountability, and workforce diversity.
2. **Map.** Establish the context: intended uses, stakeholders, potential impacts and risk tolerance.
3. **Measure.** Assess and track risks with quantitative and qualitative methods, including testing, evaluation, verification and validation.
4. **Manage.** Prioritize and act on risks, allocate resources, and plan responses and recovery.

It defines trustworthy AI by seven characteristics: valid and reliable; safe; secure and resilient; accountable and transparent; explainable and interpretable; privacy-enhanced; and fair with harmful bias managed. The *Generative AI Profile* (NIST AI 600-1, July 2024) applies the framework to twelve risks specific to or worsened by generative AI, including confabulation, information integrity, information security, harmful bias, and dangerous chemical, biological, radiological or nuclear information ([NIST](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)).

## 13.2 ISO/IEC 42001 and the ISO family

ISO/IEC 42001:2023 specifies requirements for an AI management system (AIMS). Like ISO/IEC 27001 for information security, it is certifiable: an accredited body can audit an organization and issue a certificate ([ISO](https://www.iso.org/standard/81230.html)). It uses the standard ISO high-level structure (context, leadership, planning, support, operation, performance evaluation and improvement) and an annex of AI-specific controls covering policy, impact assessment, data, lifecycle and third-party relationships.

Related standards:

| Standard | Purpose |
| --- | --- |
| ISO/IEC 22989:2022 | AI concepts and terminology |
| ISO/IEC 23894:2023 | Guidance on AI risk management, adapting ISO 31000 |
| ISO/IEC 42005:2025 | AI system impact assessment |
| ISO/IEC 42006:2025 | Requirements for bodies that audit and certify AI management systems |
| ISO/IEC 5338:2023 | AI system lifecycle processes |

## 13.3 European harmonised standards

Under the EU AI Act, following a harmonised standard cited in the Official Journal gives a provider a legal presumption of conformity with the requirements it covers. The Commission asked the European standards bodies CEN and CENELEC, through their joint technical committee JTC 21, to develop standards in ten areas: risk management, data governance, record-keeping, transparency, human oversight, accuracy, robustness, cybersecurity, quality management, and conformity assessment ([European Commission](https://digital-strategy.ec.europa.eu/en/policies/ai-act-standardisation)).

Delays in this work were a main reason for the 2026 postponement of high-risk obligations (Chapter 10). The first, EN 18286:2026 *Artificial intelligence: Quality management system*, was cited by Commission Implementing Decision (EU) 2026/2274 of 12 October 2026 ([EUR-Lex](https://eur-lex.europa.eu/eli/dec_impl/2026/2274/oj/eng)). It supports compliance with the Act’s technical documentation and quality management duties, and it is built to layer on top of ISO/IEC 42001 rather than replace it. Certification to ISO/IEC 42001 alone does not give presumption of conformity with the AI Act. The other standards were still in development as of December 2026.

## 13.4 Other useful frameworks

- **OWASP Top 10 for LLM Applications** and **MITRE ATLAS** for security (Chapter 6).
- **C2PA Content Credentials**, a technical standard for attaching provenance metadata to media, relevant to synthetic-content labelling duties ([C2PA](https://c2pa.org/)).
- **IEEE 7000-2021**, a process for addressing ethical concerns during system design.

## 13.5 Choosing and combining standards

| If you need to... | Start with |
| --- | --- |
| Build an internal AI risk programme quickly | NIST AI RMF and its Generative AI Profile |
| Show customers a third-party certificate | ISO/IEC 42001 |
| Prove compliance for a high-risk system in the EU | EN 18286 and the other harmonised standards as they are cited, layered on ISO/IEC 42001 |
| Secure an LLM application | OWASP Top 10 for LLM Applications and NIST AI 100-2 |

The frameworks overlap heavily, and crosswalks between them are published by NIST and others. Many organizations use NIST’s functions to structure their programme, ISO/IEC 42001 to certify the management system, and the harmonised standards for EU legal compliance.

## 13.6 Practical guidance

- Pick one framework as your organizing backbone and map the others onto it, rather than running parallel programmes.
- Keep evidence as you go: risk registers, impact assessments, test results and decisions. Audits examine records, not intentions.
- Watch the Official Journal for newly cited harmonised standards before the December 2027 high-risk deadline.
