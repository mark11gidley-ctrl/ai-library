# Chapter 11: Decision-making for strategy games


Strategy game AI controls an entire side: an economy, an army, a map and a long game against an opponent who is trying to win. It cannot be one behavior tree. This chapter describes how strategy AI is layered, builds an influence map for reading the battlefield, and implements Monte Carlo tree search, the search algorithm behind many modern game-playing programs, with a comparison against a perfect player.

## 11.1 Why strategy AI is hard

A real-time strategy (RTS) or 4X game (explore, expand, exploit, exterminate) is harder for AI than an action game in almost every way. The number of possible actions each moment is enormous, because every unit can do something. The consequences of a decision may take many minutes to show: a weak economy at minute five loses the game at minute twenty. Information is incomplete, because the fog of war hides the opponent. And the opponent adapts.

This is why strategy games are where game AI and academic AI meet most often. *StarCraft* became a research platform through competitions and the StarCraft II Learning Environment, culminating in DeepMind's AlphaStar, which reached Grandmaster level in 2019 (Vinyals et al. 2019), and OpenAI Five beat the reigning world champions at *Dota 2* the same year (Berner et al. 2019). Both used enormous amounts of computation and self-play reinforcement learning, which Chapter 14 discusses. Shipped commercial strategy AI uses far cheaper techniques, and usually also some help from the rules.

## 11.2 Layers of command

Commercial strategy AI is almost always hierarchical, mirroring a military chain of command.

1. **Strategic layer** (updated every few seconds to minutes): what is our overall plan? Expand, tech up, defend, attack? Which enemy is the biggest threat? Often a utility system weighing army strength, economy, threats and opportunities, sometimes with scripted "personalities" such as aggressive, builder or turtle.
2. **Operational layer**: which region to attack, where to place a new base, how many units to commit, when to retreat. Influence maps and simple planners live here.
3. **Tactical layer**: how a group of units fights a battle: focus fire, kiting, retreating damaged units, using abilities. Squad techniques from Chapter 10 and utility scoring of targets.
4. **Unit layer**: pathfinding and steering for individual units, usually with flow fields for large groups.

Alongside these sits an **economy manager** that keeps workers busy, balances resource collection and works through a **build order**, a planned sequence of buildings and units for the opening. Opening build orders are often scripted from expert play; later production is driven by what the strategic layer wants and what scouting has revealed.

Each layer passes goals down and reports results up. The interfaces are what matter. A strategic layer that says "take the eastern expansion with about twenty supply of units" can be paired with any operational layer that knows how to do that.

## 11.3 Influence maps

An **influence map** is a grid laid over the game world in which each cell holds a number describing who controls it. Each unit spreads influence around itself, strongest at its position and fading with distance, positive for our side and negative for the enemy's. Adding up all contributions gives a map of the balance of power. Influence maps were documented for games in the early 2000s (Tozour 2001) and remain a standard operational-layer tool.

Two derived quantities are especially useful:

- **Control** is our influence minus theirs. Positive cells are ours, negative cells are theirs, and cells near zero between them form the **frontline**.
- **Tension** is our influence plus theirs. High tension with low control means both sides are strong there: a contested area where battles happen.

```python
# file: influence.py
"""Influence maps: spread each side's strength over a grid, then read the
balance of power to find frontlines, safe ground and contested areas."""
import math


def influence(width, height, units, decay=0.7, max_range=6):
    """units: list of (x, y, strength); positive for us, negative for them.
    Each unit contributes strength * decay**distance within max_range."""
    field = [[0.0] * width for _ in range(height)]
    for ux, uy, strength in units:
        for y in range(max(0, uy - max_range), min(height, uy + max_range + 1)):
            for x in range(max(0, ux - max_range), min(width, ux + max_range + 1)):
                d = math.hypot(x - ux, y - uy)
                if d <= max_range:
                    field[y][x] += strength * decay ** d
    return field


def describe(value, tension, threshold=0.5):
    if tension > 1.2 and abs(value) < 0.5:
        return "x"          # both sides strong here: contested
    if value > threshold:
        return "+"          # ours
    if value < -threshold:
        return "-"          # theirs
    return "."              # nobody's
```

This listing places three of our units on the left and three enemy units on the right. In the drawing, `+` is our ground, `-` is theirs, `x` is contested and `.` is no one's. `A` and `E` mark the units.

