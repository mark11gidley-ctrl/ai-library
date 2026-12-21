# Appendix B. Glossary


| Term | Meaning |
| --- | --- |
| Active learning | Choosing which unlabeled examples to label next, usually by model uncertainty |
| Annealing | A final training phase that up-weights high-quality data while the learning rate decays |
| Canary string | A unique marker placed in a dataset so its presence in training can be filtered or detected |
| Confident learning | Finding likely label errors from out-of-fold predicted probabilities and per-class thresholds |
| Contamination | Evaluation data present in training data |
| Data card / datasheet | Structured documentation of a dataset’s purpose, sources, processing and limits |
| Differential privacy | A guarantee that outputs change little when any one person’s data is added or removed |
| Jaccard similarity | Size of the intersection of two sets divided by the size of their union |
| k-anonymity | Every record shares its quasi-identifiers with at least k−1 others |
| Leakage | Any path by which information about test answers reaches training |
| Lineage | The record of which sources and pipeline steps produced each data item |
| MinHash LSH | Hashing that estimates Jaccard similarity and groups likely near-duplicates without comparing all pairs |
| Model collapse | Loss of distribution tails when models are trained recursively on model-generated data |
| Quasi-identifier | An attribute that is not identifying alone but can single someone out in combination |
| TDM exception | A legal exception permitting text and data mining, such as Articles 3 and 4 of the EU DSM Directive |
| Weak supervision | Producing probabilistic labels from many noisy labeling functions instead of hand labels |
