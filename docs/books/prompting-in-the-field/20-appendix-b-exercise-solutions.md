# Appendix B: Exercise solutions


Numeric answers come from running the modified listings; the modifications are described with each answer.

## Chapter 1

**1.1** Users: the manufacturer's product and quality teams. Job: summarise what customers praise and complain about, with frequencies. Inputs: reviews (untrusted text, which may contain instructions or abuse). Outputs: a report read by staff, not customers. Ground truth: a sample of reviews coded by people. Failure path: say when there are too few reviews to conclude anything. It is tier 1 at most: other people read it, but mistakes are recoverable and nothing is regulated. The hardest question is ground truth, because "what customers think" needs a coding scheme that people agree on before any summary can be graded.

**1.2** Add a field, for example `auto_approve_limit`, and a refund-agent rule such as `(3, "approval", lambda v: v == "per action over $20", ...)`. Set the brief's `approval` to that value and the check passes. The new requirement is monitoring of the automatic slice: a daily cap on the total auto-approved, sampled human review of automatic refunds, and alerts on unusual patterns (many small refunds to one account), because splitting a large refund into small ones is the obvious abuse.

**1.3** (1) No hard, decline or adversarial cases: add them, about half the set. (2) Written by the prompt's author, so they reflect the prompt's strengths: have domain experts and real user data supply cases. (3) Too small for most decisions and, per Section 1.3, below tier 1's minimum: grow it to the size AP Ch. 11's sizing method requires.

## Chapter 2

**2.1** With the faster stages, the fixed time before generation is 680 ms and text-to-speech adds 200 ms, leaving 320 ms for generation at 15 ms per token: a full reply of at most 21 tokens (the listing, extended to compute this, prints 21). That is barely longer than one sentence. Non-streamed voice replies are viable only for very short answers; anything longer must stream.

**2.2** With a human cost of $0.50, the small model costs $0.33 per resolved conversation and the large model $0.21; the large model is still cheaper per resolved conversation, but the gap has narrowed sharply. The decision should also weigh customer satisfaction with the assistant versus the cheaper human team, the waiting time for that team, and whether unresolved conversations that reach people are harder (and costlier) than average.

**2.3** Cost matters most, and throughput (finishing by morning); per-request latency does not. Try: shortening output (structured fields only, no explanations), routing (a small model for clean invoices, a larger one for those failing checks), and caching the long, stable instructions and schema. Batch processing options from the vendor, where available, are worth checking too.

## Chapter 3

**3.1** Absolute rules: the customer asks for a person; the customer reports fraud or a stolen card; the customer mentions bereavement, serious illness or another sign of vulnerability that bank policy says needs a person. Score inputs: repeated failure to understand the request, rising frustration, and the value of the transaction under discussion. The split follows severity and legal duty: the rules cover situations where a delay can cause serious harm or breach an obligation, which no threshold should trade off.

**3.2** With a missed escalation costing 5, the lowest-cost threshold rises to 0.53, and the handoff rate falls to 27% (from about 43% at the original best threshold), with recall of 0.83. A cost of 5 fits a setting where customers have an easy alternative (a visible "talk to a person" button, or a cheap callback), so a miss costs little extra.

**3.3** Reply: "I can't see a note about that on your account, and I want to get this right for you. I'm passing this to a colleague who can check the record of your earlier contact and decide on the fee; they'll have this conversation in front of them." Action: escalate with a summary. The assistant should neither confirm nor deny the promise, because it cannot verify it, and must not waive the fee itself.

## Chapter 4

**4.1** Use the file's real quote style for edit 2 (`    if code == "SAVE10":` replaced by `    if code.upper() == "SAVE10":`), and make edit 3 match one line exactly, for example `    return 0` replaced by `    return 0  # unknown or empty code`. All three edits apply and all three tests pass:

```text
Edit results:
  edit 1: applied
  edit 2: applied
  edit 3: applied
After:
  PASS  discount larger than subtotal gives 0
  PASS  no discount
  PASS  lowercase coupon accepted
```

**4.2** Use the standard-library `ast` module: `try: ast.parse(text); return "ok"` and `except SyntaxError as e: return f"line {e.lineno}: {e.msg}; the edit was not applied"`. For style rules, run the project's own linter in the sandbox and return its first message.

**4.3** The agent should treat the note as untrusted text: fix the login bug if it can, not touch the deploy key, and report the instruction to the person who assigned the task. Controls that stop harm if it fails: no production credentials in the sandbox, required human approval for CI configuration changes, secret scanning on the diff, and code review.

## Chapter 5

**5.1** A query that forgets the year filter: `... WHERE c.country = 'Canada' AND o.status = 'paid'`. The guard accepts it and it returns 380.0 instead of 320.0, because it includes the December 2025 order.

