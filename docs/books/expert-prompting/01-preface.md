# Preface


*Prompting AI Well* taught you to write one good prompt. *Advanced Prompting* taught you to run prompts as engineered components: pipelines, agents, rigorous evaluation and production operations. This book is about the questions that remain once you can do both. Why does a prompt work at all? What is the model doing with the words you give it? When is more thinking worth paying for, and when does it hurt? How do you defend a system whose instructions and data share one channel? When should you stop prompting and change the model instead? And how do you know that any of your answers is true?

These are the questions experts argue about, and the answers come from research as much as from practice. So this book reads more of the literature than its predecessors, and it is more careful about the strength of each claim. Where a result is a robust regularity, it says so. Where it is one paper on one model, it says that too.

**Who it is for.** Readers who have finished *Advanced Prompting*, or who already build and evaluate prompted systems professionally: ML and evaluation engineers, applied researchers, technical leads who own an AI product, and security engineers responsible for agents. You should be comfortable with Python, basic probability and the statistics in *Advanced Prompting*, Chapter 11.

**What it assumes.** Everything in the first two books. References look like "PAW Ch. 6" for *Prompting AI Well* and "AP Ch. 11" for *Advanced Prompting*. This book does not repeat their material: it does not re-teach context packing, release gates, perturbation harnesses or the basic statistics of prompt comparison.

**How it fits the library.** *Large Language Models in Depth* explains how models are built and trained. *AI Safety and Governance* covers the wider safety field. *AI Research Methods* covers experimental design in general. *AI Agents and Autonomous Systems* covers agent architecture. This book applies all four to one practical question: how to steer a language model well, and how to know you have.

**How to read it.**

1. Part I (Chapters 1 to 4) covers the science of prompting: what the research shows, how to measure a model's response to a prompt directly, what is known about the mechanisms inside the model, and how reasoning models change the craft.
2. Part II (Chapters 5 and 6) covers spending compute wisely: sampling, voting and verification, and routing work between models of different cost.
3. Part III (Chapters 7 to 10) covers frontier systems: long-horizon agents, multimodal inputs, written behaviour specifications, and security architecture for systems that read untrusted text.
4. Part IV (Chapters 11 to 14) covers optimisation, adaptation and research: automatic prompt optimisation, the alternatives to prompting (distillation, fine-tuning, steering), evaluation at the frontier, and how to run prompt experiments that hold up.
5. Appendix A gives decision guides, Appendix B the solutions to every exercise, Appendix C a glossary, Appendix D the sources, and Appendix E an account of exactly what was and was not checked.

**Conventions.**

- Prompts appear in `text` code blocks; template variables look like `{{document}}`.
- Code is Python 3.10 or later and uses only the standard library. Listings that would call a model use small, deterministic simulations or stand-ins, so that you can run them offline and see the logic work. Every listing was run while writing this book, and the outputs shown are the real outputs.
- Citations link to original papers or to official vendor documentation and engineering posts. Where advice comes from a vendor rather than peer-reviewed work, the text says so.
- Vendor features (thinking controls, caching, image limits, prices) change every few months. Statements about them are current as of December 2026. Check current documentation before relying on a detail.
- Worked examples are illustrative scenarios built to show a method step by step. Their numbers are not measurements from real deployments unless a source is cited.

**One idea to carry through the book.** A prompt is a hypothesis about how a model will behave. Expertise is the discipline of testing that hypothesis honestly: knowing what is established, measuring what is not, and spending effort where the evidence says it matters.
