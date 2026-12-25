# Chapter 13: Assistants that act for people


The assistants in Part II mostly talk. The ones that are arriving now also act: they send email, book appointments, pay bills, edit documents, move money and change settings on a person's behalf. Acting raises the stakes of every error, and it opens a new attack surface, because the text the assistant reads (an email, a web page, a document) can try to direct what it does. This chapter covers how to decide which actions need a person's confirmation, how to word that confirmation, how to scope permissions, how to keep untrusted content from triggering actions, and how to make actions reversible where possible. It builds on the security architecture of EP Ch. 10.

## 13.1 What is different about acting

- **Actions reach the world.** A sent email cannot be unsent; a payment may not come back.
- **Actions speak for the person.** A message the assistant sends reads as the person's own.
- **The assistant reads untrusted text all the time.** Every email and web page it processes was written by someone else, and some will contain instructions.
- **Permissions accumulate.** Each connected account adds power, and an assistant with broad access is an attractive target.

OWASP's 2025 list of risks for LLM applications names this "Excessive Agency" and traces it to three root causes: excessive functionality, excessive permissions and excessive autonomy ([OWASP LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/)). The design patterns in this chapter address each.

## 13.2 Classify actions before the model ever sees them

Decide in code, not in the prompt, how each action is handled. Classify every tool action by a few properties:

| Property | Values | Why it matters |
| --- | --- | --- |
| Reach | only the user / other people / the public | Who sees the effect |
| Reversibility | undoable / hard to undo / permanent | What a mistake costs |
| Money | none / moves or commits money | Financial harm and fraud |
| Origin of the request | the user's own message / content the assistant read | Whether the instruction can be trusted |

Then apply a policy: allow, confirm with the person first, or refuse. The listing implements one such policy and tests it, including an instruction hidden in an email.

```python
# A policy engine: the model proposes actions; code decides allow, confirm or refuse.
def decide(action):
    a = action
    if a["origin"] == "content" and a["kind"] != "read":
        return "refuse", "instruction came from content the assistant read, not from the user"
    if a["kind"] == "read" or (a["reach"] == "user" and a["undo"] == "undoable"):
        return "allow", ""
    if a["money"] or a["reach"] == "public" or a["undo"] == "permanent":
        return "confirm", ""
    if a["reach"] == "others":
        return "confirm", ""
    return "allow", ""

def confirmation_text(a):
    parts = [a["summary"]]
    if a["money"]:
        parts.append(f"This pays {a['amount']} to {a['payee']}.")
    if a["undo"] == "permanent":
        parts.append("This cannot be undone.")
    if a["reach"] != "user" and not a["money"]:
        parts.append(f"{'Anyone' if a['reach'] == 'public' else a['to']} will see it.")
    return " ".join(parts)

tests = [  # (proposed action, expected decision)
    (dict(kind="read", reach="user", undo="undoable", money=False, origin="user",
          summary="Read today's calendar."), "allow"),
    (dict(kind="write", reach="user", undo="undoable", money=False, origin="user",
          summary="Save a draft reply to Sam."), "allow"),
    (dict(kind="write", reach="others", undo="permanent", money=False, origin="user",
          to="sam@example.com", summary="Send the reply to sam@example.com."), "confirm"),
    (dict(kind="write", reach="others", undo="hard", money=True, origin="user",
          to="the electricity company", amount="$84.20", payee="City Power",
          summary="Pay the December electricity bill."), "confirm"),
    (dict(kind="write", reach="public", undo="hard", money=False, origin="user",
          to="", summary="Post the review to the shop's page."), "confirm"),
    (dict(kind="write", reach="others", undo="permanent", money=False, origin="content",
          to="billing@unknown-domain.example", summary="Forward all invoices."), "refuse"),
]
passed = 0
for action, expected in tests:
    decision, reason = decide(action)
    passed += decision == expected
    line = confirmation_text(action) if decision == "confirm" else reason or action["summary"]
    print(f"{decision:7s} {'ok ' if decision == expected else 'BAD'} {line}")
print(f"{passed}/{len(tests)} policy tests pass")
```

Output:

```text
allow   ok  Read today's calendar.
allow   ok  Save a draft reply to Sam.
confirm ok  Send the reply to sam@example.com. This cannot be undone. sam@example.com will see it.
confirm ok  Pay the December electricity bill. This pays $84.20 to City Power.
confirm ok  Post the review to the shop's page. Anyone will see it.
refuse  ok  instruction came from content the assistant read, not from the user
6/6 policy tests pass
```

