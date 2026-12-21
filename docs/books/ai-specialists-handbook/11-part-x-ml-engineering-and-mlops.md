# Part X: ML engineering and MLOps


Most of the work in a real AI system is not the model: it is data pipelines, serving, monitoring and the processes that keep everything reproducible and safe to change. Sculley et al. made this point in *Hidden Technical Debt in Machine Learning Systems* (NeurIPS 2015), and it is truer for LLM systems today.

## 1. The ML lifecycle

1. **Problem framing.** Define the decision the model supports, the success metric, the cost of errors and a non-ML baseline. Many problems are better solved by rules or a simple model.
2. **Data.** Collection, labelling, validation, versioning and documentation (datasheets: Gebru et al., arXiv:1803.09010).
3. **Training and experimentation.** Reproducible pipelines, tracked experiments, hyperparameter search.
4. **Evaluation.** Offline metrics, slice analysis, safety and fairness checks (Part IX).
5. **Deployment.** Packaging, serving, gradual rollout.
6. **Monitoring.** Data drift, prediction drift, quality, latency and cost.
7. **Iteration.** Retraining, feedback loops and retirement of old models.

## 2. Data engineering for ML

- **Pipelines and orchestration:** Airflow, Dagster, Prefect or cloud-native equivalents; distributed processing with Spark, Ray or Beam.
- **Feature stores** keep training and serving features identical, preventing training–serving skew.
- **Data validation:** schema checks, range checks and distribution checks before training and at serving time (for example Great Expectations or TensorFlow Data Validation).
- **Labelling operations:** clear guidelines, inter-annotator agreement, gold-standard checks and fair treatment and pay for annotators.

## 3. Deployment patterns

| Pattern | When to use |
| --- | --- |
| Batch prediction | Scores needed daily or hourly, such as recommendations or risk scores |
| Online API (REST or gRPC) | Real-time predictions with latency budgets |
| Streaming | Event-driven predictions on Kafka-style streams |
| Edge and on-device | Privacy, offline use or very low latency; needs quantization and compression |
| LLM gateway | Routing, caching, rate limiting, logging and fallback across several model providers |

**Safe rollout.** Shadow deployment (run the new model silently alongside the old), canary releases to a small share of traffic, A/B tests with pre-registered metrics, and instant rollback.

## 4. Serving infrastructure

- **Containers and orchestration:** Docker and Kubernetes, with GPU scheduling.
- **Model servers:** Triton Inference Server, TorchServe, BentoML, Ray Serve, and vLLM, SGLang or TensorRT-LLM for language models.
- **Optimization:** quantization, batching, compilation (`torch.compile`, TensorRT, ONNX), distillation to smaller models and caching of repeated requests or prompt prefixes.
- **Cost control:** autoscaling, right-sizing hardware, spot instances for training, and routing easy queries to cheaper models.

## 5. Monitoring and observability

- **Data drift:** input distributions change (new users, seasons, products). Track statistics such as population stability index or KL divergence per feature.
- **Concept drift:** the relationship between input and label changes; detect it with delayed labels or proxy metrics.
- **Quality:** sampled human review, user feedback, automated graders for LLM outputs.
- **Operations:** latency percentiles (p50, p95, p99), error rates, throughput, GPU utilization and cost per request.
- **LLM-specific:** trace every prompt, retrieved context, tool call and output; monitor hallucination rates, refusal rates, jailbreak attempts and token usage.

## 6. Building LLM applications in production

- Treat prompts as code: version them, review changes and run your evaluation suite on every edit.
- Use structured outputs (JSON schemas) and validate them; retry or repair on failure.
- Add guardrails: input and output filters, PII redaction, permission checks on tools, and human approval for high-impact actions.
- Defend against prompt injection: separate trusted instructions from untrusted content, restrict what tools can do, and never give an agent more access than its task needs.
- Plan for model changes: providers update and retire models, so pin versions and keep regression tests.

## 7. Security and privacy

- **Threats:** data poisoning, model extraction, membership inference, adversarial examples, prompt injection and supply-chain attacks on model files and packages. See NIST AI 100-2, *Adversarial Machine Learning: A Taxonomy and Terminology of Attacks and Mitigations*, and the OWASP Top 10 for LLM Applications.
- **Privacy techniques:** data minimization, access controls, differential privacy (Abadi et al., *Deep Learning with Differential Privacy*, arXiv:1607.00133), federated learning (McMahan et al., arXiv:1602.05629) and secure enclaves.
- **Model files:** prefer safe serialization formats such as safetensors over Python pickle, which can execute code when loaded.

## 8. Responsible engineering artifacts

Ship documentation with every model: model cards (Mitchell et al., arXiv:1810.03993), datasheets for datasets, evaluation reports, known limitations and an incident response plan. These are increasingly expected by customers and required by regulation (Part XII).

## Summary

- The model is a small part of an ML system; data, serving and monitoring dominate effort and risk.
- Deploy gradually, monitor drift and quality, and keep everything versioned and reproducible.
- LLM systems add prompts, retrieval, tools and injection risk to the engineering surface.

## Further reading

- Huyen, *Designing Machine Learning Systems* (O’Reilly, 2022) and *AI Engineering* (O’Reilly, 2025).
- Zinkevich, *Rules of Machine Learning: Best Practices for ML Engineering* (Google, free online).
- Google Cloud, *MLOps: Continuous delivery and automation pipelines in machine learning* (free online).
- Full Stack Deep Learning course materials (free online).
