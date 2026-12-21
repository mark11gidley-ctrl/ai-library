# Chapter 2: Prompting and structured output


A prompt is a specification. Write it the way you would brief a capable new colleague: the goal, the context, the constraints, the output format and examples of good work. Then version it, test it and review changes to it like code.

## 2.1 Anatomy of a production prompt

1. **Role and goal:** one or two sentences on who the model is acting as and what success looks like.
2. **Context:** the facts it needs, such as retrieved documents, user profile or the current date. Wrap each piece in clear delimiters (XML-style tags work well) so instructions and data stay distinct.
3. **Rules:** constraints stated positively and specifically. “Answer in under 80 words” beats “be concise”.
4. **Output format:** a schema or template. Prefer machine-checked formats (Section 2.4).
5. **Examples:** two to five input-output pairs covering typical and edge cases. Examples steer more strongly than rules, so make sure they agree with the rules.
6. **The input:** last, delimited, and labelled as data.

Put stable content (role, rules, examples, reference documents) first and variable content (the user’s input) last. That ordering is what makes prompt caching effective (Chapter 10).

## 2.2 Techniques that reliably help

- **Ask for reasoning before the answer** on multi-step problems. Chain-of-thought prompting improves multi-step reasoning ([Wei et al., 2022](https://arxiv.org/abs/2201.11903)). Models with built-in reasoning modes do this internally; enable the mode instead of prompting for it, and do not show the reasoning to users unless your product needs to.
- **Sample several answers and vote** when correctness matters more than cost. Self-consistency, taking the majority answer over several sampled reasoning paths, improves accuracy over a single path ([Wang et al., 2022](https://arxiv.org/abs/2203.11171)).
- **Decompose** a complex task into a chain of simpler calls, each with its own prompt and evaluation: classify, then retrieve, then draft, then check.
- **Give the model an exit.** Tell it what to do when the answer is not in the context (“say you don’t know”). This is one of the cheapest ways to reduce fabricated answers.
- **Optimise systematically** once you have an evaluation set. Frameworks such as DSPy treat prompts as parameters and search over instructions and examples against a metric ([Khattab et al., 2023](https://arxiv.org/abs/2310.03714)).

## 2.3 Sampling settings

Use temperature 0 or a low value for extraction, classification and code, where you want the most likely answer. Use moderate values for creative writing and brainstorming. Some reasoning models fix or ignore sampling parameters; check the model’s documentation. Even at temperature 0, outputs are not guaranteed to be identical across calls, so never build logic that depends on exact repeatability.

## 2.4 Structured output

When code consumes the output, require a schema. Major providers now support constrained decoding against a JSON Schema: the schema is compiled to a grammar and the model can only produce tokens that keep the output valid. Anthropic documents this as JSON outputs via `output_config.format` and strict tool use ([docs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs)); OpenAI documents it as Structured Outputs with `strict: true` ([docs](https://developers.openai.com/api/docs/guides/structured-outputs)). Open-weight inference servers such as vLLM and SGLang offer grammar-guided decoding too.

Constrained decoding guarantees the shape, not the truth. A valid JSON object can still hold a wrong category. Keep business-rule validation in your code and evaluate field accuracy (Chapter 6).

The official Anthropic SDK pattern passes a Pydantic model and returns a parsed object. **Not run** (needs an API key):

```python
from anthropic import Anthropic
from pydantic import BaseModel

class ContactInfo(BaseModel):
    name: str
    email: str
    plan_interest: str
    demo_requested: bool

client = Anthropic()
response = client.messages.parse(
    model="claude-opus-5-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Extract the contact details: John Smith "
               "(john@example.com) wants an Enterprise demo next Tuesday."}],
    output_format=ContactInfo,
)
print(response.parsed_output)
```

## 2.5 Validate and repair

When constrained decoding is not available, for example with some local models, validate every output and send the validation error back for one or two repair attempts. This pattern works with any model. **Tested** offline with a scripted model whose first reply breaks the schema:

```python
"""Validate-and-repair loop for structured output."""
import json
from typing import Callable, Literal
from pydantic import BaseModel, Field, ValidationError

class Ticket(BaseModel):
    category: Literal["billing", "bug", "account", "other"]
    priority: int = Field(ge=1, le=4)
    summary: str = Field(max_length=120)

def extract(text: str, llm: Callable[[str], str], max_attempts: int = 3) -> Ticket:
    schema = json.dumps(Ticket.model_json_schema())
    prompt = (f"Classify the support message. Reply with JSON only, matching this schema:\n"
              f"{schema}\n\n<message>\n{text}\n</message>")
    last_error = ""
    for _ in range(max_attempts):
        raw = llm(prompt if not last_error else
                  prompt + f"\n\nYour previous reply was invalid: {last_error}\nReturn corrected JSON only.")
        try:
            return Ticket.model_validate_json(raw)
        except ValidationError as e:
            last_error = e.errors()[0]["msg"]
    raise ValueError(f"no valid output after {max_attempts} attempts: {last_error}")

if __name__ == "__main__":
    replies = iter(['{"category": "billing", "priority": 9, "summary": "Double charge"}',
                    '{"category": "billing", "priority": 2, "summary": "Double charge"}'])
    fake_llm = lambda prompt: next(replies)   # first reply breaks the schema, second is fixed
    t = extract("I was charged twice this month", fake_llm)
    print(t)
    assert t.priority == 2
```

## 2.6 Prompts as code

- Keep prompts in version control as templates, not as strings scattered through the codebase.
- Give every prompt an identifier and version, and log it with each request.
- Run the evaluation suite in CI on every prompt change, exactly as you run unit tests on code changes.
- Review prompt changes in pull requests. A one-word change can move accuracy by several points.
