# Chapter 6: Document extraction and review


A great deal of valuable work consists of reading documents and writing down what they say: the total and due date on an invoice, the renewal terms in a contract, the policy number on a claim form, the dosage on a discharge letter. Language models read such documents well, which makes extraction one of the highest-value uses of prompting. It is also one of the easiest to get subtly wrong, because an extracted value looks equally confident whether it was read or invented. This chapter covers schema design, evidence quotes, verification in code, routing to human review, and measurement field by field.

## 6.1 What is different about extraction

- **The output feeds a program.** Extracted values go into databases, payments and decisions, usually without a person reading the document again.
- **Every field has a true value.** Unlike open-ended writing, extraction has ground truth: the document says what it says. That makes rigorous testing possible.
- **Absence is an answer.** Many documents lack some fields. A system that fills every field will invent the missing ones.
- **Documents are messy.** Scans, tables, footnotes, handwriting, multiple languages and several versions of the same contract. EP Ch. 8 covers the visual side; this chapter assumes the text is available.

## 6.2 Design the schema for the decision

Define fields for what the downstream decision needs, not for everything the document contains. For each field, specify:

| Property | Example |
| --- | --- |
| Name and meaning | `due_date`: the date by which payment must be received |
| Type and normal form | ISO date, `YYYY-MM-DD` |
| Required or optional | Optional: some invoices state terms instead |
| What to do when absent | `null`, never a guess |
| What to do when ambiguous | `null` plus a note, and route to review |
| Derived or literal | Literal: copy the stated date; do not compute it from payment terms |

The last row prevents a common silent error. If the invoice says "net 30" and the model computes a due date, the value is derived, not extracted, and the computation belongs in code where it can be tested. Use structured output features where available (PAW Ch. 5, AP Ch. 7), so that the response always parses.

## 6.3 Require evidence for every value

Ask for each value with the exact text that supports it:

```text
For each field, return {"value": ..., "quote": "..."} where quote is copied
exactly from the document, character for character, and contains the value.
If the document does not state the field, return {"value": null, "quote": null}.
Do not compute or infer values that the document does not state.
```

Quotes do two jobs. They make review fast, because a reviewer can check a value against its quote without searching the document. And they make automatic verification possible, because code can check that the quote really appears in the document and really contains the value. Some vendors provide this as a feature: Anthropic's citations feature returns the cited text with its location in the document (character ranges for plain text, page numbers for PDFs), and states that the `cited_text` field does not count toward output tokens ([Anthropic: Citations](https://platform.claude.com/docs/en/build-with-claude/citations)). Whether you use a feature or a prompt, verify the quotes in code.

## 6.4 Verify in code, route the rest

The listing checks an extraction: the quote must appear in the document, the value must match the quote after normalisation, and required fields must be present. Any failure sends the document to a person.

```python
import re
from datetime import datetime

doc = """INVOICE  No. INV-2026-0412
Northwind Supplies Ltd, 14 Harbour Road
Invoice date: March 3, 2026
Bill to: Contoso Clinic
Total due: $1,205.00
Payment terms: net 30"""

# Stand-in for a model's extraction: value plus supporting quote per field.
extraction = {
    "invoice_number": {"value": "INV-2026-0412", "quote": "No. INV-2026-0412"},
    "vendor":         {"value": "Northwind Supplies Ltd", "quote": "Northwind Supplies Ltd"},
    "invoice_date":   {"value": "2026-03-03", "quote": "Invoice date: March 3, 2026"},
    "total":          {"value": 1250.00, "quote": "Total due: $1,205.00"},
    "due_date":       {"value": "2026-04-02", "quote": "Payment due: April 2, 2026"},
    "po_number":      {"value": None, "quote": None},
}
REQUIRED = {"invoice_number", "vendor", "invoice_date", "total"}

def norm(s):
    return " ".join(s.split())

def value_matches(field, value, quote):
    if field == "total":
        nums = [float(n.replace(",", "")) for n in re.findall(r"\d[\d,]*\.\d{2}", quote)]
        return value in nums
    if field.endswith("date"):
        for fmt in ("%B %d, %Y", "%d/%m/%Y", "%Y-%m-%d"):
            for m in re.finditer(r"[A-Z][a-z]+ \d{1,2}, \d{4}|\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}", quote):
                try:
                    if datetime.strptime(m.group(), fmt).strftime("%Y-%m-%d") == value:
                        return True
                except ValueError:
                    pass
        return False
    return str(value) in quote

problems = []
for field, item in extraction.items():
    v, q = item["value"], item["quote"]
    if v is None:
        if field in REQUIRED:
            problems.append(f"{field}: required but missing")
        continue
    if q is None or norm(q) not in norm(doc):
        problems.append(f"{field}: quote not found in document")
    elif not value_matches(field, v, q):
        problems.append(f"{field}: value {v!r} does not match its quote {q!r}")

print("Checks:", "all passed" if not problems else f"{len(problems)} problems")
for p in problems:
    print("  -", p)
print("Route:", "human review" if problems else "straight through")
```

