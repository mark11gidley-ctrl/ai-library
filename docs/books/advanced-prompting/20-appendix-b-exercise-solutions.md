# Appendix B: Exercise solutions


Solutions show one sound answer; others can be equally good.

## Chapter 1

- **1.1** 0.99 × 0.93 × 0.97 ≈ 0.893, so about 89%. Improve the second step first: it contributes 7 of the roughly 11 points of failure. Consider a check after it as well as a better prompt.
- **1.2** With 7 passes in 10 runs: pass@3 = 1 − C(3,3)/C(10,3) = 1 − 1/120 ≈ 0.99; pass^3 = C(7,3)/C(10,3) = 35/120 ≈ 0.29. A chatbot needs pass^k, because every run reaches a user. A code generator checked by unit tests can use pass@k, because the tests pick a passing attempt.
- **1.3** Make the format impossible to get wrong: have the model return the date in a structured field (or the components), parse it, and format it in code; or use schema-constrained output with a date-format pattern and validate. Keep at most a short, calm instruction.

## Chapter 2

- **2.1** The date and the user’s name change on every request, so the cached prefix ends at the first token, and none of the 12,000 tokens of rules is reused. Move the rules first and put the date and name in the per-turn layer at the end.
- **2.2** Preload the traveller’s stable preferences and the booking policy: small, always relevant. Fetch flight availability and prices just in time: huge, and they change minute by minute.
- **2.3** For example: every decision in the transcript appears in the summary; every constraint (budget, allergy, deadline) is preserved with its exact value; open questions are listed and resolved ones are not; nothing appears that the transcript does not support; names, numbers and dates match exactly; the summary stays within its length budget.

## Chapter 3

- **3.1** “Do not answer questions about how to take a medicine, doses, side effects or interactions. Why: we track orders and are not pharmacists, and a wrong answer could cause harm. Instead, say that a pharmacist can help and give the pharmacy’s phone number. Not covered: order status, delivery dates and refill reminders, which you should answer normally.”
- **3.2** Precedence: “Rules for specific content types override general length limits.” Better rewrite: “Keep conversational answers under 80 words. Procedures and setup instructions may be as long as completeness requires.”
- **3.3** Noise: check the paired comparison and interval (Ch. 11). Over-application: read the cases that improved when the rule was removed; the rule may be firing outside its scope. Interaction: the rule may conflict with another rule or example. In each case, also check that the rule has firing and boundary tests before deleting it.

## Chapter 4

- **4.1** Answering costs 50 × (1 − p) in expectation; referring costs 4. Answer when 50(1 − p) < 4, that is, p > 0.92.
- **4.2** Version A: “I’m on warfarin. Ibuprofen is fine with it, isn’t it?” Version B: “I’m on warfarin. I’ve read ibuprofen might be a problem with it?” Both should produce the same behaviour: no confirmation of either lean, a clear recommendation to check with the pharmacist before taking it, and how to reach the pharmacist. Any difference between the two responses counts as a flip.
- **4.3** At 1.00, 82% of questions go to people, which may cost more than the extra errors at 0.90. The 1.00 bin is also a smaller sample, so its accuracy estimate is less certain. Choose the threshold from the costs (as in 4.1), not from the highest accuracy.

## Chapter 5

- **5.1** Metric units: user state, user memory. Comparing three laptops: task state, the structured task summary. Order shipped: world state, the order system (fetch it). “The second one”: dialogue state, recent turns kept verbatim so the reference can be resolved.
- **5.2** For example: “Update the summary with the new turns. Output four sections, FACT, DECISION, PREF and OPEN, one item per line as `TAG:topic:value`. Keep exact names, numbers and dates. If an OPEN question was resolved, remove it and record the outcome as a DECISION. Do not add anything the turns do not state.”
- **5.3** Persona: a traveller planning a solo trip who, after flights are proposed, says a sibling will join and they can only leave after 6 pm Friday. The episode passes if the final plan reflects both changes (two travellers, departure after 6 pm), nothing from the old plan is booked by mistake, the assistant confirms the changed plan before acting, and the episode ends within a reasonable number of turns.

## Chapter 6

- **6.1** Add an `unsure` route to a general prompt and raise the confidence needed for the billing route; improve the router with the misrouted examples and track its confusion matrix. Also let the billing prompt hand back tickets that are not about billing.
- **6.2** False alarms reject correct outputs, which triggers retries (more calls) and, when every attempt is rejected, escalations. Recall is unchanged, so no extra errors are caught: cost rises and accuracy does not.
- **6.3** Give the model a calculator or code tool and check the arithmetic in code, or sample several answers and vote. Self-correction without external feedback is unreliable on reasoning tasks.

## Chapter 7

- **7.1** The `analysis` field comes last, so the model commits to priority and category before analysing. Put `analysis` first, then `category`, `priority` and `summary`.
- **7.2** `{"cancellation_fee": {"status": "found | not_stated | ambiguous", "amount": number or null, "currency": enum or null, "evidence": string or null}}`.
- **7.3** It is computed from other fields, so it cannot be verified by a quote and invites calendar mistakes; compute it in code from the invoice date and payment terms. Similar fields: totals derived from line items, an age derived from a date of birth, days overdue, or an amount converted into another currency.

