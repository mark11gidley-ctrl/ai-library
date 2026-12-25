# Preface


*Prompting AI Well* taught you to write one good prompt: clear instructions, the right context, examples, structured output, and a test set to prove it works. This book is about what happens next, when a prompt becomes part of a system that thousands of people depend on, that runs millions of times, and that has to keep working when the model underneath it changes.

At that scale, the hard problems are different. A prompt that is right 95% of the time is wrong 50,000 times in a million calls. A chain of five good prompts can be a poor pipeline. A long system prompt can contradict itself in ways no single test reveals. A score that went up by one point may be noise. This book gives you the methods to handle those problems with the same rigour an engineer brings to any production system.

**Who it is for.** Readers who have finished *Prompting AI Well*, or who already write prompts professionally: application developers, ML and evaluation engineers, researchers who run model experiments, and technical leads who own a product built on language models. You should be comfortable reading Python and basic statistics. Chapter 11 explains every statistical test it uses from first principles.

**What it assumes.** Everything in the first book: the six-part prompt, few-shot examples, system prompts, schemas with validation, reasoning prompts, retrieval, tool descriptions, test sets, and injection defences. This book refers back to that material by chapter (for example, “PAW Ch. 11” means *Prompting AI Well*, Chapter 11) rather than repeating it.

**How it fits the library.** *Large Language Models in Depth* explains the models. *Building AI Systems* covers production engineering in general. *AI Agents and Autonomous Systems* covers agent architecture. *AI Research Methods* covers experimental design. This book applies all four to the narrow, practical question of how to design, measure and run prompts that hold up.

**How to read it.**

1. Part I (Chapters 1 to 4) deepens the foundations: prompts as systems, context engineering, long system prompts and rule hierarchies, and calibrated, honest outputs.
2. Part II (Chapters 5 to 10) covers advanced patterns: conversations, multi-step pipelines, constrained structured generation, advanced retrieval, agents and multi-agent systems, and synthetic data.
3. Part III (Chapters 11 to 14) covers measurement and operations: statistically sound evaluation, automatic prompt optimization, production prompt operations, and robustness testing.
4. Appendix A is a pattern catalogue, Appendix B holds the solutions to every exercise, Appendix C is a glossary, Appendix D lists sources, and Appendix E records exactly what was and was not checked while writing this book.

**Conventions.**

- Prompts appear in `text` code blocks; template variables look like `{{document}}`.
- Code is Python 3.10 or later and uses only the standard library, so every listing runs as printed. Listings that would call a model use a small, deterministic stand-in so that you can run them offline and see the logic work; swap in your own `call_model` to use a real model. Every listing in this book was run while writing it, and the outputs shown are the real outputs.
- Citations link to original papers or to official vendor engineering posts. Where advice comes from a vendor rather than peer-reviewed work, the text says so.
- Vendor features (caching, structured outputs, context sizes, pricing) change every few months. Statements about them are current as of December 2026. Check current documentation before relying on a detail.
- Worked examples are illustrative scenarios built to show a method step by step. Their numbers are not measurements from a real deployment unless a source is cited.

**One idea to carry through the book.** At scale, a prompt is not a piece of text; it is a component with a failure rate. Your job is to know that rate, reduce it where it matters, and notice when it changes.
