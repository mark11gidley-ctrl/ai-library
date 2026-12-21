# Chapter 13: End-to-end case studies


The three designs below combine the earlier chapters into complete systems. They are reference designs, not reports of specific deployments: the decisions and their reasons carry over to real projects, while the targets are examples you should replace with your own.

## 13.1 Case study: a customer support assistant

**Goal.** Answer customer questions about policies and orders in chat, resolve simple requests, and hand everything else to a human with a summary.

<figure markdown="span">
  ![Support assistant architecture: a router sends each customer message to a policy answer path, an order path or a human hand-off; writes happen only after the customer confirms them, and output checks run before the reply.](../../assets/diagrams/support-assistant-architecture.png){ loading=lazy }
  <figcaption>Diagram: Writes happen only after the customer confirms them (support assistant architecture · 3 paths, 1 confirmation step)</figcaption>
</figure>

The router sends each message down one path. Only the order path can change anything, and each change waits for the customer’s confirmation before code carries it out.

**Key decisions**

| Decision | Choice | Reason |
| --- | --- | --- |
| Architecture | Router, then a RAG answer path or a tool-using order path | Policy questions and account actions need different controls (4.2) |
| Model | Mid-tier hosted model; small model for routing and query rewriting | Best quality per dollar on the evaluation set (1.5, 10.4) |
| Knowledge | Hybrid search over help-centre articles, reranked, top 5 passages with citations | Exact product names need lexical search; meaning needs dense (3.3) |
| Live data | Read-only order lookup tool scoped to the signed-in customer | Least privilege; no cross-customer access (4.3, 11.3) |
| Actions | Refunds and address changes proposed by the model, confirmed by the customer, executed by code with an idempotency key | Writes need consent and must not repeat (4.4) |
| Escalation | Hand to a human when confidence is low, the customer asks, or two turns fail | A good hand-off beats a wrong answer |
| Cost | Cache the stable system prompt and tool definitions | Large repeated prefix (10.2) |

**Evaluation.** About 300 cases drawn from past tickets, tagged by intent, including 40 adversarial cases (injection inside order notes, requests for other customers’ data). Deterministic checks for citation format, forbidden data and correct tool use; a calibrated judge for answer correctness; retrieval recall@5 tracked separately.

**Rollout.** Shadow mode on live tickets for two weeks, then 5 percent of chats, with resolution rate, escalation rate, customer rating, cost per conversation and p95 latency compared against human-only handling.

**Pitfalls to expect.** Help articles that contradict each other (fix the content, not the prompt); answers that cite the right article but the wrong region’s policy (add region metadata and filter on it); customers pasting injected text from elsewhere (the taint gate holds refunds for confirmation).

## 13.2 Case study: document extraction at scale

**Goal.** Extract structured fields from 50,000 supplier invoices a month into the finance system, with humans reviewing only uncertain cases.

1. **Ingest:** deduplicate by file hash; convert PDFs to text and page images; keep both.
2. **Extract:** a vision-capable model with schema-constrained output (2.4): supplier, invoice number, dates, currency, line items, totals.
3. **Validate in code:** line items sum to the subtotal; tax and total reconcile; dates are plausible; the supplier exists in the vendor master; the invoice number is not already paid.
4. **Route:** invoices that pass every check go straight through; failures and first invoices from new suppliers go to a review queue with the failing check highlighted.
5. **Run overnight through a batch API** for the 50 percent discount (10.2); only urgent invoices use the real-time path.
6. **Learn:** every human correction becomes an evaluation case; when a field’s error rate stays high, add examples or consider fine-tuning a smaller model (5.6).

The central idea is that the model never decides alone whether its own output is correct. Arithmetic and business rules are checked by code, which is cheap, exact and auditable. A changed bank account on a known supplier is always routed to a human, because it is a classic fraud pattern.

## 13.3 Case study: a private meeting-notes summariser

**Goal.** Summarise meeting transcripts on employees’ laptops without sending audio or text to a third party by default.

- **On device:** speech-to-text and a 4-bit quantized small language model run locally through llama.cpp or MLX (12.4); the memory estimate (12.2) sets the model size the fleet’s oldest laptops can hold.
- **Structure:** the summary follows a fixed schema (decisions, action items with owners, open questions), validated and repaired locally (2.5).
- **Long meetings:** summarise in chunks, then summarise the summaries, keeping speaker labels.
- **Cloud fallback:** for very long or multilingual meetings, the app offers a cloud model, with the user’s explicit opt-in per meeting and a provider whose data terms the company approved (11.5).
- **Evaluation:** a set of 100 consented, anonymised transcripts with reference action items; measure action-item recall and owner accuracy per laptop class, since quantization and hardware can change results (12.3).

## 13.4 What the three have in common

1. An evaluation set existed before the first prompt was tuned.
2. Code, not the model, enforces every rule that can be written as code.
3. Every action with consequences has an approval step or a deterministic check.
4. Cost and latency were designed in through routing, caching and batching.
5. Every failure in production becomes a test.
