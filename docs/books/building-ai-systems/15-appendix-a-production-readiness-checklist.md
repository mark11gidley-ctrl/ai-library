# Appendix A: Production readiness checklist


Use this before any AI feature reaches real users.

**Quality**

- [ ] An evaluation set of real, tagged cases, including adversarial ones, with written pass criteria
- [ ] A CI gate that blocks prompt, model and retrieval changes that lower the pass rate
- [ ] Any model judge calibrated against human labels
- [ ] Retrieval and generation evaluated separately

**Safety and security**

- [ ] Tools scoped to least privilege and to the current user
- [ ] Human approval or deterministic checks on every action that sends, pays, deletes or publishes
- [ ] Retrieval filtered by user permissions before content reaches the model
- [ ] Model output escaped, validated and never executed outside a sandbox
- [ ] Links and images in rendered output allowlisted
- [ ] No secrets or other users’ data in prompts
- [ ] Red-team cases for injection through every input channel

**Operations**

- [ ] Model ids pinned; prompts and settings versioned in configuration
- [ ] Traces with model, prompt version, retrieved ids, tool calls, tokens, latency and cost
- [ ] Logged content protected, redacted and retained only as long as approved
- [ ] Drift and quality dashboards with alerts
- [ ] Feature flag, kill switch, fallback model and rollback plan
- [ ] Per-user and global rate and spending limits

**Cost and latency**

- [ ] Cost per successful task measured per feature
- [ ] Stable prompt prefixes ordered first and cached
- [ ] Non-urgent work sent through batch APIs
- [ ] Streaming enabled for interactive responses
- [ ] Reasoning budget and model tier set per route

**Documentation**

- [ ] Model or system card with intended use, evaluation results and known limits
- [ ] Data cards with sources, licences and lineage
- [ ] Incident runbook with named owners
