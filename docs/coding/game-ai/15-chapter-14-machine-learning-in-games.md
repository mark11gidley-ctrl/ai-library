# Chapter 14: Machine learning in games


Machine learning lets game characters learn behaviour from experience or examples instead of having it written by hand. Research systems have learned to play Atari games, Go, *StarCraft II*, *Dota 2* and *Gran Turismo* at or beyond the level of the best humans. Yet most shipped game characters in 2026 still run on the hand-built techniques of the earlier chapters. This chapter explains why, builds a reinforcement learning agent and an imitation learner and shows their typical failure, and describes how to use language models for characters safely. The *Reinforcement Learning*, *AI Agents and Autonomous Systems* and *Large Language Models* books in this library go much deeper into each topic.

## 14.1 Where learning helps, and where it does not

Learning has three clear strengths in games. It can find behaviour that is hard to describe, such as driving a car on the limit of grip. It can discover strategies designers did not think of. And it can absorb the style of real players from data. Its weaknesses are just as clear, and they explain its limited use for game characters.

- **Authoring control.** Designers shape a learned policy only indirectly, through rewards, data and training setups. "Make this boss more aggressive in phase two" is a parameter change in a behavior tree and a retraining project for a neural network.
- **Predictability and debugging.** When a learned agent does something odd, there is no branch to inspect. Testing must be statistical.
- **Fun is not the objective.** An agent trained to win will exploit anything, including bugs, and an unbeatable opponent is not entertaining. Making learned agents fun requires extra objectives, constraints or handicaps.
- **Cost and iteration.** Training takes hours to weeks, and every change to the game's rules can invalidate a trained policy. During development, the rules change constantly.
- **Runtime budget.** Neural network inference for dozens of characters must fit in the AI's millisecond budget on every target platform, including consoles and phones.

For these reasons, learning appears in shipped games mostly where its strengths dominate: driving and racing opponents, animation, testing and balancing, player modeling and matchmaking (Chapter 13), and, increasingly, assisted content creation.

## 14.2 Reinforcement learning in one page

In **reinforcement learning** (RL), an agent interacts with an environment over many episodes. At each step it observes a **state**, chooses an **action**, and receives a **reward** and the next state. It learns a **policy**, a rule for choosing actions, that maximises total reward over time. *Reinforcement Learning* in this library covers the theory in full, and Sutton and Barto's textbook (Sutton and Barto 2018) is the standard reference.

The simplest practical algorithm is **tabular Q-learning**. It keeps a table Q(s, a) estimating the total future reward of taking action a in state s and acting well afterwards. After each step, it nudges the entry toward the reward received plus the discounted value of the best action in the next state. To learn, the agent must sometimes try actions it does not yet think are best; the **epsilon-greedy** rule picks a random action with probability epsilon, which starts high and decays as the agent learns.

Our test is a small arena. The agent starts in the top-left corner and must reach the exit in the bottom-right, avoiding two traps and walls, while a guard patrols back and forth along the middle row. Moves sometimes slip in a random direction. The state includes the guard's phase, so the agent can learn to time its crossing.

