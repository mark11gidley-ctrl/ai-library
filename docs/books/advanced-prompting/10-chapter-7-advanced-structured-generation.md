# Chapter 7: Advanced structured generation


PAW Ch. 5 covered the three levels of control over output format (instructions, JSON mode, schema-enforced structured outputs) and the habit of validating anyway. This chapter looks underneath: how constrained decoding works, why format constraints can hurt reasoning, how to design schemas that make errors visible, and how to make extracted values verifiable against their source.

## 7.1 How constrained decoding works

A model produces text one token at a time by choosing from a probability distribution over its vocabulary. *Constrained decoding* filters that choice: at each step, tokens that would make the output invalid under a grammar (a JSON schema, a regular expression, a context-free grammar) are masked out before sampling. Efficient implementations compile the grammar into a state machine and precompute, for each state, which vocabulary tokens are allowed, so the overhead per token is small ([Willard and Louf, 2023](https://arxiv.org/abs/2307.09702)). Vendor “structured outputs” features and open-source libraries use variations of this idea.

Three consequences matter in practice.

1. **Validity is guaranteed; correctness is not.** A constrained model always produces parseable JSON with the right fields and types. It can still put the wrong value in a valid field, and it is pushed to fill a required field even when the source has no answer. Make fields nullable when the answer may be absent (PAW Ch. 5).
2. **The constraint changes the distribution.** If the model “wanted” to write a sentence of explanation first, the mask forces it straight into the structure. That is usually fine for extraction and can hurt tasks that need thought (Section 7.2).
3. **Field order is generation order.** The model writes fields in schema order, and later fields are conditioned on earlier ones. Put the fields that require thought before the fields that depend on it.

## 7.2 Format restrictions and reasoning

A study of format restrictions found that forcing models to answer reasoning tasks directly in strict formats such as JSON reduced accuracy compared with free-form answers, while classification-style tasks were less affected or improved ([Tam et al., 2024](https://arxiv.org/abs/2408.02442)). The effect varies by model and has narrowed as vendors improved their structured-output modes, but the design lesson holds. For tasks that need reasoning, use one of these:

- **Reason first, structure second.** One call reasons in free text; a second, cheap call (or a parser) converts the conclusion into the schema.
- **A reasoning field before the answer.** Add a `reasoning` string as the first field of the schema, so that the model writes its analysis before committing to the answer fields. Keep it out of anything shown to end users if it is not meant for them.
- **Use a reasoning model.** Models that think before responding do their reasoning outside the structured output, so the constraint applies only to the final answer.

## 7.3 Schema design for reliability

A schema is an interface, and good interfaces make errors hard to make and easy to see.

| Technique | Example | What it prevents |
| --- | --- | --- |
| Enums with an escape hatch | `category: billing / bug / account / other` plus `other_description` | Forcing odd inputs into a wrong category |
| Explicit status | `status: found / not_stated / ambiguous` beside the value | Invented values for absent fields |
| Evidence fields | `evidence: verbatim quote` for each extracted value | Unverifiable claims (Section 7.4) |
| Raw before derived | Extract `invoice_date` and `payment_terms`; compute `due_date` in code | Arithmetic and calendar errors |
| Discriminated unions | `type: refund_request` selects a refund-specific set of fields | Irrelevant fields filled with noise |
| Units in names | `amount_minor_units` or `weight_kg` | Unit confusion |
| Shallow nesting | Flat objects with clear names | Mistakes deep in complex structures |

Version your schemas like APIs. When you add a field, make it optional first, and keep parsers backward compatible so that stored outputs and in-flight requests do not break.

## 7.4 Make extraction verifiable

The strongest defence against invented values is to require evidence and check it in code. Each extracted field carries a verbatim quote from the source; code confirms that the quote appears in the source and that the value appears in the quote. Values that must be computed, such as a due date, are computed in code from extracted inputs instead of being extracted.

```python
import json, re

def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()

def check_extraction(source, output, allowed):
    """Each field is {"value": ..., "evidence": "<verbatim quote>"} or null.
    Checks: allowed enum values, evidence present in the source, and the
    value actually appearing in its own evidence."""
    problems = []
    src = norm(source)
    for field, item in output.items():
        if item is None:
            continue                                  # null means "not stated": allowed
        value, evidence = str(item["value"]), item.get("evidence", "")
        if field in allowed and value not in allowed[field]:
            problems.append(f"{field}: '{value}' not in {sorted(allowed[field])}")
        if not evidence or norm(evidence) not in src:
            problems.append(f"{field}: evidence not found in source")
        elif norm(value) not in norm(evidence) and field not in allowed:
            problems.append(f"{field}: value '{value}' not supported by its evidence")
    return problems

invoice = """INVOICE 2291   Date: 3 March 2026
Bill to: Harbour Tools Ltd
Payment terms: net 30.   Total due: EUR 4,180.00"""

model_output = json.loads("""{
  "invoice_number": {"value": "2291", "evidence": "INVOICE 2291"},
  "currency":       {"value": "EUR",  "evidence": "Total due: EUR 4,180.00"},
  "total":          {"value": "4,180.00", "evidence": "Total due: EUR 4,180.00"},
  "payment_terms":  {"value": "net_30", "evidence": "Payment terms: net 30."},
  "due_date":       {"value": "2 April 2026", "evidence": "Payment terms: net 30."},
  "po_number":      {"value": "PO-7781", "evidence": "PO number: PO-7781"}
}""")
allowed = {"currency": {"EUR", "USD", "GBP"},
           "payment_terms": {"net_15", "net_30", "net_60", "on_receipt"}}
for p in check_extraction(invoice, model_output, allowed):
    print("FAIL", p)
```

Output:

```text
FAIL due_date: value '2 April 2026' not supported by its evidence
FAIL po_number: evidence not found in source
```

The checker catches both classic failures. The purchase-order number was invented, together with an invented quote, and the quote check exposes it. The due date happens to be right (3 March plus 30 days is 2 April), but it is a computation, not an extraction, so it should come out of the schema and be computed in code. Enum fields such as `payment_terms` are normalised labels, so the check accepts them as long as their evidence exists. For those fields, a person reviews a sample to confirm the mapping is right.

Quote checks need some tolerance in real documents: normalise whitespace and case, as above; consider fuzzy matching for text from OCR; and for tables, ask for a cell reference rather than a quote.

## 7.5 Streaming and partial structure

Interactive products often stream structured output so that users see progress. Partial JSON is not valid JSON, so use an incremental parser that tolerates unclosed structures, or design the schema so that complete, independent items arrive one at a time (for example, newline-delimited JSON with one object per line). Never act on a field until the object that contains it has closed, because a later token can change its meaning.

## Worked example: an invoice pipeline that stopped guessing

A finance team extracted 14 fields from supplier invoices with a schema-enforced prompt. Outputs were always valid JSON, and the team assumed accuracy was high until an audit found that 6% of purchase-order numbers were invented: when an invoice had no PO number, the model, forced to fill a required string field, produced a plausible one.

The redesign made every field nullable with a `status`; added an evidence quote to each field and the check above; removed due dates and tax totals from the schema and computed them in code from extracted terms and line items, flagging any mismatch with the invoice’s printed total; and sent invoices with any failed check to a person. Invented PO numbers fell to zero in the next audit, because every invented value now failed its quote check. About 4% of invoices went to review, most for genuinely ambiguous layouts.

## Exercises

**7.1** A schema for support tickets has fields in this order: `priority`, `category`, `summary`, `analysis`. What is wrong with the order, and what would you change?

**7.2** Redesign this field so that it cannot force an invented value: `"cancellation_fee": {"type": "number"}`.

**7.3** Why is `due_date` a poor field to extract, even when the model gets it right? Name two other fields of the same kind.
