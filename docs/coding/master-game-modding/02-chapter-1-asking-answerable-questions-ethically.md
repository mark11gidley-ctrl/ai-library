# Chapter 1: Asking Answerable Questions, Ethically


Most bad ecosystem studies fail before they collect a single record. They ask a question nobody can answer with data, collect data they were not allowed to collect, or measure something that only looks like what they care about. This chapter is about the decisions that come before code: what to ask, what counts as evidence, and what you owe the people whose work you study.

## 1.1 What changes when you study an ecosystem

The earlier books treated a mod as something to build. Here a mod is also a data point. That changes three things.

1. **You stop being the author.** The mods you study were written by other people, for players, not for you. Their code, descriptions and update histories are their work, and your study can affect them: a list of "abandoned" mods or "risky" authors is a public judgement about real people.
2. **Anecdotes stop counting.** Every modder knows a story about a library that broke half the game's mods. A study has to say how many, out of how many, measured how, with what uncertainty.
3. **The game's data becomes the population.** If you only look at the mods on one site, your findings are about that site. If you only look at popular mods, they are about popular mods.

Real studies of this kind exist. Lee, Lin, Bezemer and Hassan studied the metadata of 9,521 mods for the 20 most-modded games on Nexus Mods and found, among other things, that official modding support goes with mods of better perceived quality, and that mod users are willing to report bugs but the site's bug tracker is used so unevenly that the reports are hard to act on. That is what a good ecosystem question looks like: specific, measurable, and useful to someone who can act on it.

## 1.2 From a worry to a research question

Start from what someone would do with the answer. "Are mods getting worse?" is a worry. A research question names a population, a measurement and a comparison:

| Worry | Research question | What the answer changes |
| --- | --- | --- |
| Libraries are a risk | Which mods are depended on, directly or transitively, by the most other mods, and who maintains them? | Where the platform spends its review and funding effort |
| Mods die young | How long do mods stay maintained, and do mods that patch game code stop sooner than data-only mods? | Whether to invest in a stable data API |
| Updates break everything | What share of mods did the 2.0 update break, and what predicts which ones? | Which mods to warn before the next breaking update |
| Conflicts are everywhere | What share of mod pairs conflict, and can a static check find them before install? | Whether the mod manager should warn at install time |

Write the question down before you look at the data. If you change it after seeing the data, say so in the write-up, because a question chosen to fit the data will always appear to be answered.

## 1.3 Kinds of claim and the evidence each needs

Claims come in three strengths, and each needs more evidence than the last.

- **Descriptive:** "38% of mods depend on Ultimate Config." This needs a complete or representative dataset and a clear definition of "depend on".
- **Associational:** "Mods that use hooks are maintained longer." This needs a comparison, a test of whether the difference could be chance (Chapter 4), and honesty about other differences between the groups.
- **Causal:** "Using hooks makes mods last longer." Observational data rarely supports this. Mods that use hooks may be written by more experienced authors, and experience, not hooks, may be what keeps them alive. Unless you ran an experiment, write associational claims and name the alternative explanations.

Predictions are a fourth kind, covered in Chapter 11. A model can predict well without telling you anything about causes, and that is fine as long as you do not pretend otherwise.

## 1.4 Validity: the four ways a study goes wrong

Researchers group threats to a study into four kinds. Use them as a checklist when you design a study and again when you write it up.

1. **Construct validity:** does your measurement capture the thing you mean? "Last update more than 180 days ago" is not the same as "abandoned"; some mods are finished.
2. **Internal validity:** is the relationship you found real, or produced by something else? A difference between two groups can come from how the groups were chosen.
3. **External validity:** does it hold beyond your data? Findings on one game's ecosystem may not hold for another's.
4. **Reliability:** would someone else, running your method on your data, get the same numbers? This is why Chapter 2 snapshots data with a hash and every analysis in this book is a script.

The ACM SIGSOFT Empirical Standards, a community project led by Paul Ralph, set out what reviewers in software engineering expect for each research method, from repository mining to experiments. They are worth reading before your first study, because they tell you what a reviewer will ask before they ask it.

## 1.5 What you may collect

Mod sites are run by companies with terms of service, and their data is other people's work. Before collecting anything, answer five questions.

1. **Is there an official API?** Use it. It exists so that tools do not scrape pages. Modrinth, for example, documents a public API with a rate limit (300 requests per minute per IP address at the time of writing), reports the limit in response headers, and requires a User-Agent that uniquely identifies your client.
2. **What do the terms say?** Some sites forbid automated collection, bulk downloading of files or reuse of data for research. If the terms forbid it, ask the site; many will say yes to a researcher who explains the study.
3. **What does robots.txt say?** The Robots Exclusion Protocol, standardised as RFC 9309 in 2022, lets a site say which paths crawlers should avoid. The standard is explicit that these rules "are not a form of access authorization", so robots.txt never makes collection allowed if the terms forbid it, but you should still respect it.
4. **Do you need the files?** Metadata (names, dependencies, dates, download counts) answers most ecosystem questions. Downloading every mod archive costs the site bandwidth and raises licence questions. Chapters 5 to 7 analyse mod code, so a study that needs code should use mods whose licences allow it, or ask.
5. **Do you need personal data?** Author names are personal data in many jurisdictions. Most studies need only a stable pseudonym per author, so store a keyed hash instead of the name.

## 1.6 People in the data

Ecosystem data is about people. Four habits keep a study fair to them.

- **Minimise.** Collect only fields your question needs, and delete raw data you no longer need.
- **Pseudonymise.** Replace author names with stable ids before analysis. Keep the key separate, and destroy it when the study ends if you can.
- **Aggregate before you publish.** "Five accounts could affect 60% of mods" helps the ecosystem. A ranked list of named authors with "risk scores" can invite harassment.
- **Disclose responsibly.** If your analysis finds a security problem in a specific mod, as Chapter 7's might, tell the author and the site privately first and give them time to fix it, as the second book's chapter on security described.

If you work at a university, a study that collects data about people may need approval from an ethics board even when the data is public. Ask before you start, not after.

## 1.7 The study plan

A one-page plan, written before any code, saves weeks. Tinkerton Lab's plan for this book is below. Every later chapter fills in one of its rows.

| Question | Data | Method | Chapter |
| --- | --- | --- | --- |
| Which mods does everything rest on? | Manifests (dependencies) | Graph reach, PageRank, author reach | 3 |
| How long do mods stay maintained? | Creation and last-update dates | Kaplan-Meier, log-rank test | 4 |
| What do mods actually do? | Mod scripts | AST analysis, API usage index | 5 |
| Which pairs conflict? | Scripts, run in a test game | Static rules checked against runs | 6 |
| Do manifests tell the truth? | Scripts and manifests | Capability inference | 7 |
| How do we test hundreds of mods? | Launch results | Covering suites, group testing | 10 |
| Which mods will the next update break? | Code features, 2.0 outcomes | Logistic regression, time split | 11 |

## Exercises

1. Turn each worry into a research question in the style of 1.2, with a population, a measurement and what the answer would change: (a) "Nobody reads mod descriptions." (b) "AI-generated mods are flooding the site." (c) "Big mods are buggier."
2. A study reports: "Mods with a Discord link in their description get 3.2 times more downloads, so linking a Discord server increases downloads." Name the kind of claim it makes, the kind of claim the data supports, and two alternative explanations.
3. Write a data management plan of at most ten lines for collecting dependency and update metadata from a mod site with a public API. Cover what you collect, what you do not, how you identify your client, how you store author names and when you delete raw data.
