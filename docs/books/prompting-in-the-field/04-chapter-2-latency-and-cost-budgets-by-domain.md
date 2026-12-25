# Chapter 2: Latency and cost budgets by domain


A support answer that arrives in eight seconds is fine. A voice assistant that pauses for eight seconds is broken. A code completion that costs a cent is cheap for an engineer and ruinous for a free consumer app with ten million users. Latency and cost are not engineering details to tune after launch; in many domains they decide which models, prompts and architectures are possible at all. This chapter shows how to set both budgets from the user's situation, how to break a budget into its parts, and which levers move each part. EP Ch. 6 covered routing and caching economics in depth; this chapter is about setting the targets those techniques must hit.

## 2.1 Budgets come from the user's situation

Ask what the user is doing while they wait. The answer sets the budget more reliably than any benchmark.

| Situation | What the user notices | Working target (practice, not a standard) |
| --- | --- | --- |
| Speaking to a voice assistant | Silence after they stop talking | First audio within about 1 second |
| Typing in an editor with inline suggestions | Whether the suggestion arrives before they type the next characters | A few hundred milliseconds |
| Chatting with an assistant in an app | Time until text starts to appear, then reading speed | First text within 1 to 2 seconds, streamed |
| Waiting for a document review | Whether it finishes while they are still at their desk | Seconds to a few minutes, with progress shown |
| Overnight reports, batch extraction | Whether results are ready by morning | Hours; optimise cost instead |

