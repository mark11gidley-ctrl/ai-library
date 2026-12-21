# Chapter 12. Licensing, Copyright and Consent (as of December 2026)


By late 2026 the law on training data had become clearer in some places and was still open in others: courts have treated *how* data was acquired, and whether the use competes with the original, as decisive, and the EU now requires training-data transparency from model providers. This chapter is an orientation for engineers, not legal advice; confirm specifics with counsel, because rulings in this area arrive monthly.

## 12.1 Four separate questions

Every dataset decision raises four distinct legal questions. Keep them apart.

1. **Copyright:** does copying the works to train, or does the trained model or its output, infringe? Is an exception such as fair use or a text-and-data-mining (TDM) exception available?
2. **Contract and license:** do the website terms, API terms or dataset license allow the use? Contract can forbid what copyright would permit.
3. **Personal data:** is there a lawful basis for processing personal data (Chapter 11)?
4. **Access and acquisition:** was the data obtained lawfully, without circumventing technical measures or using pirated copies?

## 12.2 United States

The US has no statute on AI training; courts apply the four-factor fair use test case by case.

| Case | Court and date | Holding relevant to data teams | Status, December 2026 |
| --- | --- | --- | --- |
| *Thomson Reuters v. ROSS Intelligence* | D. Del., Feb 2025; [3rd Cir., Sept 30, 2026](http://ca3.uscourts.gov/opinarch/252153p.pdf) | Copying 2,243 Westlaw headnotes to train a competing, non-generative legal-research tool was not fair use. The appeals court stressed the decision did not decide generative AI training. | Affirmed; rehearing denied **\[news report\]** |
| *Bartz v. Anthropic* | N.D. Cal., June 2025 ruling; [final approval July 20, 2026](https://law.justia.com/cases/federal/district-courts/california/candce/4:2024cv05417/434709/680/) | Training on lawfully purchased and scanned books was fair use; building a library from pirated copies was not. The case then settled for $1.5 billion. | Settlement approved; appeals concern attorney fees only **\[news report\]** |
| *Kadrey v. Meta* | N.D. Cal., June 2025 | Meta won summary judgment against the named authors because they did not show market harm, but the judge wrote that “market dilution” from AI outputs could defeat fair use in a better-argued case. | Limited to its record |
| *The New York Times v. Microsoft and OpenAI* | S.D.N.Y. | Claims about training and about outputs reproducing articles survived dismissal. | Fair-use summary judgment briefed and awaiting decision **\[news report\]** |

The US Copyright Office’s May 2025 pre-publication report on generative AI training concluded that some training uses will be fair and others will not, with market effects and the source of the data central.

The practical reading for data teams:

- **Acquisition matters.** Pirated or unlawfully accessed sources are the clearest liability. Do not use shadow libraries or circumvent paywalls.
- **Competition matters.** Training a system that substitutes for the source in its own market (ROSS) is the weakest fair use position.
- **Outputs matter.** Memorization and regurgitation create separate exposure; deduplicate (Chapter 3) and test for verbatim reproduction.

## 12.3 European Union

**Copyright.** The 2019 Digital Single Market Directive provides two TDM exceptions: Article 3 for research organizations, and Article 4 for anyone, unless the rightsholder has reserved rights “in an appropriate manner, such as machine-readable means” for online content. Respect robots.txt and other machine-readable opt-outs, and log what you observed at crawl time (Chapter 2). German courts have tested both sides: a Hamburg court applied the research exception to the LAION image-text dataset in 2024, while a Munich court ruled in November 2025 in *GEMA v. OpenAI* that a model which memorized song lyrics reproduced them unlawfully (first-instance decisions).

**AI Act.** [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) obliges providers of general-purpose AI models, since 2 August 2025, to keep a copyright-compliance policy, honor Article 4 opt-outs, and publish a “sufficiently detailed summary” of training content using the Commission’s template. The [AI Omnibus](https://digital-strategy.ec.europa.eu/en/news/ai-omnibus-enters-force), in force since 27 July 2026, moved the high-risk rules to 2 December 2027 (Annex III systems) and 2 August 2028 (AI in regulated products, Annex I). Those high-risk rules include data-governance duties (Article 10): relevant, representative and as far as possible error-free training data, with documented bias examination.

## 12.4 United Kingdom and other jurisdictions

| Jurisdiction | Position, December 2026 |
| --- | --- |
| United Kingdom | TDM exception only for non-commercial research. The government’s [March 18, 2026 report](https://www.gov.uk/government/publications/report-and-impact-assessment-on-copyright-and-artificial-intelligence/report-on-copyright-and-artificial-intelligence) under the Data (Use and Access) Act 2025 dropped its earlier preferred option of a commercial TDM exception with opt-out, in favor of further work. In *Getty Images v. Stability AI*, the High Court (Nov 2025) and the Court of Appeal (Dec 10, 2026) rejected the claim that model weights trained abroad were an infringing copy, on facts where no memorization was alleged **\[secondary source\]**. |
| Japan | Article 30-4 of the Copyright Act permits use of works for analysis, including AI training, unless the use is for enjoying the work’s expression or unreasonably harms the rightsholder. |
| Singapore | Section 244 of the Copyright Act 2021 permits computational data analysis of lawfully accessed works. |
| India | The Delhi High Court case *ANI v. OpenAI* is pending, with music labels seeking to intervene in December 2026 **\[news report\]**. |

## 12.5 Licenses on datasets and models

- **Open content licenses.** CC0 and CC BY allow training with attribution obligations for CC BY. CC BY-NC forbids commercial use, CC BY-ND forbids adaptations, and CC BY-SA requires share-alike for adaptations; whether a model is an “adaptation” is unsettled, so treat these as restrictive.
- **Code licenses.** Permissive licenses (MIT, Apache 2.0, BSD) are low risk; copyleft licenses (GPL family) raise questions when models reproduce code. Many code corpora filter to permissive licenses and honor opt-outs, as The Stack did ([Kocetkov et al., 2022](https://arxiv.org/abs/2211.15533)).
- **Dataset licenses are often wrong.** The Data Provenance Initiative found licenses omitted for over 70% of datasets on popular hosting sites (Chapter 10). Trace each dataset to its original sources.
- **Model output terms.** Many AI providers’ terms restrict using outputs to train competing models. Synthetic data inherits these contractual limits (Chapter 6).
- **Licensed data deals.** Publishers, stock-media libraries and platforms now license content for AI training; record the contract ID per record so you can honor scope and termination.

## 12.6 Consent

Consent here means more than legal permission:

- **Machine-readable opt-outs:** robots.txt, AI-specific user agents, TDM reservation protocols and site terms. Honor them even where the law may not require it, and record them.
- **People in the data:** contributors to forums, photographs of people, voice recordings. Biometric data (faces, voices) carries extra legal rules in many places, such as Illinois’s BIPA in the US.
- **Creators:** opt-in licensing programs and revenue sharing are increasingly common for high-value sources.

## 12.7 A provenance checklist per source

| Field | Example |
| --- | --- |
| Source and URL pattern | news-site.example/articles/\* |
| Acquisition method | Crawl on 2026-10-04; robots.txt and terms archived |
| Legal basis | Fair use assessment ref FU-112; EU Article 4 with no opt-out found |
| License or contract | CC BY 4.0, attribution file attached / Contract C-2291, expires 2028-06-30 |
| Personal data | Names of public figures; emails masked |
| Restrictions | No use in products sold in jurisdiction X; delete on termination |
| Opt-out handling | Re-check robots.txt monthly; remove newly opted-out domains from next version |

## Summary

- Separate copyright, contract, personal data and acquisition questions.
- US courts have focused on lawful acquisition and market substitution; generative-AI fair use remains undecided at appellate level.
- The EU requires honoring TDM opt-outs and publishing training-content summaries for general-purpose models; high-risk data-governance rules apply from December 2027.
- Record provenance, license and opt-out status per source, and expect the law to keep moving.

## Exercises

1. For a dataset you use, fill in the provenance checklist in 12.7. Which fields could you not complete?
2. Explain why the *ROSS* holding may not settle whether training a general-purpose generative model is fair use.

## Reading list

- U.S. Copyright Office (2025), *Copyright and Artificial Intelligence, Part 3: Generative AI Training* (pre-publication version).
- Directive (EU) 2019/790 on copyright in the Digital Single Market, Articles 3 and 4.
- Regulation (EU) 2024/1689 (AI Act), Articles 10 and 53, as amended by Regulation (EU) 2026/1744.
- UK Government (2026), *Report on Copyright and Artificial Intelligence*.
- Longpre et al. (2024), *Consent in Crisis: The Rapid Decline of the AI Data Commons*.