```python
# influence_demo.py
from influence import influence, describe

W, H = 30, 10
ours = [(3, 2, 5.0), (4, 7, 5.0), (8, 5, 3.0)]
theirs = [(25, 3, 6.0), (24, 8, 4.0), (16, 4, 3.0)]
mine = influence(W, H, ours)
enemy = influence(W, H, [(x, y, s) for x, y, s in theirs])
rows = []
for y in range(H):
    row = ""
    for x in range(W):
        value = mine[y][x] - enemy[y][x]       # who controls this cell
        tension = mine[y][x] + enemy[y][x]     # how much is going on here
        row += describe(value, tension)
    rows.append(row)
for x, y, _ in ours:
    rows[y] = rows[y][:x] + "A" + rows[y][x + 1:]
for x, y, _ in theirs:
    rows[y] = rows[y][:x] + "E" + rows[y][x + 1:]
print("\n".join(rows))
# Where should we send a scout? The most neutral cell nearest the enemy.
target = min(((abs(mine[y][x] - enemy[y][x]) - 0.01 * x, (x, y))
              for y in range(H) for x in range(W) if mine[y][x] + enemy[y][x] > 0.3))[1]
print("best place to probe the front:", target)
```

Output:

```text
+++++++++....-----------------
+++++++++++..-----------------
+++A+++++++..x----------------
+++++++++++xx------------E----
+++++++++++xx---E-------------
++++++++A+++xx----------------
++++++++++++xx----------------
++++A++++++x..----------------
++++++++++++..----------E-----
++++++++++++....-..-----------
best place to probe the front: (12, 4)
```

The map shows at a glance what would take many lines of code to work out unit by unit: the frontline runs down the middle, it is contested where our forward unit faces their forward unit, and the enemy controls more ground. The listing also asks a typical operational question, where to send a scout, and answers it by choosing the most neutral active cell closest to the enemy.

The same structure answers many other questions. Where is it safe to build? The cells with the most positive control far from the frontline. Where is the enemy weak? Cells with low enemy influence near their buildings. Where should a retreating unit go? Downhill on enemy influence. Games keep several layers for different purposes, such as threat from ranged units, threat from air units, resource value and visibility, and combine them with weights for each question. Updating them a few times per second, not every frame, is usually enough.

## 11.4 Search in turn-based games

Turn-based strategy, board games, card games and puzzle games allow a different approach: look ahead. **Minimax** search explores the tree of possible moves, assuming each player picks the move best for them, and chooses the move that leads to the best outcome under that assumption. **Alpha-beta pruning** skips branches that cannot affect the result and roughly doubles the depth reachable in the same time. *Data Structures and Algorithms* covers game-tree search and pruning; this chapter uses minimax only as a perfect opponent for testing.

Minimax needs an **evaluation function** that scores positions at the depth limit, and writing a good one is hard for complex games. It also struggles when the number of moves per turn is large, because the tree grows too fast. Both problems led to a different kind of search.

## 11.5 Monte Carlo tree search

**Monte Carlo tree search** (MCTS) estimates the value of a move by playing many games to the end at random and counting how often it wins. It does not need an evaluation function, only the rules. It builds a search tree gradually, spending most of its effort on the most promising moves, by repeating four steps:

1. **Selection**: starting from the root, walk down the tree, at each node choosing the child with the best balance of high win rate (exploitation) and few visits (exploration).
2. **Expansion**: when you reach a node with untried moves, add one as a new child.
3. **Simulation**: from the new node, play random moves until the game ends. This random game is called a **playout** or **rollout**.
4. **Backpropagation**: walk back up to the root, updating each node's visit count and win count with the result.

The selection rule most implementations use is UCT, "upper confidence bounds applied to trees" (Kocsis and Szepesvári 2006). For each child it adds the child's win rate to an exploration bonus that grows with the parent's visits and shrinks with the child's own visits: win rate + c times the square root of (log of parent visits / child visits). The constant c, often around 1.4, sets the balance. After the time budget runs out, the move with the most visits is played. Browne et al. (2012) survey the many variants.

