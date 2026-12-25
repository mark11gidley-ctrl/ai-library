# Appendix E: What was and was not checked


This appendix records how the book was checked, so that readers know how far to rely on each kind of statement.

**Code.** All 19 Python listings, across 14 chapters, were run with Python 3.13 using only the standard library, and every output block shows the real output of that run. After the book was assembled, every listing was extracted from the final text and run again to confirm that its output still matches. The exercise answers in Appendix B that quote numbers were produced by running the modified listings. The listings use simulations and toy stand-ins (a copying rule, a taint tracker, a simulated judge, simulated test sets with fixed random seeds). They demonstrate the logic of each technique; they do not show how any real model behaves.

**Citations.** Every paper and page in Appendix D was opened on December 25, 2026, and its title, authors and date were confirmed. The specific figures quoted in the text (for example 76 points in Sclar et al., 17.7% to 78.7% in Kojima et al., up to 36% in Turpin et al., 77% against 84% for CaMeL, 97 tasks and 629 security cases in AgentDojo, 0.94 to 0.98 in length-controlled AlpacaEval, the 90.2%, 15 times and 80% figures in Anthropic's multi-agent post, and the vision, caching and thinking details in Anthropic's documentation) were checked against the abstract or the page itself. Descriptions that go beyond an abstract were written from knowledge of the papers and were not re-read against their full text; these include how CaMeL represents provenance and how GEPA selects candidates from a Pareto front. The *Prompting AI Well* and *Advanced Prompting* chapter references were checked against those books' tables of contents.

**Vendor features.** Statements about thinking controls, prompt caching prices and image limits describe Anthropic's documentation as read on December 25, 2026. They change often. Other vendors' features are described only in general terms. The cost models in Chapters 6 and 12 use illustrative prices, not any vendor's list prices.

**Worked examples.** The worked examples are illustrative scenarios. Their numbers show how a method plays out; they are not measurements from real deployments.

**Not done.** No prompt or technique in this book was benchmarked against a live model while writing it, and no claim about a specific commercial model's behaviour was tested.
