# Preface


*Prompting AI Well* taught you to write one good prompt. *Advanced Prompting* taught you to run prompts as engineered components. *Expert Prompting* explained why prompts work, how to spend compute, how to secure prompted systems and how to know whether any of it is true. This book takes all of that into the field. It asks what changes when the prompt has to answer a customer about a refund, fix a bug in someone's repository, query a company's database, grade a student's algebra, voice a character in a game, or speak through a pair of glasses while the wearer crosses a road.

The answer is: more than the technique, less than you might fear. The core moves stay the same across domains. What changes is the shape of the problem around them: who reads the output, what happens when it is wrong, how fast it must arrive, what counts as ground truth, and which rules from outside the software apply. Experienced practitioners carry a mental playbook for each domain they have worked in. This book writes those playbooks down.

**Who it is for.** Readers who have finished *Expert Prompting* or who already ship prompted systems: product engineers, applied ML engineers, technical founders, consultants who build for many clients, and domain experts (teachers, lawyers, clinicians, game designers) who work with engineering teams. You should be comfortable with Python and with the evaluation methods in *Advanced Prompting*, Chapter 11.

**What it assumes.** Everything in the first three books. References look like "PAW Ch. 6", "AP Ch. 11" and "EP Ch. 9". This book does not re-teach context engineering, pipelines, evaluation statistics, test-time compute, behaviour specifications or security architecture. It shows how each one is applied, and adjusted, in a particular domain.

**How it fits the library.** *AI Agents and Autonomous Systems* covers agent architecture in general; Chapters 4 and 13 here apply it to code agents and to assistants that act for people. *AI Hardware and Efficient On-Device AI*, with its wearables chapter, describes the devices that Chapter 11 writes prompts for. *AI Safety and Governance* covers the wider landscape behind Chapter 12. The security books in the library's Security tab go deeper on the attacks that Chapters 4, 7 and 13 defend against.

**How to read it.**

1. Part I (Chapters 1 and 2) gives a method that applies to any domain: turning requirements into a prompted system, and setting budgets for latency and cost before writing a word of prompt.
2. Part II (Chapters 3 to 12) is ten domain playbooks. Each chapter follows the same plan: what is different about the domain, the architecture that usually works, how to build the test set, the characteristic failures, a runnable listing, a worked example and exercises. Read the ones you need; they do not depend on each other.
3. Part III (Chapters 13 and 14) covers what all domains share at the end: assistants that take actions on a person's behalf, and how to pilot, launch and measure a system in front of real users.
4. Appendix A condenses every playbook to a one-page card. Appendix B gives the solutions to every exercise, Appendix C a glossary, Appendix D the sources, and Appendix E an account of exactly what was and was not checked.

**Conventions.**

- Prompts appear in `text` code blocks; template variables look like `{{order}}`.
- Code is Python 3.10 or later and uses only the standard library (Chapter 5 uses the built-in `sqlite3` module). Listings that would call a model use deterministic stand-ins, so that you can run them offline and see the logic work. Every listing was run while writing this book, and the outputs shown are the real outputs.
- Citations link to original papers, court decisions, standards and official documentation. Where advice comes from practice rather than published evidence, the text says so.
- Vendor features and laws change. Statements about them are current as of December 2026. Check current documentation, and in regulated domains a qualified professional, before relying on a detail.
- Worked examples are illustrative scenarios built to show a method step by step. Their numbers are not measurements from real deployments unless a source is cited.
- Nothing in Chapter 12 is legal, medical or financial advice. It describes how to build systems in those domains, not how to practise them.

**One idea to carry through the book.** A prompted system is judged by the people it serves, in their setting, by their standards. Start from the domain, not from the model: learn what "good" means there, write it down as test cases, and let the prompt follow.