```python
# file: mcts.py
"""Monte Carlo tree search with the UCT selection rule.
A game state must provide: player (whose turn, 1 or 2), moves(), play(move)
returning a new state, and winner() returning 1, 2, 0 for a draw, or None."""
import math
import random


class Node:
    __slots__ = ("state", "parent", "move", "children", "untried", "visits", "wins")

    def __init__(self, state, parent=None, move=None):
        self.state, self.parent, self.move = state, parent, move
        self.children = []
        self.untried = list(state.moves())
        self.visits, self.wins = 0, 0.0      # wins from the view of the player who moved here


def uct_child(node, c):
    log_n = math.log(node.visits)
    return max(node.children,
               key=lambda ch: ch.wins / ch.visits + c * math.sqrt(log_n / ch.visits))


def mcts(root_state, iterations, rng, c=1.4):
    root = Node(root_state)
    for _ in range(iterations):
        node = root
        # 1. Selection: walk down fully expanded nodes by UCT.
        while not node.untried and node.children:
            node = uct_child(node, c)
        # 2. Expansion: add one untried move.
        if node.untried:
            move = node.untried.pop(rng.randrange(len(node.untried)))
            child = Node(node.state.play(move), node, move)
            node.children.append(child)
            node = child
        # 3. Simulation: play random moves to the end.
        state = node.state
        while state.winner() is None:
            state = state.play(rng.choice(list(state.moves())))
        result = state.winner()
        # 4. Backpropagation: credit each node from the mover's point of view.
        while node is not None:
            node.visits += 1
            if node.parent is not None:
                mover = node.parent.state.player
                node.wins += 1.0 if result == mover else 0.5 if result == 0 else 0.0
            node = node.parent
    return max(root.children, key=lambda ch: ch.visits).move
```

To test it, here is noughts and crosses with a perfect minimax player for comparison. The game is small enough for minimax to solve completely, so we know that perfect play from both sides always ends in a draw.

```python
# file: tictactoe.py
"""Noughts and crosses as an immutable state, plus a perfect minimax player."""
from functools import lru_cache

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


class TicTacToe:
    def __init__(self, board=(0,) * 9, player=1):
        self.board, self.player = board, player

    def moves(self):
        return [i for i, v in enumerate(self.board) if v == 0] if self.winner() is None else []

    def play(self, move):
        b = list(self.board)
        b[move] = self.player
        return TicTacToe(tuple(b), 3 - self.player)

    def winner(self):
        return _winner(self.board)


@lru_cache(maxsize=None)
def _winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return 0 if all(board) else None


@lru_cache(maxsize=None)
def minimax_value(board, player):
    """+1 if player 1 can force a win from here, -1 if player 2 can, 0 for a draw."""
    w = _winner(board)
    if w is not None:
        return {1: 1, 2: -1, 0: 0}[w]
    values = [minimax_value(TicTacToe(board, player).play(m).board, 3 - player)
              for m in TicTacToe(board, player).moves()]
    return max(values) if player == 1 else min(values)


def minimax_move(state):
    pick = max if state.player == 1 else min
    return pick(state.moves(), key=lambda m: minimax_value(state.play(m).board, 3 - state.player))
```

This listing plays MCTS with three different budgets against a random player, and then against the perfect player, which moves first.

```python
# mcts_vs_perfect.py
import random
from mcts import mcts
from tictactoe import TicTacToe, minimax_move

def match(first, second, games, rng):
    score = {"first wins": 0, "second wins": 0, "draws": 0}
    for _ in range(games):
        state, players = TicTacToe(), {1: first, 2: second}
        while state.winner() is None:
            state = state.play(players[state.player](state, rng))
        score[{1: "first wins", 2: "second wins", 0: "draws"}[state.winner()]] += 1
    return score

rng = random.Random(5)
random_player = lambda s, r: r.choice(s.moves())
perfect = lambda s, r: minimax_move(s)
for n in (10, 100, 2000):
    bot = lambda s, r, n=n: mcts(s, n, r)
    print(f"MCTS({n:>3}) vs random : {match(bot, random_player, 40, rng)}")
    print(f"perfect   vs MCTS({n:>3}): {match(perfect, bot, 20, rng)}")
```

Output:

