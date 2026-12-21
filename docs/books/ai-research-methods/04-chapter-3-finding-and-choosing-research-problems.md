# Chapter 3. Finding and Choosing Research Problems


Choosing the problem is the most important decision in a project, and the one researchers spend least time on. A well-chosen problem makes average execution publishable. A poorly chosen one wastes excellent execution. Spend days choosing, not hours.

## 3.1 What makes a problem worth working on

Richard Hamming’s 1986 talk [You and Your Research](https://www.cs.virginia.edu/~robins/YouAndYourResearch.html) asked scientists to name the important problems in their field and then asked why they were not working on them. His point was not that every project must be grand. It was that importance should be a deliberate choice, weighed against your chance of success.

Five questions help you judge a candidate problem.

1. **Importance:** If it works, who changes what they do? A result that changes practice, or settles a contested question, beats a small gain on one benchmark.
2. **Tractability:** Can you get a clear answer with the time, data and compute you have? A smaller question answered cleanly beats a large one answered vaguely.
3. **Comparative advantage:** Why you? Unusual data, skills from another field, access to a domain, or a contrarian insight all count. Large labs are better placed for problems that need only scale.
4. **Timeliness:** Is the field ready? Too early and nobody cares; too late and the obvious ideas are taken.
5. **Informativeness of failure:** If the main idea fails, will you still learn something publishable? Projects with a good negative-result fallback are much safer.

DARPA’s Heilmeier Catechism asks similar questions in plain language: what are you trying to do, how is it done today, what is new in your approach, who cares, what are the risks, and how will you know you have succeeded. Answering them in a page is a good test of a project before it starts.

## 3.2 Kinds of contribution

Not every paper proposes a new method. Reviewers value several kinds of contribution, and the right kind depends on your resources.

| Contribution | What it delivers | Fits limited compute? |
| --- | --- | --- |
| New method | A technique that beats strong baselines or enables something new | Sometimes, at small scale |
| Empirical analysis | A careful study explaining when and why something works | Yes |
| Benchmark or dataset | A new way to measure progress or a missing resource | Yes |
| Theory | A proof, bound or framework that explains behavior | Yes |
| Reproduction or negative result | Evidence that a published claim holds, fails or needs limits | Yes |
| Position paper | An argued case for a direction or change in practice | Yes |
| System or tool | Software that makes research faster or possible | Yes |

NeurIPS runs separate tracks for evaluations and datasets and for position papers ([2026 call for papers](https://neurips.cc/Conferences/2026/CallForPapers)), and TMLR publishes sound work regardless of novelty. These outlets exist because the field needs contributions other than new methods.

## 3.3 Where good problems come from

Good ideas rarely arrive from thinking hard about a topic in general. They come from contact with specific evidence.

- **Doubts written while reading.** The “What I doubt” line from Chapter 2 is a list of research questions.
- **Failures in your own experiments.** When something breaks unexpectedly, the explanation is often a paper.
- **Gaps between papers.** Two lines of work that never cite each other, or two papers with conflicting results, signal an open question.
- **Limitations sections.** Authors often name the next problem themselves.
- **Transfer from another field.** A method standard in statistics, neuroscience or control may be unknown in your corner of ML.
- **New capabilities.** Each new model generation makes some old problems easy and creates new ones, such as evaluating agents or detecting contamination.
- **Practice.** Engineers in industry hit problems that academic benchmarks miss.

John Schulman’s essay [An Opinionated Guide to ML Research](http://joschu.net/blog/opinionated-guide-ml-research.html) (2020) distinguishes goal-driven research, which aims at a capability and solves what blocks it, from idea-driven research, which starts from a technique and looks for uses. He argues that goal-driven work tends to be more distinctive, because your goal leads you to problems others are not looking at.

## 3.4 Avoiding common traps

- **The crowded problem.** If ten groups announced the same idea last month, your version needs a clear edge. Check arXiv and recent workshop programs before committing.
- **The benchmark treadmill.** A 0.3-point gain on a saturated leaderboard rarely interests reviewers, and it may be noise.
- **The scale trap.** Rich Sutton’s essay [The Bitter Lesson](http://www.incompleteideas.net/IncIdeas/BitterLesson.html) (2019) argues that general methods that use more computation have repeatedly beaten clever hand-built ones. Be careful with ideas whose benefit may vanish as models grow, and test that risk early.
- **The unfalsifiable project.** If no possible result would count against your idea, it is not yet a research question. Chapter 4 shows how to fix this.
- **The sunk cost.** Set a kill date. If the key signal has not appeared by then, change direction.

## 3.5 A one-week problem selection process

1. **Days 1 to 2:** List 10 to 20 candidate questions from your reading notes and experiments.
2. **Day 3:** Score each from 1 to 5 on importance, tractability, comparative advantage and informativeness of failure. Drop anything scoring 2 or less on tractability.
3. **Day 4:** For the top three, write a one-page Heilmeier-style pitch and search hard for prior work. Many candidates die here, which is the point.
4. **Day 5:** Design the smallest experiment that could kill each surviving idea in under a week.
5. **Days 6 to 7:** Discuss the pitches with someone who will disagree with you. Choose one, and write down the kill date.

## 3.6 Worked example: scoring three candidates

The running-example team scored three candidates that came out of their literature map.

| Candidate | Importance | Tractability | Advantage | Failure still useful | Decision |
| --- | --- | --- | --- | --- | --- |
| A new gradient-based selector for 70B models | 4 | 1 | 1 | 2 | Drop: needs compute they lack |
| Do cheap heuristic filters match costly selectors at equal tuning budget? | 4 | 4 | 3 | 5 | Choose |
| A new instruction dataset in a low-resource language | 4 | 3 | 4 | 3 | Keep as next project |

Candidate two won because every outcome teaches something. If cheap filters match costly ones, practitioners save money. If they do not, the paper quantifies what the cost buys. The team set a kill date: if a pilot at 1B parameters showed no difference larger than seed noise in either direction by week three, they would reframe the work as a variance study.

## Checklist for Chapter 3

- [ ] I can state why the problem matters and who would act on the answer.
- [ ] I have searched for prior work specifically to prove my idea is not new.
- [ ] The project is feasible with my data, time and compute.
- [ ] A negative result would still be informative.
- [ ] I have a kill date and a smallest-possible first experiment.
