# Appendix B: Exercise solutions


These are model answers. Other answers can be equally good if they address the same underlying issue.

**Chapter 1**

- **1.1** Who will read the email and what is their relationship to the sender? What is the email trying to achieve? What does “better” mean here: shorter, more persuasive, more polite, clearer? What must not change (facts, commitments, the sender’s voice)?
- **1.2** Either the input is genuinely ambiguous (two labels are defensible), or the prompt leaves the boundary between labels underspecified. Server-side non-determinism can also flip borderline cases even at temperature 0. In both cases, treat the case as borderline: clarify the label definitions or add an example near the boundary, and in production route low-agreement cases to review.
- **1.3** “Use prose and simple lists rather than tables, because the output is shown in a messaging app that does not display tables.”

**Chapter 2**

- **2.1** “Write for hospital board members, who are experienced decision-makers but not clinicians. Use plain language and explain any clinical term in a few words. Keep it to one page, about 400 words, because it will be read in a meeting pack alongside many other papers.”
- **2.2** The role is present and the task is partly present. Missing: the goal (where will the taglines be used?), context (what the app does, for whom, how it differs), constraints (length, words to avoid, tone), output format, and quality bar.
- **2.3** “If the document has no invoice number, such as a receipt, set invoice\_number to null and still extract the total.”

**Chapter 3**

- **3.1** Majority-label bias: the model may over-predict positive. Rebalance with more negative (and neutral, if relevant) examples, or reduce to an even set such as two of each.
- **3.2** Add examples with longer answers to complex questions, so length varies with complexity. State explicitly that answer length should match the question’s complexity and that the examples show format only.
- **3.3** Summary: “Sales were $412,000, up 6% on last week, led by the North region.” Recommendation: “Move two sales reps from North to West this month, because West’s pipeline doubled while its closing rate fell.” Note to the model: a summary reports what happened; a recommendation proposes an action and its reason.

**Chapter 4**

- **4.1** It adds register and a medical perspective. It does not add knowledge, safety rules or scope. Replace it with the app’s purpose, audience, boundaries (general information only, no diagnosis), when to direct users to a clinician or emergency services, and the reliable sources answers must come from.
- **4.2** System prompts can be extracted, so the key can leak. Remove it from the prompt; let a tool use the key server-side, with least-privilege scope.
- **4.3** (b) product manual, (c) behavioural rules, (a) today’s date, (d) the user’s name. Stable content first; content that changes per day or per user last.

**Chapter 5**

- **5.1** The model writes fields in order. With the label first, the reasoning is generated after the decision and can only justify it. With reasoning first, the label is conditioned on the reasoning.
- **5.2** `"sentiment": {"type": "string", "enum": ["positive", "neutral", "negative", "mixed"], "description": "Overall sentiment of the review. Use mixed when the review contains both clear praise and clear complaint, such as good food but poor service."}`
- **5.3** Fix it in validation code, because the schema cannot express the rule. Reject outputs where `end_date` is before `start_date` and retry once with the error; also add the rule to the prompt and add failing examples to the test set.

**Chapter 6**

- **6.1** (a) No; it is a direct transformation. (b) Yes; it is multi-step arithmetic (or better, have the model use a calculator tool). (c) Yes; it requires comparing clauses against policy conditions.
- **6.2** Step 1: for each transcript, extract each problem mentioned, with a quote, into a structured list. Step 2: cluster the problems across all transcripts into themes and count how many interviews mention each. Step 3: write the top five themes with counts, representative quotes and a one-line description.
- **6.3** Treat 3 to 2 as low agreement and route the case to a human reviewer, showing both lines of reasoning. Do not auto-approve.

**Chapter 7**

- **7.1** The contract first, then the instructions and question. Add: “Quote the clauses you rely on, with section numbers, before your answer.”
- **7.2** “Rewrite the user’s last message as a standalone search query for our help centre, using the conversation to fill in anything it refers to. Return only the query, under 15 words.” followed by the conversation and last message in tags.
- **7.3** Prompt: state that general knowledge must not be used and why; give the exact fallback sentence to use. System: check that each answer contains at least one valid citation, and replace uncited answers with the fallback.

