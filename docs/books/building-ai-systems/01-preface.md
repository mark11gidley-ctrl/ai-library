# Preface


This book teaches you to build AI systems that work in production: applications built on language models, retrieval, agents and fine-tuned models that stay accurate, safe, fast and affordable once real users arrive. It is the hands-on companion to *The AI Specialist’s Handbook*. The Handbook explains what the field is and how its parts fit together. This book shows how to build with those parts, one engineering decision at a time.

## Who it is for

It is written for software engineers moving into AI, data scientists moving into production work, and AI specialists who need to ship. You should be comfortable with Python, HTTP APIs and basic statistics. The mathematics of training is covered in the companion *Mathematics for AI* workbook, and the internals of transformers in *Large Language Models in Depth*. Governance and policy live in the safety and governance volume. Here we stay with the engineering.

## What changes when you build with models

Traditional software is deterministic: the same input gives the same output, and a unit test proves it. A model-based system is probabilistic, its behaviour depends on data you did not write, and its failures are often fluent and confident. Four habits follow from that, and every chapter returns to them.

1. **Measure before you optimise.** Build an evaluation set on day one (Chapter 6). Without it, every prompt change is a guess.
2. **Start with the simplest system that could work.** A well-prompted hosted model beats a fine-tuned one you cannot evaluate. Add retrieval, tools, agents and fine-tuning only when an evaluation shows you need them.
3. **Treat everything the model reads as untrusted.** Documents, web pages, emails and tool results can carry instructions. Design so that a manipulated model cannot do serious harm (Chapter 11).
4. **Engineer for cost and latency from the start.** Token spend and response time are product features. They are far cheaper to design in than to retrofit (Chapters 8 and 10).

## How to use the code

Every chapter includes Python you can run. The core examples use only the standard library, NumPy and Pydantic, so they run offline without API keys or a GPU. Each one ends with assertions, and all of them were executed and passed on 2026-12-19 with Python 3.13, NumPy 2.5 and Pydantic 2.13. Where a snippet calls a paid API or needs a GPU, the text says so and marks it **not run**. Those snippets follow the providers’ official documentation as of December 2026. Install the dependencies with `pip install numpy pydantic`.

## A note on dates

This field moves monthly. Principles in this book should hold for years. Named products, versions, prices and model releases are a snapshot as of December 2026, each with a link to its primary source. Check those sources before you rely on a specific number.
