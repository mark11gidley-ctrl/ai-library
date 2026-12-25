# Chapter 5: Multi-turn and conversation design


Most prompting advice treats one request and one response. Real assistants hold conversations that run for dozens of turns, sometimes across days. On every turn the model re-reads the whole conversation it is given, so a conversation is really a prompt that you rebuild on each call. This chapter covers how to design that rebuilt prompt: what state to carry, how to keep instructions effective over long sessions, how to handle memory across sessions, and how to test conversations rather than single turns.

## 5.1 A conversation is a prompt you rebuild every turn

A language model keeps no state between API calls. Whatever the model “remembers” is whatever your application puts back into the context. That gives you control, and responsibility, over four kinds of state:

| State | Example | Where to keep it |
| --- | --- | --- |
| Dialogue | What was said, in order | Recent turns verbatim; older turns summarised |
| Task | Goal, decisions, open questions, progress | A structured summary or task record, updated as it changes |
| User | Preferences, constraints, profile facts | User memory, injected per session |
| World | Orders, bookings, account status | Your systems of record, fetched with tools, never only in the transcript |

The last row is the one most often got wrong. If the assistant booked a table, the booking lives in the booking system; the transcript is only a record of the conversation. When the two disagree, the system of record wins, and the assistant should read it rather than trust its own earlier words.

## 5.2 Instructions over long conversations

Three effects appear as conversations grow:

1. **Dilution.** The system prompt becomes a small share of the context. Instructions about format and tone fade, especially when many turns show a different pattern.
2. **Self-imitation.** The model follows the style of its own earlier turns. One overlong answer early on makes later answers longer.
3. **Accumulated pressure.** Over many turns a user can push gradually against a rule, and each small concession becomes precedent in the transcript.

Countermeasures, in order of strength: keep the system prompt stable and complete (never rely on an instruction given only in turn 2); summarise old turns so that the rules form a larger share of the context; and, for long sessions, add a brief *reminder block* immediately before the latest user message, restating the few rules that drift most (format, scope, safety). Keep reminders short and stable so they do not become noise themselves, and place them in the volatile tail so they do not break prompt caching.

## 5.3 Summarise without losing what matters

Chapter 2 introduced compaction. For conversations, the summary should be structured, because free-text summaries drop details unpredictably. A good schema has separate fields for facts the user stated, decisions made, preferences, and open questions. Fold old turns into it in occasional large steps rather than on every turn, which keeps the prompt prefix stable for caching.

The listing below is a working conversation buffer. It keeps recent turns verbatim, folds older turns into a summary when the budget is exceeded, and then checks that key facts survived. The `fake_summarize` function stands in for a model call so that the logic can be tested offline; in production it would be a summarisation prompt that returns the same tagged lines.

```python
def est_tokens(text):
    return max(1, len(text) // 4)

def fake_summarize(old_summary, turns):
    """Stand-in for a model call. A real prompt would ask the model to
    update a structured summary; here we keep tagged lines so the logic
    can be tested offline."""
    keep = [line for t in turns for line in t["text"].splitlines()
            if line.split(":")[0] in ("FACT", "DECISION", "PREF", "OPEN")]
    merged = old_summary.splitlines() + keep
    # A later OPEN item that was resolved is dropped by a DECISION on the same topic
    decided = {l.split(":", 2)[1] for l in merged if l.startswith("DECISION:")}
    merged = [l for l in merged if not (l.startswith("OPEN:") and l.split(":", 2)[1] in decided)]
    return "\n".join(dict.fromkeys(merged))   # de-duplicate, keep order

class Conversation:
    def __init__(self, budget, keep_recent=4, summarize=fake_summarize):
        self.budget, self.keep_recent, self.summarize = budget, keep_recent, summarize
        self.summary, self.turns, self.folds = "", [], 0

    def add(self, role, text):
        self.turns.append({"role": role, "text": text})
        while self._size() > self.budget and len(self.turns) > self.keep_recent:
            # Fold the oldest half of the non-recent turns in one step, so the
            # prompt prefix stays stable between folds (good for caching).
            n = max(1, (len(self.turns) - self.keep_recent) // 2)
            old, self.turns = self.turns[:n], self.turns[n:]
            self.summary = self.summarize(self.summary, old)
            self.folds += 1

    def _size(self):
        return est_tokens(self.summary) + sum(est_tokens(t["text"]) for t in self.turns)

    def render(self):
        head = f"<conversation_summary>\n{self.summary}\n</conversation_summary>\n" if self.summary else ""
        return head + "\n".join(f"{t['role']}: {t['text']}" for t in self.turns)

c = Conversation(budget=120)
script = [
    ("user", "Planning a team offsite.\nFACT:size:14 people\nPREF:diet:two vegetarians"),
    ("assistant", "Great. Where and when?\nOPEN:venue:not chosen"),
    ("user", "Lisbon, first week of May.\nFACT:place:Lisbon, May 4-8"),
    ("assistant", "Here are three venues..." + " details" * 20),
    ("user", "Take the second one.\nDECISION:venue:Casa Azul"),
    ("assistant", "Booked a hold on Casa Azul." + " notes" * 20),
    ("user", "Budget is 900 euros per person.\nFACT:budget:900 EUR pp"),
    ("assistant", "Understood, I'll keep within that."),
]
for role, text in script:
    c.add(role, text)
print("folds:", c.folds, "| tokens now:", c._size())
print(c.render().split("</conversation_summary>")[0])
must_keep = ["14 people", "two vegetarians", "Casa Azul", "900 EUR"]
missing = [m for m in must_keep if m not in c.render()]
print("missing facts:", missing or "none")
```