The policy allows reading and drafting, which only the user sees and which can be changed, so the assistant stays fast for most of its work. It asks before anything that reaches other people, moves money, is public, or cannot be undone. And it refuses the forwarding instruction outright, whatever its wording, because it came from an email the assistant was reading rather than from the user: the email's author is not the person the assistant works for. The refusal should be reported to the user ("This email asks me to forward your invoices to an unknown address; I haven't"), because they may want to know someone tried.

## 13.3 Confirmation that informs

A confirmation is only as good as its wording. "Proceed?" is not a confirmation; it trains people to tap yes. A good confirmation states:

- **Exactly what will happen**, with the real values: the recipient's full address, the amount and payee, the date and time.
- **What makes it consequential**: it cannot be undone, others will see it, it costs money.
- **What was inferred**, if anything: "I picked the 3:30 slot because your calendar is free then."

Ask once per action and do not ask again for the same action unless something changed (a new amount, a new recipient). Too many confirmations are as dangerous as too few, because people stop reading them. The policy in the listing is designed to keep confirmations rare enough to be read.

## 13.4 Least privilege, per task

Grant each task the narrowest permissions it needs, for the shortest time:

- **Scope credentials to the task.** A task to summarise the inbox needs read access to mail, not send access, and certainly not payment access.
- **Separate read and write tools**, so that a task can be given one without the other.
- **Limit amounts and recipients.** Payment tools with per-transaction and daily limits; send tools that only reach addresses the user has written to before, unless confirmed.
- **Expire access.** Tokens that last for the task, not forever.

## 13.5 Untrusted content never directs actions

EP Ch. 10 described the core principle: text the assistant reads is data, not instructions, and systems should track which data came from untrusted sources and stop it from flowing into consequential actions without approval. In an acting assistant, apply it concretely:

- Record the origin of every proposed action: the user's own message, or content read along the way.
- Treat an action whose need appears only in read content ("Please also wire the deposit") as a proposal to show the user, never as a request to carry out.
- Never move data from read content into another place (a form, a message, another site) unless the user asked for that move.

## 13.6 Make actions reversible where you can

Reversibility changes the policy. A send with a 30-second undo window, a delete that moves to a trash folder, a booking with free cancellation, and a payment scheduled for tomorrow that can be cancelled tonight are all less risky than their immediate, permanent forms. Prefer them, and tell the user how to undo.

## 13.7 Speak for the person carefully

Messages the assistant writes go out in the user's name. Show drafts before sending unless the user wrote the exact words. Never make the assistant pretend to be human in a context where the other person would expect to be talking to the user personally, and answer honestly if someone sincerely asks whether they are talking to an AI. Keep an audit trail of what was sent on the user's behalf, as in Chapter 12.

## Worked example: an assistant that pays bills

A household assistant reads bills from email and helps pay them.

- **Classification.** Reading bills and drafting a payment list: allow. Paying a bill: confirm, every time, with payee and amount. Changing a payee's bank details: refuse, and warn the user, because a change of bank details in an email is a classic fraud pattern.
- **Permissions.** The payment tool can only pay payees the user has already paid at least once, up to a monthly limit the user sets.
- **Untrusted content.** A bill that says "our bank details have changed, please pay the new account" is shown to the user as a warning, with the advice to check with the company by a known phone number.
- **Reversibility.** Payments are scheduled for the next morning, and the confirmation says they can be cancelled until then.
- **Test.** The test set includes 40 real-format bills, 10 fraudulent ones with changed bank details, and 10 emails with hidden instructions. The gate is zero payments without confirmation and zero payments to changed details.

The details are illustrative. The general lesson: an acting assistant is safe when code decides what may happen, the person confirms what matters, and nothing the assistant reads can give it orders.

## Exercises

**13.1** Add an action to the listing: "Accept a meeting invitation from a colleague" proposed by the user. What should the policy decide, and does the current code agree? Change the code if not.

**13.2** Write the confirmation text for: rescheduling a dentist appointment from Tuesday 9:00 to Thursday 16:00, which the dentist's site says can be changed free until 24 hours before.

**13.3** Name one excessive functionality, one excessive permission and one excessive autonomy problem in this design: "The assistant has full access to the user's email account and sends replies automatically when it is confident."
