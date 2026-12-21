# Chapter 10. Law and policy: the EU AI Act


The EU AI Act (Regulation (EU) 2024/1689) is the world’s first comprehensive AI law, and it reaches any provider whose AI system or model is placed on the EU market, wherever the provider is based. As of December 2026, its bans, AI literacy rules, general-purpose AI obligations and transparency duties apply, while most high-risk obligations were postponed in July 2026 to December 2027 and August 2028.

## 10.1 Structure: a risk-based law

The Act sorts AI by the risk of its use, not the technology ([EUR-Lex, Regulation 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)).

| Tier | What it covers | Main obligations |
| --- | --- | --- |
| Prohibited practices (Article 5) | Manipulative or exploitative AI causing significant harm, social scoring, untargeted scraping of facial images, emotion recognition at work and school, certain biometric categorization and predictive policing, real-time remote biometric identification in public for law enforcement with narrow exceptions; from 2026, systems generating non-consensual intimate content or child sexual abuse material | Banned |
| High-risk (Article 6, Annexes I and III) | AI as a safety component of regulated products such as medical devices and machinery (Annex I); stand-alone uses in biometrics, critical infrastructure, education, employment, essential services and credit, law enforcement, migration, justice and democratic processes (Annex III) | Risk management, data governance, technical documentation, logging, transparency to deployers, human oversight, accuracy and robustness, conformity assessment, registration, post-market monitoring |
| Transparency risk (Article 50) | Chatbots, emotion recognition, deepfakes, AI-generated content | Tell people they are interacting with AI; mark synthetic content in machine-readable form; label deepfakes and AI-generated public-interest text |
| Minimal risk | Everything else, such as spam filters | No new obligations; voluntary codes |

## 10.2 General-purpose AI models

Chapter V regulates general-purpose AI (GPAI) models separately from the systems built on them.

- **All GPAI providers (Article 53)** must keep technical documentation, give downstream providers information to meet their own duties, have a policy to comply with EU copyright law, and publish a sufficiently detailed summary of training content using the Commission’s template.
- **GPAI models with systemic risk (Article 55)** carry extra duties: state-of-the-art evaluation including adversarial testing, assessment and mitigation of systemic risks, serious-incident reporting to the AI Office, and adequate cybersecurity. A model is presumed to have systemic risk if its training used more than 10^25 floating-point operations, and the Commission can also designate models.

The General-Purpose AI Code of Practice, published on 10 July 2025, is a voluntary way to demonstrate compliance. It has three chapters: transparency, copyright, and safety and security, the last applying only to systemic-risk models. The Commission’s list shows 22 signatories, including Amazon, Anthropic, Google, IBM, Microsoft, Mistral and OpenAI; xAI signed only the safety and security chapter, and Meta does not appear on the list ([European Commission](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai)).

GPAI obligations have applied since 2 August 2025. Models placed on the market before that date have until 2 August 2027 to comply. The Commission’s power to fine GPAI providers began on 2 August 2026.

## 10.3 The Digital Omnibus on AI

In November 2025 the Commission proposed simplifying the Act, citing delays in harmonised standards needed for high-risk compliance. After a political agreement in May 2026 and a European Parliament vote in June, the Council gave final approval on 29 June 2026 ([Council of the EU, via EEAS](https://eeas.europa.eu/delegations/chile/artificial-intelligence-council-gives-final-green-light-simplify-and-streamline-rules_en)). It became Regulation (EU) 2026/1744 of 8 July 2026, published in the Official Journal on 24 July 2026 ([EUR-Lex](https://eur-lex.europa.eu/eli/reg/2026/1744/oj)). Its main changes:

- **High-risk delay.** Annex III stand-alone high-risk obligations now apply from 2 December 2027, and Annex I product-embedded obligations from 2 August 2028. The Commission’s original proposal to tie the dates to standards availability was dropped in favour of fixed dates.
- **New prohibition.** AI practices that generate non-consensual sexual or intimate content, including child sexual abuse material, are banned from December 2026.
- **Transparency transition.** Systems already on the market before 2 August 2026 have until 2 December 2026 to meet the Article 50(2) marking duty.
- **AI literacy softened.** Article 4 now requires providers and deployers to take measures to support AI literacy among staff, rather than to ensure a sufficient level of it.
- **Other changes.** Sandboxes postponed to 2 August 2027, AI-enabled machinery moved under the Machinery Regulation, a clearer legal basis for processing special-category data to correct bias, relief extended to small mid-cap companies, and clarified AI Office competence over GPAI-based systems built by the same provider as the model.

The European consumer organisation BEUC called the deal a significant setback, warning that people may use high-risk systems in hiring, credit and insurance for years without the protections originally expected from August 2026, while welcoming the new ban ([BEUC](https://www.beuc.eu/news/eu-adopts-ai-omnibus-what-it-means-consumers)). Readers should check EUR-Lex for the consolidated text.

## 10.4 Timeline

| Date | What applies |
| --- | --- |
| 1 August 2024 | Act enters into force |
| 2 February 2025 | Prohibitions and AI literacy |
| 2 August 2025 | GPAI obligations, governance bodies, penalties regime |
| 10 June 2026 | Commission publishes the final Code of Practice on marking and labelling AI-generated content ([European Commission](https://digital-strategy.ec.europa.eu/en/news/commission-publishes-code-practice-marking-and-labelling-ai-generated-content)) |
| 2 August 2026 | Article 50 transparency for new systems; Commission enforcement of GPAI rules; most remaining provisions |
| 2 December 2026 | Article 50(2) marking for systems already on the market; new ban on non-consensual intimate content and child sexual abuse material |
| 2 August 2027 | Deadline for national regulatory sandboxes; legacy GPAI models must comply |
| 2 December 2027 | Annex III stand-alone high-risk obligations |
| 2 August 2028 | Annex I product-embedded high-risk obligations |

## 10.5 Penalties and enforcement

Fines reach up to 35 million euros or 7 percent of worldwide annual turnover for prohibited practices, up to 15 million euros or 3 percent for most other violations, and up to 7.5 million euros or 1 percent for supplying incorrect information (Article 99). GPAI providers face fines of up to 15 million euros or 3 percent (Article 101). National market surveillance authorities enforce most rules; the European AI Office in the Commission enforces GPAI obligations.

## 10.6 Practical guidance

- Inventory every AI system you build or use in the EU and classify it by tier. Many products include more than one.
- Check whether you are a provider, deployer, importer or distributor; obligations differ.
- Use the extra time before December 2027 to build risk management, documentation and human oversight into high-risk systems now; retrofitting is harder.
- If you place GPAI models on the market, map your documentation to the Code of Practice even if you do not sign it.
