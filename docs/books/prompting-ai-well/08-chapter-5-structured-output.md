# Chapter 5: Structured output


When code consumes a model’s output, ask for a schema, enforce it with the provider’s structured output feature where one exists, and still validate the result. A prompt alone makes valid JSON likely; constrained decoding makes it guaranteed; validation catches what neither can.

## 5.1 Three levels of control

| Level | How | Guarantee | Use when |
| --- | --- | --- | --- |
| Instructions | Describe the format and show an example | None; usually valid, occasionally not | Prototyping, human-read output |
| JSON mode | Provider flag that forces syntactically valid JSON | Valid JSON, but not your schema | Older models without schema support |
| Structured outputs / tool schemas | Supply a JSON Schema; decoding is constrained to it | Output matches the schema, unless the model refuses or is cut off | Production pipelines |

OpenAI’s documentation states the distinction directly: JSON mode ensures valid JSON, while only Structured Outputs ensures adherence to the schema, and it recommends Structured Outputs over JSON mode wherever possible ([OpenAI docs](https://developers.openai.com/api/docs/guides/structured-outputs)). Anthropic, Google and most open-model serving stacks offer comparable schema-constrained output or tool-input schemas. Check your provider’s current list of supported JSON Schema features; most support a subset.

## 5.2 Designing the schema

The schema is part of the prompt. Field names and descriptions are read by the model and shape its answers.

- **Use descriptive names.** `days_until_due` is clearer than `d`.
- **Describe each field.** Add a `description` stating units, format and what to do when the value is absent.
- **Use enums for fixed choices.** `"priority": {"enum": ["low", "medium", "high", "urgent"]}` removes spelling variants and invented categories.
- **Make absence explicit.** Allow `null` for fields that may be missing, and say in the description that `null` is correct when the source does not state the value. Without this, models tend to invent plausible values. Strict modes often require every field to be listed as required, so model optional fields as a type that allows null.
- **Order fields so reasoning comes before conclusions.** The model writes fields in order. If you want a short justification to influence the label, put `reasoning` before `label`. A justification written after the label only rationalizes it.
- **Keep it flat where you can.** Deeply nested schemas raise the error rate and are harder to evaluate.

## 5.3 Validate anyway

Even with constrained decoding, check the output:

1. **Refusals and truncation.** A safety refusal or a response cut off at the token limit will not match your schema. Providers flag these; your code must handle them.
2. **Business rules.** A schema can say `end_date` is a date. It cannot say `end_date` must be after `start_date`.
3. **Grounding.** A valid field can still be wrong. For extraction, spot-check against the source or ask the model to include the supporting quote.

A common pattern is validate-and-retry: parse, validate, and on failure send the error back to the model once with a request to fix it.

```python
import json
from pydantic import BaseModel, ValidationError, field_validator
from typing import Literal, Optional

class Ticket(BaseModel):
    reasoning: str
    category: Literal["billing", "bug", "account", "feature_request", "other"]
    priority: Literal["low", "medium", "high", "urgent"]
    customer_email: Optional[str]

    @field_validator("reasoning")
    @classmethod
    def short_reasoning(cls, v: str) -> str:
        if len(v.split()) > 60:
            raise ValueError("reasoning must be 60 words or fewer")
        return v

def classify(ticket_text: str, call_model, max_attempts: int = 2) -> Ticket:
    messages = [{"role": "user", "content": f"<ticket>{ticket_text}</ticket>"}]
    for attempt in range(max_attempts):
        raw = call_model(SYSTEM_PROMPT, messages)
        try:
            return Ticket.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as err:
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"That output was invalid: {err}. "
                                             "Return corrected JSON only."},
            ]
    raise RuntimeError("Model output failed validation twice")
```

Cap retries at one or two. If a prompt needs more, the prompt or schema is the problem.

## 5.4 Structured output without schema support

When you cannot use a schema feature:

- **Ask for tags around the payload**: “Return the JSON inside \&lt;json> tags and nothing else.” Extract with a simple pattern.
- **Show one complete example** of the exact output.
- **Avoid assistant prefill on newer models.** Starting the assistant’s reply yourself (for example with `{`) used to be a reliable trick. Anthropic’s documentation states that prefilling the final assistant turn is no longer supported starting with its 4.6-generation models and returns an error, while earlier models still accept it ([Anthropic docs](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/use-xml-tags)). Use structured outputs or tags instead.

## 5.5 Structure for humans, too

Structure is not only for machines. A consistent template (“Verdict / Evidence / Risks / Recommendation”) makes long answers faster to review and easier to compare across runs. For human readers, describe the sections and their purpose rather than demanding JSON.

## Worked example: extraction that stops inventing

**Before.**

```text
Extract the vendor name, invoice number, total and due date from this
invoice as JSON.

{{document_text}}
```

On receipts without a due date, the model writes a date 30 days after the purchase. On scanned documents it returns the subtotal instead of the total.

**After** (used with a strict JSON Schema whose fields allow `null`):

```text
<document>
{{document_text}}
</document>

Extract the fields defined in the schema from the document above.

Rules:
- Copy values exactly as written; do not calculate or infer them.
- "total" is the final amount payable, including tax. If there are
  several totals, use the one labelled as amount due or grand total.
- If a field is not stated in the document, return null. A null is a
  correct answer; a guessed value causes a payment error.
- "evidence": for each non-null field, quote the exact text you used.
```

The revision defines the ambiguous field, makes null an explicitly correct answer with a reason, and adds an evidence field that makes errors visible during review.

## Exercises

**5.1** Why might a schema with `label` before `reasoning` produce worse labels than the reverse order?

**5.2** Write a JSON Schema property for `sentiment` that allows only positive, neutral, negative or mixed, with a description that tells the model when to use mixed.

**5.3** Your structured output call returns valid JSON, but 3% of `end_date` values are before `start_date`. Where should you fix this, and how?