Output:

```text
Checks: 2 problems
  - total: value 1250.0 does not match its quote 'Total due: $1,205.00'
  - due_date: quote not found in document
Route: human review
```

Both errors are of the kind that would slip past a glance. The total has two digits transposed, and the quote exposes it. The due date was computed from "net 30" (correctly, as it happens) and then given a quote that does not exist in the document, which is exactly what Section 6.2 forbids. The missing purchase order number is correctly `null` and raises no problem, because the field is optional. A reviewer who receives this document sees two flagged fields with their quotes, not a whole invoice to re-read.

## 6.5 Measure field by field

Overall "accuracy" hides what matters. Measure each field separately on a labelled set, and report three numbers per field:

- **Accuracy when present**: of documents that state the field, how often the extracted value is right.
- **False fill rate**: of documents that do not state the field, how often the system invents a value. This is often the most dangerous number.
- **Straight-through rate and its error rate**: the share of documents that pass all checks without review, and how many errors slip through among those. This pair tells the business how much work is saved and at what risk.

Set review thresholds per field by the cost of an error. A wrong vendor name is a nuisance; a wrong bank account number is fraud risk, and changes to payment details should always go to a person whatever the checks say.

## 6.6 Long and many documents

Contracts run to hundreds of pages, and a field may be defined in one clause and modified in an amendment. Practical patterns:

- **Locate, then extract.** First find the sections relevant to each field (retrieval or a cheap model pass), then extract from those sections with the full schema.
- **Watch for overrides.** Ask explicitly for amendments, schedules and "notwithstanding" clauses that change a field, and report all candidate values with their locations when they conflict.
- **Keep document identity.** When processing a bundle, require the document name or page with every quote, so that values from one contract do not leak into another's record.

## Worked example: a clinic's referral letters

A clinic receives referral letters from doctors and wants the patient's name, date of birth, referring doctor, reason for referral and urgency entered into its booking system.

- **Stakes.** Errors affect patient care and privacy; the tier is 2 at least (Chapter 1), and the booking staff stay in the loop.
- **Schema.** Urgency has three allowed values with written definitions from the clinic's lead nurse. "Reason for referral" is a short literal quote, not a summary, because summaries of clinical text can change meaning.
- **Verification.** Quotes must appear in the letter; the date of birth must parse and be in the past; the patient name must match the name on the clinic's records for that date of birth, or the letter goes to review.
- **Measurement.** On 300 labelled letters (illustrative), urgency has the lowest accuracy when present, because doctors express it in many ways. The clinic decides that any letter extracted as "routine" but containing words from a list of urgent terms goes to the nurse.
- **Outcome.** Staff review flagged letters only, with the quote shown beside each field.

The pattern is general: quotes plus code checks turn a model's confident output into a reviewable, measurable process, and the cost of each field's errors sets how much review it gets.

## Exercises

**6.1** Fix the extraction in the listing so that all checks pass, keeping to the rules in Section 6.2. What should `due_date` be?

**6.2** The check for the total accepts any amount in the quote. Write a document and extraction where this check passes but the extracted total is still wrong. How would you tighten the check?

**6.3** Design the measurement for a contract extraction system with fields for party names, start date, renewal term and termination notice period. Which field's false fill rate worries you most, and why?