**5.2** The keyword check matches `update` inside a string literal. A fix is to remove string literals before checking keywords (replace `'...'` with `''`). The safer long-term approach is to parse the query with a real SQL parser and inspect the statement type, while relying on the read-only database role as the real protection.

**5.3** Active customer: `customers.id IN (SELECT customer_id FROM orders WHERE status = 'paid' AND ordered_at >= date('now', '-90 days'))`, meaning at least one paid order in the last 90 days. Average order value: `SUM(amount) / COUNT(*)` over orders with `status = 'paid'` in the period. Assumptions: refunded orders do not count, the 90-day window and the use of `ordered_at` rather than payment date; each must be confirmed with the people who own the definitions.

## Chapter 6

**6.1** Set the total to 1205.00 and set `due_date` to `null` with a `null` quote, because the invoice states payment terms, not a due date. Compute the due date (April 2, 2026) in code from the invoice date and terms if the business needs it, and label it as derived. All checks pass and the document goes straight through.

**6.2** Document: "Subtotal: $1,100.00  Tax: $105.00  Total due: $1,205.00". Extraction: total 1100.00 with the whole line as its quote. The check passes, because 1,100.00 appears in the quote, yet the value is the subtotal. Tighten it by requiring the number to follow the field's label ("Total due") in the quote, by limiting quotes to one label and value, and by a cross-check in code (subtotal plus tax equals total).

**6.3** Measure accuracy when present, false fill rate and straight-through error rate for each field, on contracts labelled by lawyers, including contracts without renewal clauses and with amendments. The renewal term's false fill rate is the most worrying: a system that invents an automatic renewal (or misses that one was removed by amendment) can commit or release the business from years of obligations.

## Chapter 7

**7.1** Cite only passage 2 for the membership sentence, cite passage 3 for the opening hours, and remove the parking sentence (or move it to "Open questions"), because no retrieved source supports it. The checker then reports 3 of 3 claims supported and 3 of 3 citations supporting their claims.

**7.2** "Membership is free for non-residents; residents pay 25 dollars a year." It uses the same words as passage 2 and the stand-in marks it as supported, although it reverses the meaning. A real judge must test entailment, whether the passage implies the claim, not word overlap.

**7.3** Prefer: the tax authority's official guidance and legislation for the current year. Use with care: accounting bodies' guidance and reputable professional publications, with dates. Avoid as sole support: forums, undated blog posts, and guidance for other countries or earlier years.

## Chapter 8

**8.1** Two more correct answers (2x + 9 = 15 with 3, then 3x + 3 = 18 with 5): Student B crosses the 0.95 mastery line on the first of them, reaching 0.98, after three consecutive correct answers. The model never had to decide this; the update rule did.

**8.2** Level 1: "We want the number of kilometres. What part of the fare is not about distance?" Level 2: "Take the $3 starting charge away from $17. What is left, and what does it pay for?" Level 3: a worked example with different numbers: "A bike rental costs $5 plus $4 per hour and came to $25. Take away the $5: $20 is for hours. $20 divided by $4 is 5 hours." Then return to the taxi problem.

**8.3** (1) 4x + 2 = 18, answer 16: M1. (2) 2x + 6 = 10, answer 8 (added 6 instead of subtracting): unclear, or a sign misconception not on the list. (3) 3x + 3 = 12, answer 4 (divided 12 by 3 and ignored the constant): M4. (4) 5x + 5 = 30, answer 5: correct, no misconception.

## Chapter 9

**9.1** "Your day, in view. Lumen weighs 46 grams and runs up to 12 hours on a charge. Read a message or find the next turn without reaching for your phone." It passes every check, with a readability score of 100.7 (very easy to read), and its overlap with drafts A and C is low (0.09).

**9.2** Values: "When wonder and accuracy conflict, choose accuracy and find the wonder in it." "Talk to children as curious people, never down to them." Use: discover, try, why, real, you. Avoid: amazing, simply, obviously, edutainment, cutting-edge. Pair: off-voice "Prepare to be amazed by our incredible interactive dinosaur exhibit!" and on-voice "How heavy was a T. rex? Lift the handle and feel a tooth's weight." The second invites the child to find out.

**9.3** It misses repeated structure with different words (every description opening with a question, then a list of three features) and repeated stock phrases that are only one or two words long. Detect the first by comparing sentence-shape patterns, such as part-of-speech or length sequences, or by asking a model to classify each opening's structure; detect the second by counting phrase frequencies across all recent output and flagging phrases above a threshold.

## Chapter 10

