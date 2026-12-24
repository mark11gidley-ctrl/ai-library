# Preface


A prompt is a specification. This book teaches you to write prompts the way a good engineer writes a specification: clear about the goal, complete about the context, explicit about the output, and tested against real cases before anyone relies on it.

**Who it is for.** Anyone who uses large language models seriously: developers building applications, researchers running experiments, analysts and writers who use chat assistants every day, and technical leads who review other people’s prompts. No machine learning background is needed for Chapters 1 to 6 and 13. Chapters 7 to 12 and 14 assume you can read short Python listings and know what an API call is.

**How it fits the library.** *Large Language Models in Depth* explains how the models work inside. *Building AI Systems* covers production engineering. *AI Agents and Autonomous Systems* goes deep on agents. This book sits between them and the reader’s keyboard: it is about the words, structure and test cases you give a model, and why they matter.

**How to read it.**

1. Part I (Chapters 1 to 4) gives the foundations: how a model reads a prompt, how to write clear instructions, how to use examples and formatting, and how system prompts and roles work.
2. Part II (Chapters 5 to 10) covers task patterns: structured output, reasoning, long documents and retrieval, tools and agents, code, and images and other modalities.
3. Part III (Chapters 11 to 14) covers practice: evaluating prompts, building template libraries, diagnosing failures, and defending against prompt injection.
4. Appendix A is a one-page catalogue of patterns. Appendix B holds the solutions to every exercise.

**Conventions.**

- Prompts appear in `text` code blocks. Placeholders that your code fills in look like `{{ticket_text}}`.
- *Before* and *after* pairs show a weak prompt, what goes wrong, and a revised prompt. The revised prompt is not the only good answer; it shows one sound way to fix the problem.
- Code is Python 3.10 or later. Listings that call a model use a small `call_model(system, messages)` helper so that the logic stays independent of any one vendor’s SDK.
- Citations link to the original paper or to official vendor documentation. Where advice comes from a vendor guide rather than peer-reviewed work, the text says so.
- Model behaviour and vendor features change every few months. Statements about specific features are current as of December 2026 and are dated where it matters. Check the vendor’s current documentation before relying on a feature detail.

**One idea to carry through the book.** A model cannot read your mind, but it reads your prompt very literally and very completely. Almost every technique in this book is a way of closing the gap between what you meant and what you wrote.