```python
# file: qlearn.py
"""Tabular Q-learning on a small grid arena: reach the exit, avoid the traps,
while a guard patrols back and forth across the middle row."""
import random

ARENA = ["S....",
         ".#.#.",
         ".....",
         ".#.T.",
         "T...E"]
MOVES = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


class Arena:
    def __init__(self, seed):
        self.rng = random.Random(seed)

    def reset(self):
        self.pos, self.t = (0, 0), 0
        return self.state()

    def guard(self):                       # patrols x = 0..4 on row 2
        cycle = self.t % 8
        return (cycle if cycle < 5 else 8 - cycle, 2)

    def state(self):
        return (self.pos, self.t % 8)      # where I am, and the guard's phase

    def step(self, action):
        dx, dy = MOVES[action]
        if self.rng.random() < 0.1:        # sometimes slip in a random direction
            dx, dy = self.rng.choice(list(MOVES.values()))
        x, y = self.pos[0] + dx, self.pos[1] + dy
        if 0 <= x < 5 and 0 <= y < 5 and ARENA[y][x] != "#":
            self.pos = (x, y)
        self.t += 1
        tile = ARENA[self.pos[1]][self.pos[0]]
        if self.pos == self.guard():
            return self.state(), -10.0, True, "caught"
        if tile == "T":
            return self.state(), -10.0, True, "trap"
        if tile == "E":
            return self.state(), 10.0, True, "escaped"
        if self.t >= 40:
            return self.state(), -1.0, True, "timeout"
        return self.state(), -0.1, False, None


def train(episodes, seed=0, alpha=0.2, gamma=0.95, eps_start=1.0, eps_end=0.05):
    rng = random.Random(seed)
    env = Arena(seed)
    q = {}
    outcomes = []
    for ep in range(episodes):
        eps = eps_start + (eps_end - eps_start) * min(1.0, ep / (0.7 * episodes))
        s, done = env.reset(), False
        while not done:
            if rng.random() < eps:
                a = rng.choice(list(MOVES))
            else:
                a = max(MOVES, key=lambda m: q.get((s, m), 0.0))
            s2, r, done, outcome = env.step(a)
            best_next = 0.0 if done else max(q.get((s2, m), 0.0) for m in MOVES)
            old = q.get((s, a), 0.0)
            q[(s, a)] = old + alpha * (r + gamma * best_next - old)
            s = s2
        outcomes.append(outcome)
    return q, outcomes


def evaluate(policy, episodes=500, seed=99):
    env = Arena(seed)
    counts = {"escaped": 0, "caught": 0, "trap": 0, "timeout": 0}
    for _ in range(episodes):
        s, done = env.reset(), False
        while not done:
            s, _, done, outcome = env.step(policy(s))
        counts[outcome] += 1
    return counts
```

This listing trains for 6,000 episodes, reports the escape rate in blocks of 1,500, and then compares the learned policy with random moves.

```python
# qlearning_demo.py
import random
from qlearn import train, evaluate, MOVES

q, outcomes = train(6000, seed=1)
for start in range(0, 6000, 1500):
    block = outcomes[start:start + 1500]
    print(f"training episodes {start:>4}-{start + 1499}: escaped {block.count('escaped') / len(block):.0%}")

rng = random.Random(3)
learned = lambda s: max(MOVES, key=lambda m: q.get((s, m), 0.0))
randomly = lambda s: rng.choice(list(MOVES))
print("random policy :", evaluate(randomly))
print("learned policy:", evaluate(learned))
print(f"table size: {len(q)} state-action values")
```

Output:

```text
training episodes    0-1499: escaped 10%
training episodes 1500-2999: escaped 50%
training episodes 3000-4499: escaped 84%
training episodes 4500-5999: escaped 92%
random policy : {'escaped': 9, 'caught': 252, 'trap': 133, 'timeout': 106}
learned policy: {'escaped': 468, 'caught': 7, 'trap': 25, 'timeout': 0}
table size: 567 state-action values
```

At first the agent escapes one episode in ten, about as often as a random walk. By the end of training it escapes over 90 percent of the time, and the final policy, evaluated without exploration on fresh episodes, escapes 468 times out of 500 against 9 for a random policy. Nobody told it to wait for the guard to pass; it learned that from reward alone. The residual failures come mostly from slips, which no policy can fully avoid.

This toy hides the difficulty of real problems. Our table has 567 entries; a real game's state, including positions, health, enemies and items, is far too large for a table. Deep RL replaces the table with a neural network, as DeepMind's DQN did for Atari games (Mnih et al. 2015), and adds many techniques for stability. Training complex behaviour then takes millions of episodes, which is why game RL relies on fast, headless simulation running in parallel. Unity's ML-Agents toolkit (Juliani et al. 2018) exists to make that possible for games built in Unity, and Gymnasium provides a standard interface for RL environments in Python.

## 14.3 Superhuman agents and what they cost

The landmark game-playing systems show both the power and the price of learning.

| System | Game | Year | Method | Scale of training |
| --- | --- | --- | --- | --- |
| DQN (Mnih et al. 2015) | 49 Atari games | 2015 | Deep Q-learning from pixels | About 50 million frames per game |
| AlphaGo (Silver et al. 2016) | Go | 2016 | Supervised learning, self-play RL, MCTS | Weeks on large GPU clusters |
| OpenAI Five (Berner et al. 2019) | *Dota 2* | 2019 | Self-play RL (PPO) | About 10 months, up to about 1,500 GPUs |
| AlphaStar (Vinyals et al. 2019) | *StarCraft II* | 2019 | Imitation then multi-agent self-play RL | 44 days per agent league on TPUs |
| GT Sophy (Wurman et al. 2022) | *Gran Turismo Sport* | 2022 | Deep RL with racing etiquette rewards | Many simulated cars in parallel |

