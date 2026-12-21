# Part XIII: Research skills


Good AI research is a disciplined loop: find an important, tractable question, run the simplest experiment that could answer it, and report the result honestly enough that others can build on it. These skills matter in industry as much as academia, because every serious AI team runs experiments.

## 1. Reading papers efficiently

Use a three-pass method (Keshav, *How to Read a Paper*, ACM SIGCOMM CCR, 2007):

1. **Five minutes:** title, abstract, introduction, section headings, figures and conclusion. Decide whether to continue.
2. **One hour:** read the body, study figures and tables, note the key claims and the evidence for each. Skip proofs.
3. **Several hours, for papers that matter:** re-derive the method, check assumptions, and ideally reimplement the core result.

While reading, ask: What exactly is claimed? Compared with which baselines, at what compute? How large are the gains relative to variance? What would falsify the claim? Track papers with a reference manager (Zotero) and keep short notes on each.

**Staying current without drowning.** Follow arXiv categories cs.LG, cs.CL, cs.CV and cs.AI through curated feeds, read the proceedings highlights of NeurIPS, ICML, ICLR, ACL, EMNLP, CVPR and ICCV, and follow a small set of researchers whose judgment you trust. Depth on a few papers beats skimming hundreds.

## 2. Choosing problems

- Prefer problems that are **important** (someone cares about the answer), **tractable** (you can make progress with your resources) and **neglected** (not 50 groups racing on it).
- Work where you have an edge: unusual data, domain knowledge, tooling or a fresh perspective.
- Richard Hamming’s talk *You and Your Research* (1986) and John Schulman’s *An Opinionated Guide to ML Research* (2020 blog post) are worth reading early.

## 3. Experiment design

- **Start small.** Get a signal on a small model or subset in hours, not weeks. Scale only what works.
- **Strong baselines.** Tune baselines as carefully as your method; many claimed gains vanish against a well-tuned baseline (Melis et al., *On the State of the Art of Evaluation in Neural Language Models*, arXiv:1707.05589).
- **Ablations.** Remove each component to show it matters.
- **Seeds and uncertainty.** Run multiple seeds and report spread; use appropriate statistical tests.
- **Controls for compute.** Compare at equal training compute or report compute alongside results.
- **Pre-register what success means** before you run the decisive experiment to avoid motivated reasoning.
- **Keep a lab notebook:** what you ran, why, what happened and what you concluded.

## 4. Reproducibility

Release code, configs, data or data-generation scripts, model checkpoints where possible, and exact evaluation scripts. NeurIPS and other venues ask authors to complete a reproducibility or paper checklist (Pineau et al., *Improving Reproducibility in Machine Learning Research*, arXiv:2003.12206). Before claiming a result, try to reproduce it yourself from a clean checkout.

## 5. Writing papers

**Standard structure**

1. **Abstract:** problem, approach, key result with a number, why it matters.
2. **Introduction:** motivation, the gap, your contributions as a bulleted list.
3. **Related work:** position your work honestly against prior art.
4. **Method:** enough detail to reimplement.
5. **Experiments:** setup, baselines, main results, ablations, analysis.
6. **Limitations and broader impact.**
7. **Conclusion.**

**Writing advice.** Lead with the main claim; one idea per paragraph; every figure should make a point stated in its caption; define notation once and keep it consistent; and cut any sentence that does not help the reader. Simon Peyton Jones’s talk *How to Write a Great Research Paper* is a classic guide.

## 6. Peer review, publishing and ethics

- Major venues: NeurIPS, ICML, ICLR (general ML); ACL, EMNLP, NAACL (language); CVPR, ICCV, ECCV (vision); AAAI, IJCAI (broad AI); FAccT (fairness and accountability); TMLR and JMLR (journals). Preprints on arXiv are standard.
- Write reviews you would want to receive: summarize the paper, assess claims against evidence, and give specific, actionable feedback.
- Research ethics: cite fairly, never fabricate or selectively report results, disclose conflicts and AI-tool use according to venue policy, consider dual-use risks, and follow responsible disclosure for security findings.

## 7. Using AI tools in research

LLMs are useful for literature search, code, drafting and checking derivations, but they can invent citations and subtly wrong reasoning. Verify every reference against the source, test every generated code path and remain the author responsible for every claim.

## Summary

- Read in passes, choose important and tractable problems, iterate fast at small scale.
- Use strong baselines, ablations, multiple seeds and compute-matched comparisons.
- Release code and data, write clearly and report honestly, including limitations.

## Further reading

- Keshav, *How to Read a Paper* (2007).
- Schulman, *An Opinionated Guide to ML Research* (2020).
- Lipton and Steinhardt, *Troubling Trends in Machine Learning Scholarship* (arXiv:1807.03341).
- Hamming, *The Art of Doing Science and Engineering* (Stripe Press reprint, 2020).
