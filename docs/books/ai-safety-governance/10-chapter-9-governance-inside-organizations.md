# Chapter 9. Governance inside organizations


Most AI safety decisions are made inside companies, before any regulator sees the model. Internal governance turns technical results into decisions about whether to train, deploy or restrict a system, and the main tools are frontier safety frameworks, documentation such as model and system cards, and incident response.

## 9.1 Frontier safety frameworks

A frontier safety framework (also called a responsible scaling policy or preparedness framework) is a public commitment that links model capabilities to required safeguards: if evaluations show a model has crossed a dangerous-capability threshold, specified protections must be in place before it is deployed or trained further.

The practice spread from voluntary commitments. At the AI Seoul Summit in May 2024, 16 companies signed the Frontier AI Safety Commitments, pledging to publish such frameworks ([UK Government](https://www.gov.uk/government/publications/frontier-ai-safety-commitments-ai-seoul-summit-2024)). By December 2025, METR counted twelve companies with published policies: Anthropic, OpenAI, Google DeepMind, Magic, Naver, Meta, G42, Cohere, Microsoft, Amazon, xAI and Nvidia ([METR](https://metr.org/blog/2025-12-09-common-elements-of-frontier-ai-safety-policies/)). Laws now require such documents in some places: California’s SB 53 and the EU’s general-purpose AI Code of Practice both expect frontier developers to publish or maintain a safety framework (Chapters 10 and 11).

METR’s analysis found these common elements:

1. Capability thresholds, for example meaningful uplift toward biological weapons, advanced cyber offence, or automation of AI research.
2. Evaluations to detect when a model approaches a threshold, run during training, before deployment and after.
3. Weight security that scales with capability.
4. Deployment mitigations against misuse.
5. Conditions under which development or deployment would halt.
6. Full-capability elicitation during testing.
7. Accountability through boards, internal officers or third parties.
8. Commitments to update the policy over time.

## 9.2 How the leading frameworks differ

| Developer | Framework and current version | Notable features |
| --- | --- | --- |
| Anthropic | Responsible Scaling Policy v3.0, 24 February 2026 | Splits commitments into unilateral ones (for example, keeping ASL-3 protections at its chemical and biological weapons threshold) and recommendations for the whole industry; adds a non-binding Frontier Safety Roadmap and Risk Reports every 3 to 6 months ([Anthropic](https://www.anthropic.com/rsp-updates)) |
| OpenAI | Preparedness Framework v2, April 2025, plus a Frontier Governance Framework, 28 May 2026 | Tracks biological and chemical, cybersecurity and AI self-improvement categories at High and Critical levels; the 2026 document maps these practices onto California and EU obligations ([OpenAI](https://openai.com/index/updating-our-preparedness-framework/); [OpenAI](https://openai.com/index/openai-frontier-governance-framework)) |
| Google DeepMind | Frontier Safety Framework v3, 22 September 2025 | Critical Capability Levels for misuse, machine learning research and development, harmful manipulation, and misalignment, including risks of models resisting shutdown or modification ([Google DeepMind](https://deepmind.google/blog/strengthening-our-frontier-safety-framework/)) |

The frameworks have been criticized from two directions. Some analysts argue they are too vague, leave thresholds and halting conditions to the developer’s own judgment, and can be weakened unilaterally. Both OpenAI’s 2025 revision and Anthropic’s 2026 revision added language allowing adjustment in light of competitors’ behaviour, and the Centre for the Governance of AI noted that RSP v3.0 removed the earlier implied commitment to pause ([GovAI](https://www.governance.ai/analysis/anthropics-rsp-v3-0-how-it-works-whats-changed-and-some-reflections)). Others argue that unilateral commitments are unsustainable in a competitive market and that frameworks are most useful as transparency tools that inform regulation. Both views agree that frameworks without external verification depend heavily on trust.

Frameworks also drive real decisions. In August 2026 OpenAI stated that it could not rule out that an upcoming model reached the Critical cybersecurity threshold in its framework, and that it was pausing internal work on that model that did not yet meet stricter security and monitoring controls ([OpenAI](https://www.openai.com/index/responding-next-frontier-critical-cyber-capabilities/)). This is the developer’s own account.

## 9.3 Documentation: model cards, system cards and datasheets

Documentation lets others judge whether a model fits their use.

- **Model cards** report a model’s intended uses, evaluation results disaggregated by group, and limitations ([Mitchell et al., arXiv:1810.03993](https://arxiv.org/abs/1810.03993)).
- **Datasheets for datasets** record how data was collected, labelled and should be used ([Gebru et al., arXiv:1803.09010](https://arxiv.org/abs/1803.09010)).
- **System cards**, now standard at frontier labs, describe the whole deployed system: safety evaluations, red-teaming results, dangerous-capability findings, safeguards and the framework determination.

A good card states what was not tested as clearly as what was. Regulation increasingly requires this content: the EU AI Act requires technical documentation for general-purpose AI models, and for high-risk systems, instructions for use (Chapter 10).

## 9.4 Organizational structure

Schuett adapted the financial sector’s three lines of defence to AI developers ([arXiv:2212.08364](https://arxiv.org/abs/2212.08364)):

1. **First line.** Product and research teams own and manage risk in their work.
2. **Second line.** Risk, safety and compliance functions set policy, challenge the first line and monitor.
3. **Third line.** Internal audit gives the board independent assurance.

Raji et al. proposed an end-to-end internal audit framework (SMACTR: scoping, mapping, artifact collection, testing and reflection) to close the accountability gap between principles and practice ([arXiv:2001.00973](https://arxiv.org/abs/2001.00973)). Other common elements are a named responsible officer, a board committee with real authority, whistleblower channels, and external review of safety claims.

## 9.5 Incident response

Every deployed system will eventually fail in a way nobody predicted. Prepared organizations treat AI incidents like security incidents.

1. **Detect.** Monitor usage, user reports, red-team findings and external disclosures. Run a vulnerability or jailbreak bounty.
2. **Triage.** Classify severity using pre-agreed criteria, and decide who must be told.
3. **Contain.** Use prepared levers: block a pattern, tighten a classifier, restrict a feature, roll back a model version, or suspend access.
4. **Report.** Meet legal duties. The EU AI Act requires serious-incident reporting for high-risk systems and for general-purpose models with systemic risk, and California’s SB 53 requires frontier developers to report critical safety incidents to the state (Chapters 10 and 11).
5. **Learn.** Hold a blameless post-mortem, fix root causes, and update evaluations so the failure is tested for next time.

Shared incident records help the whole field. The AI Incident Database collects public reports of AI harms ([McGregor, arXiv:2011.08512](https://arxiv.org/abs/2011.08512); [incidentdatabase.ai](https://incidentdatabase.ai/)), and the OECD runs the AI Incidents and Hazards Monitor ([oecd.ai](https://oecd.ai/en/incidents)).

## 9.6 Practical guidance

- Write capability thresholds and the safeguards they trigger before you need them, and name who decides when a threshold is crossed.
- Publish model or system cards that include limitations and untested areas.
- Rehearse incident response with tabletop exercises, including the rollback path.
- Give the safety function the authority to delay a launch, and record when it is overruled.