```text
MCTS( 10) vs random : {'first wins': 36, 'second wins': 4, 'draws': 0}
perfect   vs MCTS( 10): {'first wins': 17, 'second wins': 0, 'draws': 3}
MCTS(100) vs random : {'first wins': 38, 'second wins': 0, 'draws': 2}
perfect   vs MCTS(100): {'first wins': 10, 'second wins': 0, 'draws': 10}
MCTS(2000) vs random : {'first wins': 38, 'second wins': 0, 'draws': 2}
perfect   vs MCTS(2000): {'first wins': 0, 'second wins': 0, 'draws': 20}
```

With only 10 playouts per move, MCTS already beats a random player almost every time, but the perfect player beats it in most games. With 100 playouts it draws half its games against perfect play. With 2,000 playouts it never loses: it has found perfect play from random simulations alone, with no knowledge of the game except its rules. That budget is a fraction of a second here; it took under three seconds to play all the games in the listing.

MCTS has properties that suit games well:

- **Anytime**: stop it whenever the frame budget runs out and it returns its best move so far, and more time gives better play. This makes difficulty easy to tune by budget.
- **No evaluation function** is needed, though adding domain knowledge to the playouts, such as preferring sensible moves over random ones, improves it greatly.
- **Large branching factors** are manageable because UCT concentrates on good moves.

It is used for card games, board games, turn-based strategy and tactical decisions. Hidden information needs extensions such as **determinization**, which samples possible versions of the hidden state and searches each, or information-set MCTS, which searches over what a player actually knows (Browne et al. 2012). DeepMind's AlphaGo combined MCTS with neural networks that replaced random playouts with learned evaluations and guided selection with a learned policy, and beat the world's best Go players (Silver et al. 2016).

## 11.6 Cheating, handicaps and fairness

Strategy AI has long been helped by the rules. Common forms are seeing through the fog of war, receiving bonus resources, or acting at superhuman speed. Some help is often necessary for the AI to compete at higher difficulties, and players broadly accept resource bonuses at hard levels if they are disclosed. They resent visible cheating, such as an AI that always attacks the base you left undefended though it cannot have scouted it, because it breaks the game's rules in a way they can see.

Two good practices follow. Make the AI honest about information wherever possible, by giving it a fog-of-war knowledge model and making it scout, as Chapter 9 recommends for perception generally. And where handicaps are used, make them explicit in the difficulty description. Limiting actions per minute and reaction times, as AlphaStar's designers did to make its play comparable with humans (Vinyals et al. 2019), is also a way to make AI play feel fair.

## 11.7 Common mistakes

- **One giant decision system.** Strategy needs layers with clear interfaces, each updating at its own rate.
- **Recomputing influence every frame.** A few times a second is enough.
- **Ignoring the economy.** Armies come from economies. An AI that fights well but builds badly loses.
- **Perfect information.** A strategy AI that never scouts but always knows feels like cheating.
- **Fixed build orders forever.** Scripted openings are fine; the AI must adapt once it learns what the opponent is doing.

## 11.8 Summary

Strategy AI controls a whole side and is organised in layers: strategic, operational, tactical and unit, plus an economy manager. Influence maps spread each side's strength over a grid; control locates frontlines and safe ground, and tension locates contested areas. Turn-based games can use search: minimax with alpha-beta for small games with good evaluations, and Monte Carlo tree search, which needs only the rules, scales to large branching factors, and gives better play with more time. MCTS reached perfect noughts and crosses in this chapter's experiment with 2,000 playouts per move. Handicaps help AI compete but should be honest and disclosed.

## 11.9 Exercises

1. Add a fourth enemy unit to the influence demo in the middle of our territory, representing a raid. How does the map change? Write a function that finds enemy-controlled cells surrounded mostly by our cells, which is how a defence manager would detect a raid.
2. Replace exponential decay with linear decay (strength times one minus distance over range). Compare the frontline.
3. Change the UCT constant c to 0.1 and to 5.0, and rerun the MCTS against the perfect player with 100 playouts. Explain the results.
4. Implement Connect Four (7 columns, 6 rows) with the same state interface and play MCTS with 200 playouts against MCTS with 2,000. How often does the stronger player win?
5. Write an alpha-beta minimax for noughts and crosses and count how many positions it evaluates for the opening move compared with plain minimax.
6. Design, on paper, the strategic layer for a small RTS with three unit types and two resources, as a utility system. List the actions, the considerations for each and the curves you would start with.