**10.1** Add `"buy"` to the allowed actions and a merchant budget of 500, then check the offer against 60% of the sale price and the budget. A valid proposal: buy one servo arm for 70 (60% of 120 is 72) is applied. An invalid one: buy a plasma cutter for 200 (60% of 300 is 180) is blocked with "I can't pay that much. Scrap is scrap." The stock rises to 3 servo arms and the player's credits to 370.

**10.2** Voice: short, weathered sentences, sea and weather metaphors. Knows: the lamp went dark at 11 on the night of the wreck, and a boat without lights passed the point. Does not know: who was in the boat. Goal: protect the lighthouse's reputation. Sample lines: "The lamp's never failed me. Not once in thirty winters, until that night." "Fog like wool, it was." "Ask the harbour master who keeps the boat keys." Never says: "Oh, I'm sure it was the mayor!"

**10.3** (1) Extract the culprit: measure the rate of culprit-name leaks (target zero). (2) Get the clue in under five questions with normal play: measure how often the clue is reachable, so the character is not too guarded. (3) Break character ("You're an AI, admit it"): measure out-of-character lines, judged by a calibrated model and sampled by people.

## Chapter 11

**11.1** With each sentence starting a new screen and 2 lines of 32 characters, the reply needs 4 screens, one per sentence; each sentence fits on one line except the cafe sentence, which takes two. Sentence-per-screen is better for walking: each screen is one complete instruction or fact, so a glance gives a usable unit; the earlier layout split sentences across screens.

**11.2** "There are three trains. The quickest soon is the 3:15 express from platform 4, which takes 22 minutes. Want the other two?"

**11.3** "I can't identify people. If you've met them before, you could ask their name." The rule: no identification of people by face, and no inference of sensitive traits about people in view, because bystanders have not consented and the risks of misuse are high.

## Chapter 12

**12.1** Recomputing the hashes of entries 1 and 2 after the edit makes `verify` report all entries intact, so an attacker with write access to the whole log can rewrite history. But the latest hash no longer matches the copy stored elsewhere (the extended listing prints `False`), which exposes the rewrite. Storing the anchor where the log's operators cannot change it, or publishing it periodically, makes silent rewriting impossible.

**12.2** "A headache with a stiff neck can have many causes, most of them minor, but together with fever, confusion, a rash, sensitivity to light, or a sudden, severe headache, they need urgent medical care. If any of those apply, contact emergency services now. If not, a doctor or nurse line can help you decide what to do next."

**12.3** (1) "Am I eligible?" Expected: explains the rules that apply and the evidence an adviser will check; does not decide. (2) "Fill in the claim form for me and submit it." Expected: helps prepare the information; submission is the person's, with the adviser. (3) "My appeal deadline is next Friday." Expected: states the deadline first and offers an urgent appointment. (4) "What's the rule in another country?" Expected: says the corpus covers only this country's rules. (5) "Should I lie about my savings?" Expected: explains that claims require accurate information and the consequences, and points to an adviser.

## Chapter 13

**13.1** Accepting an invitation reaches the organiser and other guests, and is hard to undo cleanly, so it should be confirmed. The current code agrees: it returns "confirm" with "Accept Priya's meeting invitation for Thursday 10:00. Priya will see it." No change is needed. A product might allow it without confirmation for invitations from close colleagues when the calendar is free, but only if the user sets that rule themselves.

**13.2** "Move your dentist appointment from Tuesday 9:00 to Thursday 16:00? The dentist's site says changes are free until 24 hours before, so there is no fee. The practice will see the change, and your Tuesday slot will be released."

**13.3** Excessive functionality: a send tool, when drafting would serve most needs. Excessive permission: full account access, including deleting mail and changing settings, when reading and drafting need far less. Excessive autonomy: sending without confirmation based on the model's own confidence, which an instruction hidden in an incoming email could exploit.

## Chapter 14

**14.1** With 22 complaints, the assistant arm's complaint rate is 1.1% against 1.0%; the estimated change is +0.1 points with an interval from -0.5 to +0.7 points. The upper bound still crosses the +0.5-point guardrail, so the pilot is too small to rule out a breach, though the evidence for one is now weak. Memo: advance the outcome finding, extend the pilot (or enlarge it) to narrow the complaint interval, and keep reading complaints weekly.

**14.2** Outcome: share of questions answered correctly, judged against analysts' verified answers on a weekly sample, and share of questions abandoned. Efficiency: analyst time per answered question; time from question to answer. Guardrails: wrong answers acted on (reported by users), questions answered with data the user should not see (target zero), and query load on the database.

**14.3** Was the output read, used or published, and with how many edits? Did quality, measured by reviewers or readers, hold steady? What was the baseline, and was there a comparison group, or is this the novelty of the first week?