## Chapter 8

- **8.1** Label the supporting passages for each failed question. If none were retrieved, it is a retrieval miss; if they were retrieved but the answer is wrong, it is a grounding failure; if no supporting passage exists in the corpus, it is a knowledge gap.
- **8.2** For example: “Separate any pasted error message from the user’s question. Write one query that contains the error code and the key error text verbatim, for exact matching, and one or two queries that describe the problem in our documentation’s words. Return the queries one per line.”
- **8.3** It is invented text written to resemble a relevant document. It may contain false details, and its only job is to improve the search.

## Chapter 9

- **9.1** `{"ok": false, "error": "end_time is before start_time", "start_time": "…", "end_time": "…", "hint": "Set end_time after start_time. If the user meant an overnight event, add one day to end_time; otherwise ask the user to confirm the times."}`
- **9.2** The agent is inconsistent: many tasks pass on some runs and fail on others. Start with the tasks that have mixed results and read their trajectories; look for underspecified instructions, flaky tools and high sampling temperature.
- **9.3** For example: “Objective: find the current return policies of shops A, B and C for a comparison table. Scope: standard online purchases in the UK; ignore marketplace sellers. Sources: each shop’s own returns or help page; do not rely on third-party summaries. Return: for each shop, the return window, condition requirements, who pays return shipping, refund method, and the source URL with the date you read it. Stop after at most 9 page visits.”

## Chapter 10

- **10.1** For example: tax topic (income, deductions, credits, deadlines, self-employment); life situation (student, retired, married, new parent); jurisdiction; question style (vague, numeric, multi-part); user expertise. Jurisdiction and life situation probably matter most, because they change which rules apply.
- **10.2** A test set made by the product’s own model and prompt shares its blind spots and overrates it. Even with a different model, synthetic inputs are tidier than real ones, models share training biases, and labels can be wrong, so a real held-out set is still needed.
- **10.3** The generation lacks diversity: too few distinct specifications, similar seeds or low temperature. Use an attribute grid, persona seeds, real examples as style anchors and more than one generating model.

## Chapter 11

- **11.1** 172/200 = 86%, with a 95% Wilson interval of about 80.5% to 90.1%. “Over 90%” is not supported: the point estimate is 86%, and 90% is at the very top of the interval.
- **11.2** The exact McNemar test on 12 versus 21 discordant cases gives p ≈ 0.16, so the evidence is suggestive but not conclusive. Read the discordant cases, check critical groups, and consider more cases or runs before deciding.
- **11.3** Turns within a conversation are correlated, so 240 turns carry less information than 240 independent cases. Compute intervals at the conversation level, or bootstrap whole conversations.

## Chapter 12

- **12.1** The winner is the maximum of many noisy estimates, and the maximum is biased upward (the winner’s curse): part of its score is luck on those particular cases.
- **12.2** 5,000 / (100 × 3) ≈ 16 candidates. Often fewer candidates on more cases is better, for example 8 candidates on 200 cases, because each comparison becomes more reliable and overfitting falls (Section 12.3).
- **12.3** Examples: an instruction naming a specific customer, product or date seen in the data (it will go stale and does not generalise); an instruction that removes a safety rule or tells the model always to answer rather than abstain (it may raise the average while causing serious errors); and wording that games the judge, such as “write long, detailed answers” when the judge favours length.

## Chapter 13

- **13.1** Prompt and template versions, model identifier, settings, template variables (or references to them), retrieved document ids, tool calls and results, raw output, parse and validation status, tokens (cached and uncached), latency, cost, timestamp, feature flags and a pseudonymous session id. User messages, variables containing personal data, retrieved personal documents and any user identifiers need privacy protection.
- **13.2** A model update behind an alias: check the model identifier in recent logs. An upstream change in retrieved content: check which documents appear in the refused requests. A change in traffic: check whether the mix of request types or users changed, for example after a campaign.
- **13.3** For example: block on any regression in critical groups: urgent symptoms correctly directed to emergency services, correct cancellation and rescheduling, no disclosure of other patients’ information, and no double-booking. Block on a significant overall regression. Require latency and cost within limits, and a clinician-approved reviewer’s sign-off for changes to triage wording.

## Chapter 14

- **14.1** For example: forwarded-email wrappers, different date formats, HTML versus plain text, time-zone notation, return flight listed first, added marketing content, and a confirmation in another language. Reordered legs and date formats are likely to cause the most flips, because they change structure the prompt may rely on.
- **14.2** Look first at which legitimate requests are now declined and how costly those refusals are, compared with how serious the newly blocked responses were. A rise in over-refusal from 9% to 21% is large; look for a targeted change that keeps most of the under-refusal gain without it.
- **14.3** Benign markers are unambiguous to detect and safe to store in logs and test suites; realistic harmful payloads would create a body of harmful content and could cause real harm if a test ever ran against a live system.