Voice is the hardest case because conversation itself is fast. A study of question and answer timing in ten languages found that every language shows a general avoidance of overlapping talk and a minimisation of silence between turns, with average gaps differing by language within a range of 250 milliseconds from the cross-language mean ([Stivers et al., 2009](https://www.pnas.org/doi/10.1073/pnas.0903616106)). People are tuned to notice delays of a fraction of a second in conversation, so a voice product competes with that expectation, not with other software.

## 2.2 The anatomy of a response

The time from a user's request to a useful response is a sum of parts. Writing them down shows where the budget goes.

$$
T_{\text{total}} = T_{\text{queue}} + T_{\text{network}} + T_{\text{tools}} + T_{\text{first token}} + n_{\text{out}} \times t_{\text{token}} + T_{\text{post}}
$$


Time to first token grows with the length of the input that must be processed; the generation term grows with the number of output tokens, each taking a roughly fixed time on a given model and load. Tool calls, retrieval and post-processing (validation, text-to-speech) add their own terms. Two consequences follow. First, output length is usually the largest lever: halving the output often saves more time than any model change. Second, what the user perceives depends on what they need before they can act. A streamed chat answer is useful from its first sentence; a JSON object that a program must parse is useless until its last brace.

## 2.3 Perceived latency and streaming

Three techniques cut perceived latency without making the model faster:

- **Stream and start early.** In chat, show text as it arrives. In voice, send the first complete sentence to text-to-speech while the model is still writing the second. Write the prompt so that the first sentence carries the answer (PAW Ch. 2): a model that opens with "Great question! Let me think about that" wastes the most valuable second of the response.
- **Acknowledge, then work.** For slow tasks, reply at once with what will happen ("Checking your last three orders"), then do the work. This is honest and it is what people do.
- **Precompute.** Anything that does not depend on the request can be prepared in advance: greetings, common answers, summaries of a document the user is likely to ask about, a game character's idle lines.

## 2.4 Cost per task, then cost per outcome

Price per token is the wrong unit. The useful unit is cost per task, and the decisive one is cost per *successful* outcome:

$$
\text{cost per outcome} = \frac{\text{tokens per task} \times \text{price per token} + \text{tool and retry costs}}{\text{success rate}}
$$


A cheaper model that resolves fewer tasks can cost more per resolved task, once you count the human time spent on the failures. The listing works through both budgets for a voice support assistant.

```python
# Latency and cost budgets for a voice support assistant (illustrative numbers).
MS_PER_TOKEN = 15            # generation time per output token
stages = {                   # fixed delays before the model starts writing, in ms
    "end-of-speech detection": 300,
    "speech-to-text final": 150,
    "network": 80,
    "model time to first token": 450,
}
FIRST_SENTENCE_TOKENS, FULL_REPLY_TOKENS, TTS_FIRST_AUDIO = 20, 120, 200
BUDGET = 1200               # a phone line adds delay, so allow 1.2 s

def first_audio(stages, stream_first_sentence=True):
    before = sum(stages.values())
    tokens = FIRST_SENTENCE_TOKENS if stream_first_sentence else FULL_REPLY_TOKENS
    return before + tokens * MS_PER_TOKEN + TTS_FIRST_AUDIO

print("Wait for full reply:   ", first_audio(stages, False), "ms")
print("Stream first sentence: ", first_audio(stages), "ms")
faster = dict(stages, **{"end-of-speech detection": 200, "model time to first token": 250})
print("Plus tighter endpointing and a faster model:", first_audio(faster), "ms",
      "(within budget)" if first_audio(faster) <= BUDGET else "(over budget)")

# Cost per resolved conversation: price units per million tokens are illustrative.
def cost_per_resolved(price_in, price_out, resolve_rate, human_cost=4.00,
                      turns=6, in_tokens=2500, out_tokens=80):
    model = turns * (in_tokens * price_in + out_tokens * price_out) / 1e6
    # every unresolved conversation goes to a person
    total = model + (1 - resolve_rate) * human_cost
    return model, total / resolve_rate

for name, p_in, p_out, rate in [("small model", 1.0, 5.0, 0.62),
                                ("large model", 3.0, 15.0, 0.78)]:
    model, per_resolved = cost_per_resolved(p_in, p_out, rate)
    print(f"{name}: model cost ${model:.4f} per conversation, "
          f"${per_resolved:.2f} per conversation resolved by the assistant")
```

Output:

```text
Wait for full reply:    2980 ms
Stream first sentence:  1480 ms
Plus tighter endpointing and a faster model: 1180 ms (within budget)
small model: model cost $0.0174 per conversation, $2.48 per conversation resolved by the assistant
large model: model cost $0.0522 per conversation, $1.20 per conversation resolved by the assistant
```

Streaming the first sentence brings first audio from about three seconds to just under one and a half, and two targeted changes bring it under a 1.2-second budget for a phone line. On cost, the large model costs three times as much per conversation, yet it is cheaper per resolved conversation once the human cost of the failures is counted. With different numbers the answer flips, which is the point: compute it for your domain rather than assuming the cheaper model is cheaper.

## 2.5 Levers, in the order to try them

1. **Shorten the output.** Ask for the answer first and nothing else; cap length in the prompt and in the API; for voice, one or two sentences then an offer of more.
2. **Shorten or cache the input.** Trim retrieved context to what the task needs (AP Ch. 2); put stable content first so that it can be cached (EP Ch. 6).
3. **Do work in code.** Lookups, arithmetic, formatting and validation are faster and cheaper in code than in tokens.
4. **Route.** Send easy requests to a smaller, faster model and escalate the rest (EP Ch. 6). In voice, a small model can produce the first sentence while a larger one prepares the rest, if the product can keep the two consistent.
5. **Parallelise.** Independent tool calls and retrieval queries can run at the same time.
6. **Change the model last.** It is the most expensive lever to test, because every prompt and test result must be checked again.

## 2.6 Write the budget into the test set

A budget that is not tested drifts. Add latency and cost to the release gate (AP Ch. 13): record time to first token, total time and tokens for every test case, and fail the release when the 90th percentile moves past the budget. Percentiles matter more than averages, because users remember the slow responses.

## Worked example: a museum audio guide

A museum wants visitors to ask questions about exhibits through a phone app, by voice, while standing in front of an object.

- **Situation.** The visitor is standing still, looking at the object, holding a phone. A pause of more than a second or two feels broken; an answer longer than about twenty seconds of speech competes with looking at the object.
- **Budget.** First audio under 1.2 seconds at the 90th percentile; spoken answers under 20 seconds by default, with "Want to hear more?" for depth. Cost: under one cent per question, because the app is free.
- **Breakdown.** Measured parts: endpointing 350 ms, speech-to-text 200 ms, retrieval 120 ms, time to first token 500 ms. The fixed parts alone are over budget before any text is generated.
- **Levers.** Retrieval runs as soon as the app knows which exhibit the visitor is near, before they speak. Endpointing is tuned for short questions. Each exhibit's facts are short and stable, so they sit in a cached prefix. The prompt asks for one sentence that answers the question, then at most two that add something the visitor can see.
- **Test.** The 200-question test set records timing for every case; the gate fails if the 90th percentile first-audio time exceeds 1.2 seconds.

The numbers are illustrative. The method is general: set the budget from the situation, measure each part, and move the parts that dominate.

## Exercises

**2.1** In the listing, how many output tokens could the full reply have before "wait for full reply" fits the 1.2-second budget, assuming the faster stages? What does the answer tell you about non-streamed voice responses?

**2.2** Change the human cost in the listing from $4.00 to $0.50 (for example, an offshore team handling simple cases). Which model is now cheaper per resolved conversation? What else should the decision weigh?

**2.3** A document extraction service processes 50,000 invoices a night. Which budget matters, and which three levers from Section 2.5 would you try first?