GT Sophy is the most relevant to game developers, because Sony made it available to players in *Gran Turismo 7* from 2023 as an opponent to race against. Its developers had to reward sportsmanlike driving, not only speed, because an agent rewarded only for winning learned to push rivals off the track. That is the general lesson: in games, the reward is a design document.

## 14.4 Imitation learning and its trap

Instead of learning from reward, an agent can learn from **demonstrations**, such as recordings of human play. The simplest form, **behavioural cloning**, treats each recorded (situation, action) pair as a labelled example and trains a classifier to predict the action from the situation. Microsoft's *Forza* series used learned "Drivatars" built from players' own driving data, an early commercial example of learning a player's style.

Behavioural cloning has a well-known weakness: it only learns about situations in the demonstrations. When the agent meets a situation unlike any it has seen, it guesses, and small errors take it further from familiar ground, where its errors grow. This is called **distribution shift**, and it was formalised by Ross, Gordon and Bagnell, whose DAgger algorithm addresses it by collecting corrective demonstrations in the states the learner actually visits (Ross et al. 2011).

This listing demonstrates the problem. A hand-written policy stands in for a human expert. Demonstrations are recorded from ordinary play, in which the player is rarely badly hurt, and a nearest-neighbour classifier learns from them.

```python
# cloning_shift.py
import random

def expert(health, ammo, dist):
    """A hand-written policy standing in for a human demonstrator."""
    if health < 30:
        return "retreat" if dist < 15 else "heal"
    if ammo == 0:
        return "reload"
    return "attack" if dist < 25 else "advance"

def situation(rng, hurt_bias):
    health = rng.uniform(0, 100) if rng.random() < hurt_bias else rng.uniform(50, 100)
    return (health, rng.randint(0, 10), rng.uniform(0, 40))

def knn(train, query, k=5):
    def d(a, b):   # scale each feature by its range
        return ((a[0] - b[0]) / 100) ** 2 + ((a[1] - b[1]) / 10) ** 2 + ((a[2] - b[2]) / 40) ** 2
    nearest = sorted(train, key=lambda ex: d(ex[0], query))[:k]
    votes = {}
    for _, label in nearest:
        votes[label] = votes.get(label, 0) + 1
    return max(votes, key=votes.get)

rng = random.Random(6)
# Demonstrations come from ordinary play, where the player is rarely badly hurt.
demos = [(s, expert(*s)) for s in (situation(rng, hurt_bias=0.05) for _ in range(400))]
print("demonstrations with health below 30:", sum(1 for s, _ in demos if s[0] < 30), "of", len(demos))

for label, bias in [("situations like the demonstrations", 0.05),
                    ("a hard level where players are often hurt", 0.8)]:
    tests = [situation(rng, hurt_bias=bias) for _ in range(300)]
    agree = sum(knn(demos, s) == expert(*s) for s in tests) / len(tests)
    hurt = [s for s in tests if s[0] < 30]
    hurt_agree = sum(knn(demos, s) == expert(*s) for s in hurt) / max(1, len(hurt))
    print(f"{label}: matches the expert {agree:.0%} overall, {hurt_agree:.0%} when badly hurt")
```

Output:

```text
demonstrations with health below 30: 5 of 400
situations like the demonstrations: matches the expert 94% overall, 17% when badly hurt
a hard level where players are often hurt: matches the expert 72% overall, 14% when badly hurt
```

On situations like the demonstrations, the clone matches the expert 94 percent of the time, which looks excellent. But only five of the 400 demonstrations involved low health, and in those situations it matches the expert less than one time in five, so in the moments that matter most, it behaves wrongly. On a hard level where players are often hurt, overall agreement drops to 72 percent. Any learned behaviour must be tested on the situations it will meet in play, not only on data like its training set.

## 14.5 Language models for characters

