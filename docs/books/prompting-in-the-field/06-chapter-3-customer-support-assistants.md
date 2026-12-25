# Chapter 3: Customer support assistants


Customer support is where most organisations first put a language model in front of the public, and it shows every domain lesson in miniature. The customer acts on what the assistant says. The answers must follow policies that change. Many customers arrive frustrated. And the organisation is responsible for every word. This chapter covers the architecture that works, how to ground answers in policy, how to design escalation to people, and how to test a support assistant before customers do.

## 3.1 What is different about support

Three facts shape everything else.

- **The organisation owns the answer.** In *Moffatt v. Air Canada*, a tribunal considered a chatbot that gave a customer incorrect information about bereavement fares. Air Canada argued, in the tribunal's words, that the chatbot was "a separate legal entity that is responsible for its own actions"; the tribunal rejected this, stating that "it should be obvious to Air Canada that it is responsible for all the information on its website", and awarded the customer a total of $812.02 ([Moffatt v. Air Canada, 2024 BCCRT 149](https://www.canlii.org/en/bc/bccrt/doc/2024/2024bccrt149/2024bccrt149.html)). The amount was small; the principle is not. A support assistant speaks for the company.
- **Policies change and vary.** Refund windows differ by product, country and customer tier, and change with promotions. An answer that was right last month can be wrong today.
- **People are the safety net and the benchmark.** Support teams already handle every case the assistant cannot. The study of 5,172 support agents cited in Chapter 1 found the largest gains for less experienced agents and for relatively rare problems ([Brynjolfsson, Li and Raymond, 2023](https://arxiv.org/abs/2304.11771)), which suggests that assisting agents, not only replacing them, is often where the value is.

## 3.2 The architecture that usually works

A production support assistant is a small system, not a prompt:

1. **Intent and context.** Identify what the customer wants and gather what is known: the account, recent orders, the product, the country. Account data comes from tools, read-only, after the customer is authenticated.
2. **Policy retrieval.** Retrieve the policy passages that apply to this product, region and customer tier, from a versioned policy store with an owner for each document.
3. **Answer drafting.** The model answers from the retrieved policy and account facts, quoting the policy where it matters, and never states a policy that was not retrieved.
4. **Action proposal.** If the answer involves an action (a refund, a replacement, an address change), the model proposes it as structured data; code checks eligibility, and Chapter 13's rules decide whether a person must approve.
5. **Escalation.** At any point the system can hand the case to a person, with a summary so that the customer does not have to repeat themselves.

The most important line in the system prompt is about step 3:

```text
Answer only from the policy passages and account facts below. If the policy
that would answer the question is not here, say you will check with a colleague
and hand off. Never state a fee, deadline, eligibility rule or exception that is
not in the passages, even if it seems likely. Customers rely on what you say,
and the company is bound by it.
```

## 3.3 Escalation is a classifier, so measure it like one

Every support assistant needs to decide when to hand off. Some triggers are absolute: the customer asks for a person, mentions legal action, describes a safety issue, or the case involves a vulnerable customer. Others are judgements: the conversation is going in circles, the customer is getting angrier, the case is high value. Treat the decision as a classifier with two kinds of error:

- A **missed escalation** leaves a customer stuck with a bot that cannot help. It costs goodwill, repeat contacts and sometimes the customer.
- An **unnecessary escalation** costs a person's time on a case the assistant could have closed.

The costs are unequal, so the threshold should not be 0.5. The listing sets the threshold from the costs, using labelled conversations.

```python
import random
random.seed(7)

# Labelled conversations: did this case truly need a person? The escalation
# score combines rule hits (asked for a person, legal words) and a model's
# judgement. Needing a person shifts scores upward, imperfectly.
cases = []
for i in range(400):
    needs_human = random.random() < 0.18
    score = min(1.0, max(0.0, random.gauss(0.68 if needs_human else 0.30, 0.17)))
    cases.append((needs_human, score))

COST_MISSED, COST_UNNEEDED = 20.0, 2.0   # relative costs of each error

def evaluate(threshold):
    tp = sum(1 for y, s in cases if y and s >= threshold)
    fn = sum(1 for y, s in cases if y and s < threshold)
    fp = sum(1 for y, s in cases if not y and s >= threshold)
    recall = tp / (tp + fn)
    precision = tp / (tp + fp) if tp + fp else 1.0
    handoff_rate = (tp + fp) / len(cases)
    cost = fn * COST_MISSED + fp * COST_UNNEEDED
    return recall, precision, handoff_rate, cost

print("threshold  recall  precision  handoff rate  total cost")
for t in (0.3, 0.4, 0.5, 0.6):
    r, p, h, c = evaluate(t)
    print(f"   {t:.1f}     {r:5.2f}    {p:5.2f}       {h:5.2f}       {c:6.0f}")
best = min((evaluate(t / 100)[3], t / 100) for t in range(10, 90))
print(f"Lowest-cost threshold: {best[1]:.2f} (cost {best[0]:.0f})")
```

Output:

```text
threshold  recall  precision  handoff rate  total cost
   0.3      0.99     0.36        0.62          338
   0.4      0.93     0.48        0.43          300
   0.5      0.87     0.63        0.31          332
   0.6      0.69     0.84        0.18          584
Lowest-cost threshold: 0.39 (cost 256)
```

At the conventional 0.5 threshold the assistant misses a meaningful share of the customers who needed a person. Because a miss costs ten times an unnecessary handoff, the lowest-cost threshold is lower, and the assistant hands off more often. That is a business decision with numbers attached, which is what the support team needs in order to agree to it. Re-run the calculation when costs change, and keep the absolute triggers as rules outside the threshold: no score should keep a customer who asks for a person away from one.

## 3.4 Tone that helps

Support tone fails in two directions: cold and procedural, or so apologetic that the customer cannot find the answer. Specify it with values and examples, as in EP Ch. 9:

- Acknowledge the problem once, specifically ("Your order arrived damaged"), not with generic sympathy repeated each turn.
- Put the answer or the next step in the first sentence.
- Say what you will do, not what you cannot do: "I can offer a replacement or a refund" rather than "Unfortunately our policy does not allow...".
- Never promise what code has not confirmed: no "your refund has been processed" until the refund tool says so.

## 3.5 Building the test set

Start from real tickets, with personal data removed. Sample by intent so that rare but important intents are represented, not in proportion to volume. For each case, label the correct policy, the correct action and whether a person was needed. Add three groups that real tickets underrepresent: policy edge cases (the day after a refund window closes, a product sold in two regions), stale-policy traps (a question whose answer changed last month), and pressure cases (a customer insisting that an agent promised an exception). Grade answers on policy accuracy, action correctness, escalation correctness and tone, with the first three as hard gates.

## Worked example: a mobile operator's roaming questions

A mobile operator's assistant answers questions about roaming charges, which vary by country, plan and add-on.

- **Problem found in testing.** For countries not listed in the retrieved passages, the draft assistant inferred charges from similar countries. It was usually right and occasionally very wrong.
- **Fix in architecture.** Roaming rates move from documents to a rates table queried by code with the plan and country. The model receives the exact figure, or "no rate found", and is told to hand off when no rate is found.
- **Fix in escalation.** Bill disputes over a set amount always go to a person; the threshold for other cases is set from costs, as in the listing.
- **Fix in tone.** Test reviewers flagged replies that opened with three sentences of apology. The specification gains a contrasting pair of replies and a rule of one acknowledgement per conversation.
- **Result.** In the illustrative pilot, wrong-rate answers fall to zero in the test set because the model no longer produces rates at all; it only reports them.

The pattern generalises: when an answer has an exact source, take it out of the model's hands and give the model the job of explaining it.

## Exercises

**3.1** Write three escalation triggers that should be absolute rules for a bank's support assistant, and three that should feed the score. Justify the split.

**3.2** In the listing, change the cost of a missed escalation from 20 to 5. What happens to the lowest-cost threshold and the handoff rate? Describe a support setting where 5 is the right number.

**3.3** A customer writes: "Your agent promised me last week that the fee would be waived." The account notes show nothing. Write the reply the assistant should give and the action it should take.
