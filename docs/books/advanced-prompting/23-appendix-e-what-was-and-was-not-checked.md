# Appendix E: What was and was not checked


This appendix records how the book was checked, so that readers know how far to rely on each kind of statement.

**Code.** All 15 Python listings, across 14 chapters, were run with Python 3.13 using only the standard library, and every output block shows the real output of that run. After the book was assembled, every listing was extracted from the final text and run again to confirm that it still matches. The listings that would call a model use deterministic stand-ins (scripted agents, a keyword classifier, a tagged-line summariser, simulated data with fixed random seeds). They demonstrate the logic of each technique; they do not show how any real model behaves.

**Citations.** The 31 papers and vendor posts first cited in this book, and the Sclar et al. paper carried over from PAW, were opened on December 24, 2026, and their titles and identifiers confirmed. Specific figures and claims were checked against the source text for: the formatting-sensitivity result (Sclar et al.), pass^k in τ-bench, the self-correction finding (Huang et al.), and the multi-agent research system post (task descriptions, effort scaling, about 15 times the tokens of chat). For the other papers, the one-line description of each finding was written from knowledge of the paper and its abstract, not re-read against the full text. Five sources carried over from *Prompting AI Well* were not re-opened and are marked in Appendix D.

**Worked examples.** The worked examples are illustrative scenarios. Their numbers show how a method plays out; they are not measurements from real deployments.

**Vendor features.** Statements about prompt caching, structured outputs and batch pricing describe the general state of major vendors’ offerings in December 2026. No prices or exact discounts are given, because they change; check current documentation.

**Not done.** No prompt in this book was benchmarked against a live model while writing it, and no claim about a specific commercial model’s behaviour was tested.