Since 2023, large language models (LLMs) have made open-ended conversation with characters possible. A model given a character description, knowledge of the world and the conversation so far can produce replies in character. Research prototypes went further: Park et al.'s generative agents gave 25 characters memories, reflection and planning in a small town and showed believable social behaviour, such as spreading invitations to a party (Park et al. 2023). Platform vendors and middleware companies, such as Nvidia with its ACE tools announced in 2023, have built tools for voiced, model-driven characters, and a growing number of games use LLMs for parts of their dialogue or for player-directed characters.

LLMs are also unreliable in ways that matter for games. They can **invent facts** about the game world, promise items that do not exist, break character, be steered by players into saying things the studio does not want ("prompt injection" and jailbreaking), cost money or computation per line, and add latency to conversations. They cannot be tested exhaustively, because their output space is unbounded. *Large Language Models* in this library explains why these failures happen.

The engineering response is to treat the model as one untrusted component inside a system that the game controls:

1. **Ground it.** Give the model only the facts the character knows, and instruct it to use only those.
2. **Constrain the output.** Require a strict format, such as JSON with a line of speech and an action chosen from a fixed list, so the game can parse it.
3. **Validate against game state.** Check every action and item against what is actually possible. The model may only *propose*; the game decides.
4. **Retry or fall back.** On invalid output, ask once more with the problem stated, then use a hand-written fallback line.
5. **Moderate.** Filter both player input and model output with the platform's safety tools and the game's content rules, and log for review.

```python
# file: npc_dialogue.py
"""Wrapping a language model for an NPC: grounding, a strict output format,
validation against game state, and a safe fallback. The model itself is passed
in as a function, so any provider (or a test stub) can be used."""
import json

ALLOWED_ACTIONS = {"none", "give_item", "mark_map", "refuse", "end_conversation"}


def build_prompt(npc, world, player_line):
    facts = "\n".join(f"- {f}" for f in npc["facts"])
    stock = ", ".join(npc["inventory"]) or "nothing"
    return (
        f"You are {npc['name']}, {npc['role']}. Personality: {npc['personality']}.\n"
        f"Only state things found in these facts:\n{facts}\n"
        f"You can give only these items: {stock}. The player has {world['gold']} gold.\n"
        'Reply with JSON only: {"say": "<one or two sentences>", '
        '"action": "none|give_item|mark_map|refuse|end_conversation", "item": "<item or empty>"}\n'
        f"Player: {player_line}"
    )


def validate(raw, npc):
    """Return (reply, problems). Never trust model output without checking it."""
    problems = []
    try:
        reply = json.loads(raw)
    except json.JSONDecodeError:
        return None, ["not valid JSON"]
    if not isinstance(reply, dict) or not isinstance(reply.get("say"), str):
        return None, ["missing 'say' text"]
    if reply.get("action") not in ALLOWED_ACTIONS:
        problems.append(f"unknown action {reply.get('action')!r}")
    if reply.get("action") == "give_item" and reply.get("item") not in npc["inventory"]:
        problems.append(f"cannot give {reply.get('item')!r}: not in inventory")
    if len(reply["say"]) > 240:
        problems.append("line too long for a speech bubble")
    return reply, problems


def npc_turn(model, npc, world, player_line, retries=1):
    prompt = build_prompt(npc, world, player_line)
    for attempt in range(retries + 1):
        reply, problems = validate(model(prompt, attempt), npc)
        if reply is not None and not problems:
            return reply, "model"
        prompt += f"\nYour last reply was rejected ({'; '.join(problems)}). Try again."
    return {"say": npc["fallback"], "action": "none", "item": ""}, "fallback"
```

The model is passed in as a function, so the wrapper works with any provider. This test uses a stub that returns canned outputs, which is also how such systems should be unit-tested: the game logic must handle every kind of bad output deterministically.

