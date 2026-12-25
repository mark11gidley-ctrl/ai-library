# Preface


*Modding Games* took you from a first texture swap to a published mod. *Advanced Game Modding* took you inside the game: binary formats, runtime patching, mod APIs, multiplayer, saves, testing and security. *Expert Game Modding* went one layer down, to the platforms underneath: dependency resolvers, virtual file systems, patch engines, distribution, crash triage and porting. This fourth book steps back and looks at the whole ecosystem at once.

A mod ecosystem is thousands of mods by hundreds of authors, all resting on one game and a few libraries. Questions about it cannot be answered by reading one mod. Which libraries would take a third of the ecosystem down if they broke? How long do mods stay maintained, and does the next breaking update change that? Which pairs of mods will conflict, before anyone installs them together? Which of three hundred mods should you test, in which combinations, to find the interaction bugs with fifty launches instead of two thousand? Which mods will the next update break, and can a model trained on the last update say so honestly? And when a language model writes mod code, or a mod generates content, what has to be true before you let it ship?

Those questions have methods behind them, borrowed from empirical software engineering, program analysis, software testing, statistics and machine learning. This book teaches the methods by building them, small and readable, and running them on one ecosystem from end to end. It finishes the way a research project finishes: with a study you could defend in front of other experts.

The rules from the earlier books still hold. Everything here is for single-player play, officially supported multiplayer, your own tools and data you are allowed to collect. It does not teach cheating, bypassing anti-cheat or DRM, collecting data a site forbids, or cloning anyone's voice or likeness without permission. Chapters 1 and 13 set out where research and AI meet the law and other people's rights.

## Who it is for

1. **Platform and tool builders** who run a mod site, loader, launcher or framework and want evidence, not guesses, about their ecosystem.
2. **Researchers and students** in software engineering, games or AI who want mod ecosystems as a subject, with methods they can trust.
3. **Leads of large modding projects** who need to test, triage and plan across hundreds of mods.
4. **Game developers** who want to know what their modding API does to the ecosystem that grows on it.

## What it assumes

You have read *Expert Game Modding* or have equivalent experience. You read Python comfortably. Some statistics helps: if you know what a mean, a probability and a p-value are, you have enough, and Chapters 4 and 11 explain the rest. No machine learning background is needed; Chapter 11 builds its models from scratch.

## How the examples were checked

Every example was run with Python 3.13 on Linux using only the standard library, so you can run them anywhere Python runs. The output shown is what the code printed, apart from timings, which depend on the machine. A listing that was not run says **not run** in its first line. Appendix F lists exactly what was and was not run.

Where the book describes a paper, a standard or a platform's policy, the page it relies on was opened and read in December 2026, and Appendix E lists those pages. Policies change, and nothing here is legal advice.

## How the book is organised

- **Part I, Mods as data (Chapters 1 to 4):** asking answerable questions and collecting data ethically, building a reproducible dataset, analysing the dependency graph, and measuring how long mods survive.
- **Part II, Static analysis of mods (Chapters 5 to 7):** reading mod code without running it, predicting conflicts and measuring how good the predictions are, and inferring what a mod is allowed to do.
- **Part III, Testing at scale (Chapters 8 to 10):** coverage-guided fuzzing of loaders and parsers, property-based, differential and metamorphic testing, and combinatorial and group testing for interactions.
- **Part IV, Machine learning and AI (Chapters 11 to 13):** honest models on mod data, language models as modding assistants, and generated content with its ethics.
- **Part V, The study (Chapter 14):** an ecosystem health study run end to end and written up as a paper.
- **Appendices:** exercise solutions, a glossary, checklists, the Tinkerton Lab listings, resources, and what was run.

## The running example: Tinkerton Lab

The first three books grew Tinkerton, a small crafting game, from a mod loader into Tinkerton 3, a full mod platform. This book studies the ecosystem that grew on Tinkerton 3: 300 mods by 54 authors, observed over two years and five game releases, including the breaking 2.0 update on day 400.

The ecosystem is made up. A seeded generator in `tinklab/ecosystem.py` creates it, so every reader gets the same 300 mods and the same numbers. Each mod has a manifest, a description, dependencies, a Python script that calls the Tinkerton 3 API, an install count and a maintenance history. Because we generated it, we also know the truth that real studies never see: which mods really broke on 2.0, what each mod really uses. That lets every method in the book be checked against the right answer, which is the best way to learn how far to trust it on real data.

The tools that study it form a package called `tinklab`, short for Tinkerton Lab. Each module is short enough to read in one sitting. Run the examples from the folder that contains `tinklab`, with `PYTHONPATH=.` so Python can find it:

```
PYTHONPATH=. python3 ch03/graph_demo.py
```

Appendix D lists the modules and what each one does.

## Conventions

- Code is in monospace. A block that starts with `Output` shows what the code printed.
- Each chapter ends with three exercises. Solutions are in Appendix A. Try each one before you look.
- "The first book", "the second book" and "the third book" mean *Modding Games*, *Advanced Game Modding* and *Expert Game Modding*. A reference like "third book, 9.4" points to a section there.
- Mod ids look like `m042`. Author names look like `author11`. All are invented.

# Part I: Mods as Data