**Chapter 8**

- **8.1** The model will pick between them inconsistently, and you cannot tell which it should have used. Merge them into one tool, or give each a distinct purpose and say in each description when to use the other.
- **8.2** “You may read emails and write drafts freely. Before sending any email, show the user the draft and recipients and wait for approval. Never delete emails; suggest archiving instead and let the user decide. Do not forward emails to addresses the user has not written to before without asking.”
- **8.3** Have the tool return only the fields the agent needs, or a short summary with identifiers. Or add filtering parameters so the agent requests only relevant records, and paginate large results.

**Chapter 9**

- **9.1** “In api/upload.py, the /upload endpoint must: accept only PNG, JPEG and PDF files, checked by file content, not extension; reject files over 10 MB; store files outside the web root with random names; require an authenticated user. Add tests for each rule. Do not change other endpoints.”
- **9.2** It probably lacked the goal (fix the root cause) and the expected behaviour. Add: “Explain the root cause first. Do not suppress exceptions; the fix must make the operation succeed or fail with a clear error.”
- **9.3** How to install, run and test the app; the language and framework versions; the folder layout; coding conventions (formatting tool, naming, error handling); and known pitfalls or areas not to touch, such as generated files or migrations.

**Chapter 10**

- **10.1** “A warm, natural-light photograph of a small bicycle repair workshop. A mechanic in a canvas apron adjusts the gears of a green city bike on a work stand, seen from a low three-quarter angle. Tools hang on a pegboard behind. The left two-thirds of the frame is the scene; the right third is a softly blurred brick wall with empty space for a headline. 16:9, realistic, inviting, no text in the image.”
- **10.2** “Summarize this for our voice assistant. The summary will be read aloud, so use short spoken sentences, no lists, symbols or links, and write numbers as they should be said, such as ‘about two thousand’. Keep it under 60 words.”
- **10.3** Prompt: ask the model to count row by row and list positions; crop the image into sections and count each. Process: use an object-detection model for counting and treat the language model’s count as a cross-check.

**Chapter 11**

- **11.1** At least 95% of replies stay within 2 to 4 sentences; no reply promises a refund or discount (0 tolerance, rule-checked); at least 90% of replies are rated “specific to the review” by a validated rubric judge.
- **11.2** The judge has position bias for this pair. Record it as a tie or inconsistent result, not a win for either answer.
- **11.3** Not on that evidence alone. One case out of 50 is within run-to-run noise. Re-run several times, check which cases changed, look for new failures, and consider a larger test set before deciding.

**Chapter 12**

- **12.1** Strict undefined variables, such as Jinja2’s `StrictUndefined`, which raises an error instead of rendering an empty value.
- **12.2** Name, version, owner, target model and version, date, evaluation set and latest scores, known limitations, reviewer sign-off (for example, legal review date), and a changelog.
- **12.3** Run the full evaluation suite on the new model with current prompts; read the differences; remove workarounds the new model does not need and re-tune; re-evaluate, record new baselines and pin the new model version before switching production traffic.

**Chapter 13**

- **13.1** First, state that only figures in the source may be used, with the reason. Second, require a supporting quote for every number. Third, add an automated check that every number in the summary appears in the source.
- **13.2** “Here is an essay. Assess the strength of its main argument. List the two weakest points in the reasoning or evidence first, then the strongest points, then an overall verdict.”
- **13.3** “Keep the answer brief: give the conclusion in two or three sentences, followed by the key reasoning in no more than five bullet points.”

**Chapter 14**

- **14.1** The model’s adherence to that instruction is statistical, so some injections will still succeed. If the model has powerful tools, even a rare success can cause serious harm, so architectural limits are needed.
- **14.2** Require human confirmation for every purchase, showing item, price and merchant. Separate the browsing context from the purchasing capability so page content cannot trigger a purchase directly. Set spending limits and an allowlist of merchants enforced in code.
- **14.3** An injected instruction can make the model output an image or link whose URL contains private data; when the page renders it, the browser sends that data to the attacker’s server. Mitigate by allowing images and links only from approved domains, or rendering untrusted output as plain text.