```python
# npc_wrapper_test.py
from npc_dialogue import npc_turn

npc = {"name": "Maren", "role": "the blacksmith of Oakvale", "personality": "gruff but fair",
       "facts": ["Wolves have been seen near the north road.", "The mine closed last winter."],
       "inventory": ["iron sword", "map of the north road"],
       "fallback": "Hmph. Ask me something useful."}
world = {"gold": 12}

def stub_model(replies):
    """Stands in for a real language model: returns canned outputs in order."""
    def model(prompt, attempt):
        return replies.pop(0)
    return model

cases = {
    "a well-formed reply": [
        '{"say": "Wolves on the north road. Take this map and stay off it after dark.", '
        '"action": "give_item", "item": "map of the north road"}'],
    "an invented item, then a fix": [
        '{"say": "Here, a dragon-slaying axe!", "action": "give_item", "item": "dragon axe"}',
        '{"say": "I have a sword, nothing fancier.", "action": "none", "item": ""}'],
    "broken output twice": ["Sure! Here is my reply:", '{"action": "dance"}'],
}
for label, replies in cases.items():
    reply, source = npc_turn(stub_model(replies), npc, world, "Any work for an adventurer?")
    print(f"{label:<30} [{source}] {reply['say']}  (action: {reply['action']})")
```

Output:

```text
a well-formed reply            [model] Wolves on the north road. Take this map and stay off it after dark.  (action: give_item)
an invented item, then a fix   [model] I have a sword, nothing fancier.  (action: none)
broken output twice            [fallback] Hmph. Ask me something useful.  (action: none)
```

In the first case the model's reply is valid, and the game gives the map. In the second, the model invents a "dragon axe" that the blacksmith does not have; validation rejects it, the retry produces an honest reply, and no item changes hands. In the third, both attempts are unusable, and the player hears the fallback line. At no point could the model change the game state on its own authority.

Designing with LLM characters also changes the design question. Free conversation is only interesting if it can affect the game, but every effect must go through validated actions. A practical pattern is to let the model handle wording and reaction freely while keeping quests, rewards and story progression in authored systems that the model can only trigger through the action list.

## 14.6 Other uses of learning in game development

Some of the most productive uses of machine learning in games are not about characters at all.

- **Automated testing.** Agents trained or scripted to explore levels find stuck spots, unreachable areas and crashes far faster than human testers, and RL agents probe balance by searching for dominant strategies.
- **Animation.** Data-driven animation, from motion matching to learned motion models (Holden et al. 2020), produces fluid movement from motion capture, and is widely used for character locomotion.
- **Content assistance.** Generative models propose textures, variations, names and dialogue drafts for artists and writers to curate. Studios' policies on generated content and on the rights to training data vary and are evolving.
- **Telemetry analysis.** Player modeling, churn prediction and cheat detection (Chapter 13).
- **Upscaling and rendering.** Neural upscaling is now standard on many platforms, outside AI in this book's sense but part of the same toolbox.

## 14.7 Common mistakes

- **Training to win when you need fun.** Shape the reward and constrain the agent, or it will exploit everything.
- **Trusting average accuracy.** A learned policy can be excellent on average and wrong in the rare situations that matter.
- **Letting a model change game state.** Language model outputs are proposals; validate every action against the rules.
- **Training before the rules settle.** Learned behaviour is expensive to redo when mechanics change.
- **Forgetting the runtime budget.** A model that runs well on a development PC may not fit the frame budget on a console or phone.

## 14.8 Summary

Machine learning can produce behaviour that is hard to describe and strategies designers did not imagine, but it is hard to author, predict and debug, optimises its objective rather than fun, and is expensive to retrain. Q-learning learns action values from reward and learned to cross this chapter's arena past a patrolling guard in about 92 percent of episodes; deep RL scales the idea at great cost, as AlphaStar, OpenAI Five and GT Sophy showed. Behavioural cloning learns from demonstrations but fails on situations its data does not cover. Language models enable open conversation but must be grounded, constrained to a strict format, validated against game state and backed by fallbacks. Learning is used most in shipped games for racing opponents, animation, testing, player modeling and content assistance.

## 14.9 Exercises

1. Change the slip probability in the arena from 0.1 to 0.3 and retrain. How does the final success rate change, and does the agent's route change? (Hint: compare which squares the learned policy visits.)
2. Remove the guard's phase from the state (use only the position) and retrain. Why does performance fall?
3. Give the arena a coin worth +3 at (2, 0) that disappears when collected. What must you add to the state for Q-learning to handle it?
4. In the cloning listing, add 50 demonstrations drawn only from situations with health below 30, as DAgger would collect, and measure agreement when badly hurt again.
5. Extend `validate` to reject any line of speech that mentions a place not in a list of known place names, and add a test case for it.
6. Write a one-page design for an LLM-driven merchant in a fantasy game: what the model may do, what it may never do, the action list, the facts it receives, and how you would test it before release.
