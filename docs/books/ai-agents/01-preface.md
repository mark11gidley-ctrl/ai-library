# Preface


An AI agent is a system that pursues a goal by repeatedly deciding what to do, acting on the world through tools, and adjusting to what it observes. This book teaches you to design, build, evaluate and govern such systems to a professional standard.

**Who it is for.** Engineers, researchers and technical leads who already understand machine learning and large language models at the level of the companion volumes, and who now need to build systems that act rather than only answer. Product managers and security reviewers will find Chapters 1, 9, 11 and 12 readable on their own.

**How it fits the library.** *The AI Specialist’s Handbook* gives the broad map of the field. *Large Language Models in Depth* explains the models that power most modern agents. *Building AI Systems* covers production engineering in general, including a single chapter on tool use and agents. *AI Safety and Governance* treats risk at the level of society and policy. This book goes deep on one thing those volumes only touch: the agent itself, from the control loop up to fleets of cooperating agents operating for hours with real permissions.

**How to read it.** Part I (Chapters 1 and 2) gives the concepts every later chapter assumes. Part II (Chapters 3 to 7) covers the capabilities an agent is built from: tools, memory, retrieval, computer use and code. Part III (Chapters 8 to 10) covers systems: multiple agents, long tasks and evaluation. Part IV (Chapters 11 to 14) covers security, deployment, embodiment and the research frontier. Appendix A collects the design patterns in one catalogue for quick reference.

**Conventions.**

- Code is Python 3.10 or later and uses only the standard library unless stated. Every listing marked *tested* was run as printed. Listings use a scripted stand-in for the model so that you can run them without an API key; swapping in a real model client is a one-function change.
- Citations link to the original paper (usually its arXiv page) or to official documentation. Where a claim rests on a vendor announcement or a blog post rather than peer-reviewed work, the text says so.
- Benchmark scores move every few months. The book reports scores only to illustrate a trend and dates each one. Always check the live leaderboard before relying on a number.
- Statements about the state of the field are current as of December 2026. Chapter 14 marks clearly which developments are established and which are still emerging.

**A note on terms.** The field uses “agent”, “agentic system” and “autonomous system” loosely. This book uses *agent* for any system in which a model chooses its own next action in a loop, *workflow* for a system in which the sequence of steps is fixed in code, and *autonomous system* for an agent that runs for extended periods without a human approving each step. Chapter 1 makes these distinctions precise.
