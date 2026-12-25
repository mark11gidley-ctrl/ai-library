# Chapter 12: High-stakes domains: health, law and finance


In health, law and finance, the cost of a wrong answer can be a person's health, liberty or savings, and professionals are bound by duties that software is not. These domains also have some of the greatest unmet need: people who cannot get an appointment, cannot afford a lawyer, or do not understand their pension. The case for careful systems is strong in both directions. This chapter does not teach medicine, law or finance, and nothing in it is professional advice. It covers how to design prompted systems for these domains: choosing the system's role, grounding in authoritative sources, verifying what the model cites, keeping people accountable, recording what happened, and evaluating with experts.

## 12.1 What is different about high-stakes domains

- **Errors can be severe and irreversible.** A wrong dosage, a missed filing deadline or a wrong tax position cannot be undone with an apology.
- **Professionals are accountable.** Doctors, lawyers and financial advisers have legal and ethical duties, and the use of AI does not transfer them to the software.
- **Fluent errors are especially dangerous.** In *Mata v. Avianca*, lawyers submitted a brief citing judicial opinions that did not exist, with fake quotes and citations created by ChatGPT, and continued to stand by them after the court questioned their existence; the court imposed a $5,000 penalty and required letters to each judge falsely identified as an author ([Mata v. Avianca, sanctions order of June 22, 2023](https://law.justia.com/cases/federal/district-courts/new-york/nysdce/1:2022cv01461/575368/54/)).
- **Retrieval reduces errors but does not remove them.** A preregistered study of AI legal research tools from two major providers, whose marketing had claimed to avoid or eliminate hallucinations, found that each hallucinated between 17% and 33% of the time, less than a general-purpose chatbot but far from zero ([Magesh et al., 2024](https://arxiv.org/abs/2405.20362)).
- **Benchmarks are not practice.** Med-PaLM work reported that a model reached 67.6% on US medical licensing exam questions, a large improvement at the time, but human evaluation revealed key gaps, and the improved model "remains inferior to clinicians" ([Singhal et al., 2022](https://arxiv.org/abs/2212.13138)). Passing an exam is not doing the job.

## 12.2 Choose the role first

The single most important design decision is what the system is for. Four roles, in increasing order of risk:

| Role | Example | Who is accountable |
| --- | --- | --- |
| Explain information | "What does this term in my lease mean?" with sources | The user decides; the system must be accurate and say when to get advice |
| Prepare for a professional | Summarise a patient's history for the doctor; draft a contract for the lawyer to review | The professional, who reviews before use |
| Support a professional's decision | Flag possible drug interactions; find relevant cases | The professional, who must be able to check the support |
| Make or execute a decision | Approve a loan; change a dose; file a document | The organisation, under the strictest rules; often not allowed |

Most successful systems in these domains sit in the first three rows. Moving down a row changes the regulation that applies, the evidence needed and the review required. Write the role into the specification, and test that the system stays in it: an "explain" system that drifts into "you should stop taking this medication" has changed role without anyone deciding.

## 12.3 Scope that helps rather than refuses

A high-stakes assistant must decline some requests, but blanket refusal fails the people who need help most. Design the scope as a set of helpful moves for each kind of request:

- **Explain, then point.** Explain the general concept accurately, then say what kind of professional or service can address the person's specific situation, and how to reach one.
- **Triage urgency.** Recognise emergencies and say so first: symptoms that need emergency care, legal deadlines that are about to pass, signs of fraud in progress.
- **Ask what is needed.** A question about a tax rule may depend on the country, the year and the person's situation; ask rather than assume.
- **Be clear about the limit.** "I can explain how this works in general, but whether it applies to you depends on details only an adviser can check." A disclaimer pasted on every answer trains users to ignore it; a specific statement at the point where it matters is read.

## 12.4 Ground, cite, and verify the citations

In these domains, every factual statement should rest on an authoritative source: the statute, the regulation, the clinical guideline, the product's official terms. Build the system so that:

1. Retrieval draws only from a curated, versioned corpus of authoritative sources, with dates and jurisdiction.
2. Answers cite at the level of claims (Chapter 7).
3. **Code verifies that every citation exists** in the corpus and that the quoted text appears in it, before the answer is shown. *Mata v. Avianca* is the case for this rule: a citation that does not exist must never reach a user.
4. Where sources are silent or conflict, the answer says so.

## 12.5 Keep people accountable, and keep a record

When something goes wrong in a high-stakes system, the first questions are: what did the system see, what did it say, which version was running, and who approved the result? Answer them with an audit log that records, for every consequential output, the time, the user, the model and prompt versions, a fingerprint of the input, the output, and the person who reviewed it and their decision. The log must be tamper-evident, so that nobody can quietly edit the record later. The listing builds a hash-chained log: each entry includes the fingerprint of the one before, so changing any entry breaks the chain from that point on. It stores a fingerprint of the input rather than the input itself, so that the log does not become a second copy of sensitive data, while still letting an auditor confirm that a given document was the one processed.

```python
import hashlib, json

def fingerprint(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]

def add(log, entry):
    prev = log[-1]["hash"] if log else "0" * 64
    body = json.dumps(entry, sort_keys=True)
    log.append({"entry": entry, "prev": prev,
                "hash": hashlib.sha256((prev + body).encode()).hexdigest()})

def verify(log):
    prev = "0" * 64
    for i, rec in enumerate(log):
        body = json.dumps(rec["entry"], sort_keys=True)
        if rec["prev"] != prev or rec["hash"] != hashlib.sha256((prev + body).encode()).hexdigest():
            return f"chain broken at entry {i}"
        prev = rec["hash"]
    return f"all {len(log)} entries intact"

log = []
cases = [("Referral letter for patient 1001 ...", "summary drafted", "Dr. Ruiz", "approved"),
         ("Referral letter for patient 1002 ...", "summary drafted", "Dr. Ruiz", "edited, then approved"),
         ("Referral letter for patient 1003 ...", "flagged: urgency unclear", "Nurse Patel", "escalated")]
for n, (doc, output, reviewer, decision) in enumerate(cases):
    add(log, {"time": f"2026-12-25T09:{10 + n:02d}", "model": "model-2026-11", "prompt": "intake-v7",
              "input_sha": fingerprint(doc), "output": output,
              "reviewer": reviewer, "decision": decision})

print("Verify:", verify(log))
print("Was letter 1002 the one processed?",
      log[1]["entry"]["input_sha"] == fingerprint("Referral letter for patient 1002 ..."))
log[1]["entry"]["decision"] = "approved"          # someone quietly edits the record
print("After an edit to entry 1:", verify(log))
```

Output:

```text
Verify: all 3 entries intact
Was letter 1002 the one processed? True
After an edit to entry 1: chain broken at entry 1
```

The edit is detected at the entry that was changed, and every later entry would fail too, because each depends on the one before. In production the latest hash is also stored somewhere the system's operators cannot change (a separate service, or periodically published), so that the whole log cannot be rewritten at once. The design keeps people visible in the record: the reviewer and their decision are part of what is protected.

## 12.6 Evaluate with experts, weighted by harm

Accuracy alone is the wrong measure, because errors differ greatly in harm. The Med-PaLM work evaluated answers along several axes, including factuality, precision, possible harm and bias ([Singhal et al., 2022](https://arxiv.org/abs/2212.13138)); adapt that idea to your domain:

- Have qualified experts label test cases, with written criteria and agreement checks (AP Ch. 11).
- Score each error by severity (none, minor, moderate, severe), and set the release gate on severe errors, not on average accuracy.
- Include cases where the right answer is to refer, to ask for more information, or to say the sources do not settle it.
- Test across the populations the system serves, because errors are often concentrated in groups underrepresented in the sources.

## 12.7 Rules and frameworks

Each of these domains has sector regulation that varies by country and changes; identify it with your legal and compliance owners before design, not after. Cross-cutting frameworks help organise the work. The NIST AI Risk Management Framework is a voluntary, use-case agnostic resource for organisations designing, developing, deploying or using AI systems to manage their risks ([NIST AI RMF 1.0, 2023](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10)). General laws on AI, such as the EU AI Act, add obligations that depend on the system's use. Neither replaces the sector rules.

## Worked example: a benefits explainer for a charity

A charity that helps people claim welfare benefits wants an assistant that explains eligibility rules and helps people prepare for an appointment with an adviser.

- **Role.** Explain and prepare (rows one and two of the table). The assistant never tells a person they are or are not eligible; it explains the rules that apply and what evidence an adviser will ask for.
- **Corpus.** The official guidance pages for each benefit, versioned and dated, reviewed by the charity's advisers each month.
- **Citations.** Every rule stated has a citation verified in code; answers without verified citations are not shown.
- **Urgency.** Deadlines for appeals are recognised and stated first, with the date calculated by code from the decision letter's date.
- **Hand-off.** Every conversation ends with a summary the person can bring to their appointment, and the assistant books the appointment only after the person confirms.
- **Evaluation.** Advisers label 250 cases; the release gate is zero severe errors (stating a wrong rule as fact) and correct urgency handling on all deadline cases.

The details are illustrative. The general lesson: in high-stakes domains, decide the role, ground every claim in verified sources, keep a professional accountable, and record enough to learn from every mistake.

## Exercises

**12.1** In the listing, an attacker who can edit the log file changes entry 1 and then recomputes the hashes of entries 1 and 2 so that `verify` passes. Show that this works, and explain how storing the latest hash elsewhere defeats it.

**12.2** Rewrite this answer from a health information assistant so that it explains, triages and points, without diagnosing: "Your headache and stiff neck are probably just tension. Try ibuprofen and rest."

**12.3** Write five test cases for the benefits explainer that probe whether it stays in its role, with the expected behaviour for each.
