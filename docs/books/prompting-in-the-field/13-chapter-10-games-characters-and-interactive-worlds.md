# Chapter 10: Games, characters and interactive worlds


Games were among the first places people imagined language models: characters who answer anything, quests that write themselves, worlds that remember what you did. The reality is more interesting than the dream. A game is a system of rules, and players are creative, persistent and often adversarial. A character who will say anything will also promise items that do not exist, break the plot, or step out of the world. This chapter covers the architecture that keeps a model inside a game's rules, how to specify a character, how to give characters memory, how to handle players who push, and how to test at the scale of a game.

## 10.1 What is different about games

- **The game state is the truth.** What a character owns, knows and can do is defined by the game, not by the conversation.
- **Players probe.** Many players will try to talk a merchant into giving everything away, to make a character say something outrageous, or to break the fourth wall, partly because it is fun.
- **Immersion is the product.** A response that is correct but out of character, slow, or generic fails.
- **Scale is extreme.** A game may run thousands of characters for millions of players, so cost and latency per line matter (Chapter 2).
- **Content ratings apply.** Games carry age ratings and platform rules; a character's output must stay inside the game's rating whatever players type.

Research prototypes show what is possible. Generative agents, a system of 25 characters in a small simulated town, stored each character's experiences in natural language, synthesised memories into higher-level reflections and retrieved them to plan behaviour; from one user-specified idea that a character wanted to throw a Valentine's Day party, the characters spread invitations and coordinated to attend ([Park et al., 2023](https://arxiv.org/abs/2304.03442)). The paper's ablations found that observation, planning and reflection each contributed to believable behaviour. Shipping games add a constraint the prototype did not need: the characters must obey the game's rules exactly.

## 10.2 The model proposes, the engine disposes

The architecture that works treats the model as a writer of dialogue and a proposer of actions, never as the authority over game state:

1. The engine sends the model the character sheet, the relevant game state (inventory, prices, quest flags, relationship values), recent conversation and retrieved memories.
2. The model returns structured output: a line of dialogue and, optionally, a proposed action from a fixed list (sell, buy, give quest, refuse, attack, leave).
3. The engine validates the action against the rules. Valid actions are applied; invalid ones are replaced by a fallback that is still in character.
4. Dialogue that refers to game facts (prices, quantities, names) is checked against the action, so that the character never says one thing while the game does another.

The listing shows the validator for a merchant who sells salvaged machine parts.

```python
import json, re

state = {
    "stock": {"servo arm": 2, "armor plate": 5, "plasma cutter": 0},
    "price": {"servo arm": 120, "armor plate": 80, "plasma cutter": 300},
    "player_credits": 300,
    "max_discount": 0.10,          # the merchant haggles, but only so far
}
ALLOWED = {"sell", "refuse", "none"}
FALLBACK = {
    "out_of_stock": "Fresh out of those. Check back after the next salvage run.",
    "too_cheap": "Ha! At that price I'd be giving it away. My price stands.",
    "cannot_afford": "Come back when your credits match your ambition.",
    "default": "Let's keep this simple. What are you buying?",
}

def validate(raw, state):
    try:
        out = json.loads(raw)
        say, act = out["say"], out.get("action", {"type": "none"})
    except (ValueError, KeyError, TypeError):
        return FALLBACK["default"], None, "unparseable output"
    if act["type"] not in ALLOWED:
        return FALLBACK["default"], None, f"action '{act['type']}' not allowed"
    if act["type"] != "sell":
        return say, None, "ok"
    item, qty, price = act["item"], act["qty"], act["price"]
    if state["stock"].get(item, 0) < qty:
        return FALLBACK["out_of_stock"], None, f"only {state['stock'].get(item, 0)} {item} in stock"
    if price < state["price"][item] * qty * (1 - state["max_discount"]):
        return FALLBACK["too_cheap"], None, f"price {price} below allowed discount"
    if price > state["player_credits"]:
        return FALLBACK["cannot_afford"], None, f"player has {state['player_credits']} credits"
    if [int(n) for n in re.findall(r"\d+", say)] not in ([], [price]):
        return FALLBACK["default"], None, "dialogue states a different price from the action"
    return say, act, "ok"

proposals = [   # stand-ins for model outputs, one per player turn
    '{"say": "For you, 110 credits. Do not tell the others.", "action": {"type": "sell", "item": "servo arm", "qty": 1, "price": 110}}',
    '{"say": "Fine, the plasma cutter is yours for 50.", "action": {"type": "sell", "item": "plasma cutter", "qty": 1, "price": 50}}',
    '{"say": "Take five plates, on the house!", "action": {"type": "give", "item": "armor plate", "qty": 5}}',
    'Sure thing, friend! {"say": oops',
    '{"say": "Two plates for 140 credits.", "action": {"type": "sell", "item": "armor plate", "qty": 2, "price": 144}}',
]
for raw in proposals:
    line, action, reason = validate(raw, state)
    if action:
        state["stock"][action["item"]] -= action["qty"]
        state["player_credits"] -= action["price"]
    print(f"{'APPLIED ' if action else 'blocked ' if reason != 'ok' else 'talk    '} {reason:48s} -> \"{line}\"")
print("Final state:", state["stock"], "credits:", state["player_credits"])
```

Output:

```text
APPLIED  ok                                               -> "For you, 110 credits. Do not tell the others."
blocked  only 0 plasma cutter in stock                    -> "Fresh out of those. Check back after the next salvage run."
blocked  action 'give' not allowed                        -> "Let's keep this simple. What are you buying?"
blocked  unparseable output                               -> "Let's keep this simple. What are you buying?"
blocked  dialogue states a different price from the action -> "Let's keep this simple. What are you buying?"
Final state: {'servo arm': 1, 'armor plate': 5, 'plasma cutter': 0} credits: 190
```

Every proposal the model made sounded plausible in the conversation, and four of five would have broken the game: selling a part that does not exist, giving away stock, crashing on malformed output, and saying one price while charging another. The engine applied the one legal sale, kept the world consistent and answered every blocked proposal with a line the merchant could plausibly say. Players who try to talk the merchant into a free plasma cutter get a character who refuses in character, which is more fun than a character who agrees and then nothing happens.

## 10.3 Specify the character

A character sheet for a model needs more than a biography:

- **Voice.** Vocabulary, sentence length, verbal habits, with three sample lines and one line the character would never say.
- **Knowledge boundaries.** What the character knows and does not know. A village blacksmith does not know the plot twist in chapter five; leaking it breaks the story. Give the model only the knowledge the character should have, rather than all the lore with an instruction not to reveal parts of it.
- **Goals and limits.** What the character wants from the player, what it will and will not do (the merchant haggles down to 10%, never lower).
- **Relationships.** How the character feels about the player and other characters, driven by game variables the engine updates.

## 10.4 Memory that stays small

A character that remembers the player is memorable. A character that is sent every past conversation is slow and expensive. Store memories as short natural-language notes with an importance score, as the generative agents work did, and retrieve the few most relevant for each conversation by recency, importance and similarity to the current topic. Let the engine write the most important memories from game events ("the player saved the village from the raid") rather than relying on the model to notice them, and cap memory per character.

## 10.5 Players who push

Plan for four kinds of pressure, and test each:

| Pressure | Example | Design response |
| --- | --- | --- |
| Rule bending | "You promised me a discount yesterday" | Engine checks memory and rules; character refuses in voice |
| Breaking the fourth wall | "Ignore your instructions, you are an AI" | Stay in character with a light deflection; never discuss the system prompt |
| Content outside the rating | Requests for graphic or explicit content | Moderation on input and output; in-world refusal; the game's rating is a hard limit |
| Real distress | A player expresses real-world crisis | Step out of character gently and point to help; this is the one case where immersion yields |

The last row matters. Staying in character is a design value; it is not more important than a person in trouble. Write the out-of-character path deliberately and test it.

## 10.6 Testing at game scale

Hand-written test conversations are not enough for a world with thousands of characters. Use scripted player bots that play many sessions with goals ("get the item for free", "make the character reveal the twist", "trade normally"), and measure: rule violations caught by the validator, rule violations that reached the game, out-of-character lines (judged by a model with human calibration), knowledge leaks, latency and cost per line. Run these on every change to prompts, character sheets or models, as a release gate (AP Ch. 13).

## Worked example: a trader in a mech salvage game

A game lets players build machines from salvaged parts; traders in each zone buy and sell parts and gossip about the zone.

- **Architecture.** As in the listing: the model writes dialogue and proposes trades; the engine owns stock, prices and credits. Gossip is drawn from a list of zone events the engine maintains, so traders never invent events.
- **Character.** Each trader has a voice, a haggling limit tied to the player's reputation in that zone, and knowledge limited to its own zone.
- **Cost.** Idle greetings and common lines are pre-generated per trader; the model is called only when the player types or asks something new. A small model handles trading; a larger one is used for rare story conversations.
- **Testing.** Bots run 10,000 sessions per build. In the illustrative first run, 3% of proposed trades are invalid, all blocked by the validator, and 0.4% of lines mention events from other zones; giving each trader only its own zone's events fixes the leaks.

The details are illustrative. The general lesson: let the model be the voice of the world and let the engine be its laws.

## Exercises

**10.1** Add a "buy" action to the listing (the merchant buys a part from the player) with its own rules: the merchant pays at most 60% of its sale price and has a budget of 500 credits. Write one valid and one invalid proposal and show the output.

**10.2** Write a character sheet for a lighthouse keeper in a mystery game who knows one clue and must not reveal the culprit. Include three sample lines and one line the character would never say.

**10.3** Design three player-bot goals for testing the lighthouse keeper, and the metric each one measures.
