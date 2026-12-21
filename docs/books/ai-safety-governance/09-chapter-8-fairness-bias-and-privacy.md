# Chapter 8. Fairness, bias and privacy


Fairness and privacy harms are not hypothetical: biased models have already denied people care, jobs and fair treatment, and models have leaked personal data from their training sets. Unlike many frontier risks, these harms are well documented, often legally actionable, and measurable today.

## 8.1 Where bias comes from

Suresh and Guttag trace harm to seven stages of the machine learning lifecycle: historical bias in the world, representation bias in sampling, measurement bias in labels and proxies, aggregation bias, learning bias, evaluation bias and deployment bias ([arXiv:1901.10002](https://arxiv.org/abs/1901.10002)). Landmark cases show several of these at once:

- **Measurement bias.** Obermeyer et al. found that a widely used US health-risk algorithm used past healthcare spending as a proxy for need. Because less had been spent on Black patients with the same illness, the algorithm systematically underestimated their needs ([Science, 2019](https://www.science.org/doi/10.1126/science.aax2342)).
- **Representation bias.** Buolamwini and Gebru’s *Gender Shades* found commercial gender classifiers had error rates up to 34.7 percent for darker-skinned women versus under 1 percent for lighter-skinned men ([PMLR 81, 2018](https://proceedings.mlr.press/v81/buolamwini18a.html)).
- **Learned associations.** Bolukbasi et al. showed word embeddings encoded gender stereotypes such as “man is to computer programmer as woman is to homemaker” ([arXiv:1607.06520](https://arxiv.org/abs/1607.06520)).

For large language models, Gallegos et al. survey how bias shows up in generated text and how it is measured and mitigated ([arXiv:2309.00770](https://arxiv.org/abs/2309.00770)).

## 8.2 Defining fairness

Group fairness criteria compare outcomes across groups defined by a protected attribute A, given a prediction Ŷ and a true outcome Y. Three are most common:

| Criterion | Requirement | Intuition |
| --- | --- | --- |
| Demographic parity | P(Ŷ = 1 \| A = a) is equal for all groups | Equal selection rates |
| Equalized odds | P(Ŷ = 1 \| Y = y, A = a) is equal for all groups, for each y | Equal true and false positive rates ([Hardt, Price and Srebro, arXiv:1610.02413](https://arxiv.org/abs/1610.02413)) |
| Calibration within groups | P(Y = 1 \| score = s, A = a) = s for all groups | A score means the same thing for everyone |

Individual fairness instead requires that similar individuals be treated similarly ([Dwork et al., arXiv:1104.3913](https://arxiv.org/abs/1104.3913)).

These criteria conflict. Kleinberg, Mullainathan and Raghavan ([arXiv:1609.05807](https://arxiv.org/abs/1609.05807)) and Chouldechova ([arXiv:1610.07524](https://arxiv.org/abs/1610.07524)) proved that when base rates differ between groups, a non-perfect classifier cannot be both calibrated and have equal false positive and false negative rates. The debate over ProPublica’s 2016 analysis of the COMPAS recidivism tool was a real-world instance: ProPublica found unequal error rates, while the vendor showed the scores were calibrated. Choosing a fairness criterion is therefore a value judgment about which errors matter most in context, not a purely technical step. Barocas, Hardt and Narayanan’s *Fairness and Machine Learning* is the standard textbook ([fairmlbook.org](https://fairmlbook.org/)).

## 8.3 Mitigation

Interventions fit three points in the pipeline:

1. **Pre-processing.** Rebalance, reweight or relabel data; collect better data for under-represented groups.
2. **In-processing.** Add fairness constraints or adversarial penalties to training.
3. **Post-processing.** Adjust decision thresholds per group to meet a chosen criterion, where law permits.

Often the most effective fix is upstream: questioning whether a proxy label measures what you think, as in the Obermeyer case. Note that some jurisdictions restrict using protected attributes in decisions, which can limit post-processing, so involve legal counsel.

## 8.4 Privacy risks

Models can reveal information about their training data and about the people who use them.

- **Membership inference.** Determining whether a specific record was in the training set ([Shokri et al., arXiv:1610.05820](https://arxiv.org/abs/1610.05820)).
- **Training-data extraction.** Carlini et al. extracted verbatim personal information from GPT-2 ([arXiv:2012.07805](https://arxiv.org/abs/2012.07805)), found memorization grows with model size and data duplication ([arXiv:2202.07646](https://arxiv.org/abs/2202.07646)), and Nasr et al. extracted training data from a production chat model with a simple repeated-word prompt ([arXiv:2311.17035](https://arxiv.org/abs/2311.17035)).
- **Inference of personal attributes.** Staab et al. showed language models can infer location, income and other attributes from seemingly innocuous text a person writes ([arXiv:2310.07298](https://arxiv.org/abs/2310.07298)).
- **Context leakage.** In applications, data from one user’s session, retrieved documents or connected tools can leak through prompt injection (Chapter 6).

## 8.5 Privacy-enhancing techniques

- **Differential privacy (DP).** A mathematical guarantee that any one person’s data has a bounded effect on the output ([Dwork and Roth, 2014](https://www.cis.upenn.edu/~aaroth/privacybook.html)). DP-SGD applies it to deep learning by clipping and noising per-example gradients ([Abadi et al., arXiv:1607.00133](https://arxiv.org/abs/1607.00133)), at some cost in accuracy.
- **Federated learning.** Training across devices without centralizing raw data ([McMahan et al., arXiv:1602.05629](https://arxiv.org/abs/1602.05629)). It reduces but does not eliminate leakage unless combined with DP or secure aggregation.
- **Data minimization and deduplication.** Removing unneeded personal data and duplicates reduces memorization.
- **Machine unlearning.** Removing a person’s data from a trained model. Exact unlearning by sharded retraining is possible for some setups ([Bourtoule et al., arXiv:1912.03817](https://arxiv.org/abs/1912.03817)); approximate unlearning for large models remains unreliable.

Legally, the EU’s General Data Protection Regulation (GDPR) applies to personal data in training and inference, including rights around solely automated decisions under Article 22. The European Data Protection Board’s Opinion 28/2024 addresses when AI models can be considered anonymous and how legitimate interest may justify training ([EDPB](https://www.edpb.europa.eu/our-work-tools/our-documents/opinion-board-art-64/opinion-282024-certain-data-protection-aspects_en)).

## 8.6 Practical guidance

- Disaggregate every evaluation by relevant groups; an average hides the harm.
- Write down which fairness criterion you chose and why, with input from affected stakeholders.
- Deduplicate training data, scrub obvious personal data, and test for memorization before release.
- Run a data protection impact assessment for systems that process personal data at scale.
