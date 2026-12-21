# Chapter 13. Data for Specific Modalities


The lifecycle in Chapter 1 holds for every modality, but each modality changes what “duplicate”, “quality”, “leakage” and “personal data” mean. This chapter gives the specific checks for each, with the landmark datasets that taught the field.

## 13.1 Text across languages

- **Language identification** fails on short texts, code-switching and closely related languages; audit per language with native speakers.
- **Tokenizer fairness:** the same content can cost very different numbers of tokens across languages. [Petrov et al. (2023)](https://arxiv.org/abs/2305.15425) found differences of up to 15 times, which raises cost and shortens effective context for some languages. Check token counts per language when building a tokenizer’s training mix.
- **Filters tuned on English** (stop words, perplexity, quality classifiers) misfire elsewhere; build per-language filters or validate with native speakers.

## 13.2 Code

- **Licensing and opt-out:** [The Stack (Kocetkov et al., 2022)](https://arxiv.org/abs/2211.15533) kept permissively licensed repositories and offered developers an opt-out; [The Stack v2 (Lozhkov et al., 2024)](https://arxiv.org/abs/2402.19173) built on the Software Heritage archive across more than 600 languages.
- **Secrets:** remove API keys, passwords and private keys with secret scanners before training; models reproduce them.
- **Near-duplicates and forks:** repositories are forked and vendored heavily; deduplicate at file level.
- **Generated and minified files:** drop lock files, build outputs and minified bundles.
- **Verification:** execution and tests turn code into verifiable training signal (Chapters 6 and 7).
- **Contamination:** coding benchmarks leak through GitHub; prefer time-split evaluations such as LiveCodeBench (Chapter 9).

## 13.3 Images and image-text pairs

- **Scale and filtering:** [LAION-5B (Schuhmann et al., 2022)](https://arxiv.org/abs/2210.08402) released 5.85 billion image-text pairs filtered by CLIP similarity. [DataComp (Gadre et al., 2023)](https://arxiv.org/abs/2304.14108) held the model fixed and compared filtering methods; its best 1.4B-pair subset trained a better CLIP model than LAION-2B at equal compute.
- **Illegal content:** a 2023 Stanford Internet Observatory investigation identified known child sexual abuse material in LAION-5B, and LAION withdrew the dataset and later re-released a cleaned version, Re-LAION-5B. Screen every image corpus with hash-matching services and classifiers, and keep URLs and hashes so content can be removed later.
- **Perceptual deduplication:** use perceptual hashes or embedding similarity, because resized or recompressed copies have different bytes.
- **People:** faces are biometric data in many jurisdictions; blur or exclude where you lack a basis, and audit skin-tone and geographic coverage (Chapter 8).
- **Captions:** alt text is noisy; many pipelines re-caption images with a vision-language model, which improves alignment but imports that model’s errors.

## 13.4 Audio and speech

- **Weak supervision at scale:** [Whisper (Radford et al., 2022)](https://arxiv.org/abs/2212.04356) trained on 680,000 hours of audio paired with transcripts from the internet, and had to filter out transcripts that were themselves produced by speech recognition systems.
- **Crowdsourced, consented speech:** Mozilla Common Voice ([Ardila et al., 2020](https://arxiv.org/abs/1912.06670)) collects donated, validated recordings under a public-domain dedication.
- **Coverage:** accents, ages, recording devices, noise conditions and speech impairments; report error rates per group.
- **Voice is biometric:** voices identify people and can be cloned. Record consent scope explicitly, especially for voice synthesis.
- **Alignment:** check transcript-audio alignment and timestamp drift; misaligned segments act as label noise.

## 13.5 Video

- **Volume:** video is expensive to store and process; sample frames or clips and record the sampling policy.
- **Scene-level deduplication:** the same footage is re-uploaded, cropped and re-edited; deduplicate with frame embeddings over time windows.
- **Captioning:** large video datasets are captioned automatically, for example Panda-70M ([Chen et al., 2024](https://arxiv.org/abs/2402.19479)) with 70 million captioned clips; audit caption accuracy on a sample.
- **Rights and people:** video carries multiple layers of rights (footage, music, performers) and many identifiable people.

## 13.6 Tabular data

- **Schema and units:** validate types, ranges and units at ingestion; unit mix-ups are silent killers.
- **Missingness:** distinguish missing at random from missing for a reason (a test not ordered because the patient looked healthy); the pattern of missingness often leaks the label.
- **Target and temporal leakage:** check when each column becomes known (Chapter 9).
- **Imbalance:** for rare outcomes, report precision-recall metrics and calibrate thresholds; resampling changes predicted probabilities.
- **Privacy:** tabular records are the classic re-identification target (Chapter 11).

## 13.7 Time series and sensor streams

- **Always split by time,** with a gap between training and test windows when features use lagged values.
- **Clock and sampling issues:** resampling, time zones, daylight saving shifts and sensor gaps; record how each was handled.
- **Drift:** distributions shift with seasons, firmware updates and fleet changes; monitor input statistics in production and keep a rolling evaluation set.
- **Labels from events:** define event windows precisely; off-by-one windows create leakage.

## 13.8 Robotics and embodied data

- **Cross-embodiment pooling:** [Open X-Embodiment (2023)](https://arxiv.org/abs/2310.08864) pooled over one million robot trajectories from 22 robot types and showed that training on pooled data improved performance on many individual robots.
- **Diverse real-world collection:** [DROID (Khazatsky et al., 2024)](https://arxiv.org/abs/2403.12945) collected 76,000 teleoperated trajectories across many buildings and scenes, emphasizing environment diversity.
- **Simulation:** domain randomization (Chapter 6) supplies cheap data, but always validate on real hardware.
- **Synchronization and calibration:** camera, joint and force streams must share a clock; store calibration per episode.
- **Success labels and failures:** record failed attempts and their causes; they are as informative as successes.
- **Safety:** filter demonstrations that include unsafe actions, and record operator identity and skill.

## 13.9 Medical and other regulated data

- **De-identification standards:** US HIPAA allows de-identification by removing 18 listed identifiers (Safe Harbor) or by expert determination. Medical images carry identifiers in DICOM headers and sometimes burned into pixels.
- **Label quality:** expert disagreement is common; use adjudication panels and report agreement (Chapter 4).
- **Site effects:** hospital, scanner and protocol differences create shortcuts (Chapter 8); validate on external sites.
- **Governance:** data-use agreements, ethics approval and audit trails are prerequisites, not paperwork.

## Summary

| Modality | Main duplicate type | Main leakage risk | Main personal-data risk |
| --- | --- | --- | --- |
| Text | Reposts, boilerplate | Benchmarks on the web | Names, contact details |
| Code | Forks, vendored files | Benchmarks on GitHub | Secrets, author identities |
| Images | Resized copies | Test images re-uploaded | Faces, illegal content |
| Audio | Re-uploads | Same speaker in train and test | Voice biometrics |
| Video | Re-edited footage | Same scene across splits | Faces, voices |
| Tabular | Repeated records | Target and temporal leakage | Quasi-identifiers |
| Time series | Overlapping windows | Random splits | Location traces |
| Robotics | Repeated episodes | Same scene across splits | Bystanders in camera views |

## Exercises

1. Design a deduplication and split strategy for a dataset of video clips from 500 cooking channels.
2. List the checks you would run before training a speech model on call-center recordings.

## Reading list

- Gadre et al. (2023), *DataComp: In search of the next generation of multimodal datasets*.
- Radford et al. (2022), *Robust Speech Recognition via Large-Scale Weak Supervision*.
- Lozhkov et al. (2024), *StarCoder 2 and The Stack v2: The Next Generation*.
- Open X-Embodiment Collaboration (2023), *Open X-Embodiment: Robotic Learning Datasets and RT-X Models*.
- Petrov et al. (2023), *Language Model Tokenizers Introduce Unfairness Between Languages*.