Output:

```text
folds: 4 | tokens now: 91
<conversation_summary>
FACT:size:14 people
PREF:diet:two vegetarians
OPEN:venue:not chosen
FACT:place:Lisbon, May 4-8

missing facts: none
```

Notice the summary still lists the venue as open: the decision is in the recent turns, kept verbatim, and has not been folded yet. The model sees both, and the more recent turn should win; the next fold removes the stale item. This is exactly the kind of transient inconsistency a compaction test set should probe, for example by asking “which venue did we pick?” immediately after a fold.

## 5.4 Memory across sessions

Cross-session memory turns a conversation into a relationship, and it carries more risk than in-session state. Design rules that hold up:

- **Write deliberately.** Store a memory only when it will change future behaviour: a stated preference, a standing constraint, a long-running goal. Do not store transient details.
- **Record provenance.** Mark whether the user stated something or the assistant inferred it, and when. Inferred memories should prompt a question, not silently change behaviour.
- **Expire and correct.** Preferences change. Let users see, correct and delete what is stored, and prefer updating a memory to appending a contradictory one.
- **Treat memory as data, not instructions.** Text written to memory from a document or web page must never become a rule. Memory injection is a form of prompt injection (PAW Ch. 14).
- **Retrieve selectively.** Inject only the memories relevant to the current request, rather than the whole store, for the attention reasons in Chapter 2.

## 5.5 When to ask and when to proceed

Every assistant needs a clarification policy. Asking too often makes it tiresome; never asking makes it guess. A practical policy, which you can write into the system prompt:

```text
If a request is ambiguous, decide whether a wrong guess would be costly or
hard to undo. If it would, ask one short question that resolves the most
important ambiguity, offering the likely options. If it would not, make the
most reasonable assumption, state it in one line, and proceed.
```

Test the policy with pairs of requests: one where the ambiguity matters (“cancel my booking” when the user has two) and one where it does not (“summarise this” with no length given).

## 5.6 Testing conversations

Single-turn tests miss most conversational failures. Three techniques, in increasing cost:

1. **Scripted transcripts.** Fixed multi-turn conversations with checks on specific turns (“at turn 7 the assistant must still answer in Spanish”).
2. **Simulated users.** A second model plays a user with a persona and a goal, for example an impatient customer who changes their mind once. Run many episodes and grade the transcripts with a rubric. Fix the simulator’s prompt and seed so that runs are comparable.
3. **Replayed production sessions.** Anonymised real conversations replayed up to a point, with the new prompt generating the next turn. This is the most realistic test and the best regression check before a release.

Grade at two levels: per turn (was this response correct and well formed?) and per episode (did the user reach their goal, and how many turns did it take?).

## Worked example: the assistant that forgot it was Spanish

A bank’s support assistant answered in the customer’s language. In conversations longer than about 20 turns, it began answering Spanish-speaking customers in English after they pasted an English error message. A scripted transcript reproduced the failure.

Reading the transcripts showed two causes: the language rule was one line in a long system prompt, and the pasted English text was the most recent and largest block in the context. The fix had three parts: the rule gained a reason and a boundary (“Answer in the language the customer writes in, not the language of pasted material such as error messages or documents”); a short reminder block restating language and format rules was added before each user turn in sessions over ten turns; and three scripted transcripts with pasted foreign-language material joined the test set. All passed, and the failure did not recur in the next month of production logs.

## Exercises

**5.1** Classify each as dialogue, task, user or world state, and say where you would keep it: the user prefers metric units; the user has asked to compare three laptops; the order shipped yesterday; the user just said “the second one”.

**5.2** Write a summarisation prompt for Section 5.3 that produces the four tagged fields. Include a rule about what to do with an open question that was later resolved.

**5.3** Design a simulated-user persona to test whether a travel assistant handles a mid-conversation change of plan. What should the episode-level grade check?
