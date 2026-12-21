# Chapter 1: What an agent is


An agent is a system that perceives its environment, chooses actions in pursuit of a goal, and acts, repeatedly, with the choice of next action made by the system rather than fixed in advance. What changed in the 2020s is not the definition but the decision-maker: a general-purpose language model now sits where hand-written planners and narrowly trained policies used to be.

## 1.1 Definitions that hold up in practice

The classical textbook definition is Russell and Norvig’s: an agent is anything that perceives its environment through sensors and acts upon it through actuators, and a *rational* agent selects the action expected to maximise its performance measure given what it has perceived ([*Artificial Intelligence: A Modern Approach*, 4th ed.](https://aima.cs.berkeley.edu/)). Wooldridge and Jennings added four properties that still describe a good agent well: autonomy, reactivity (responding to change), pro-activeness (taking initiative toward goals) and social ability (interacting with other agents and people) ([Wooldridge and Jennings, 1995](https://doi.org/10.1017/S0269888900008122)).

For engineering work, a sharper operational test is more useful. A system is an agent when all three hold:

1. **A goal, not a script.** It is given an objective and must work out the steps.
2. **A loop with feedback.** It observes the result of each action before choosing the next.
3. **Model-chosen control flow.** Which action comes next, and when to stop, is decided at run time by the model, not by branching code the developer wrote.

Anthropic’s widely cited guide draws the same line between *workflows*, where models and tools are orchestrated through predefined code paths, and *agents*, where models dynamically direct their own processes and tool usage ([Building effective agents, December 2024](https://www.anthropic.com/engineering/building-effective-agents)). The distinction matters because the two fail differently: a workflow fails at a known step; an agent can fail anywhere, including by deciding to stop too early or never.

## 1.2 The anatomy of a modern agent

Every agent in this book has the same five parts. Later chapters take each in turn.

| Part | What it does | Chapter |
| --- | --- | --- |
| Policy (the model) | Reads the current context and chooses the next action or final answer | 2 |
| Action space (tools) | The set of operations the agent can perform, each with a typed interface | 3, 6, 7 |
| Memory and context | What the policy sees at each step, and what persists between steps and sessions | 4, 5 |
| Environment | The world the actions change: files, browsers, APIs, other agents, physical objects | 6, 7, 13 |
| Controller (harness) | The code around the model: runs the loop, executes tools, enforces budgets, permissions and stopping rules | 2, 9, 11 |

The harness is the part beginners underrate. Two teams using the same model can see very different results because one has better tool descriptions, context management, error recovery and verification. Most of the engineering in this book is harness engineering.

## 1.3 Degrees of autonomy

Autonomy is a design choice, not a property of the model. Feng, McDonald and Zhang propose five levels defined by the role the human plays: *operator* (the human drives and the agent helps on request), *collaborator*, *consultant*, *approver* (the agent acts and the human signs off on consequential steps) and *observer* (the agent acts alone while the human monitors) ([Levels of Autonomy for AI Agents, 2025](https://arxiv.org/abs/2506.12469)). The same agent can run at different levels for different actions: reading files at observer level, sending email at approver level.

A practical rule follows from this: **grant the lowest autonomy level at which the task is still worth automating, per action type, and raise it only when evaluation data justify it.** Chapter 11 turns this into permission design.

## 1.4 A short history

The idea of software that plans and acts is as old as AI. The line from early planners to today’s language-model agents runs through four eras.

| Era | Representative systems | What it contributed | Why it was limited |
| --- | --- | --- | --- |
| Symbolic planning (1960s to 1990s) | Shakey the robot and the STRIPS planner at SRI ([Fikes and Nilsson, 1971](<https://doi.org/10.1016/0004-3702(71)90010-5>)); belief-desire-intention (BDI) architectures ([Rao and Georgeff, 1995](https://cdn.aaai.org/ICMAS/1995/ICMAS95-042.pdf)) | Explicit goals, actions with preconditions and effects, search over plans, the separation of beliefs, goals and commitments | Required a hand-built world model; brittle when the world did not match it |
| Reactive and behaviour-based (1980s to 1990s) | Brooks’s subsumption architecture ([Brooks, 1986](https://doi.org/10.1109/JRA.1986.1087032)) | Tight perception-action loops, robustness without a full world model | Hard to scale to long-range goals |
| Learned policies (1990s to 2010s) | TD-Gammon; Atari DQN ([Mnih et al., 2015](https://doi.org/10.1038/nature14236)); AlphaGo ([Silver et al., 2016](https://doi.org/10.1038/nature16961)) | Policies learned from reward, superhuman play in closed environments | Each policy narrow to one environment; expensive to train |
| Language-model agents (2021 onward) | WebGPT ([Nakano et al., 2021](https://arxiv.org/abs/2112.09332)); SayCan ([Ahn et al., 2022](https://arxiv.org/abs/2204.01691)); ReAct ([Yao et al., 2022](https://arxiv.org/abs/2210.03629)); Toolformer ([Schick et al., 2023](https://arxiv.org/abs/2302.04761)); Voyager ([Wang et al., 2023](https://arxiv.org/abs/2305.16291)) | A general policy that reads instructions, uses tools it has never seen and explains its reasoning in language | Unreliable over long horizons, vulnerable to injected instructions, costly per step |

The language-model era moved quickly from research to products. Native function calling arrived in commercial APIs in 2023. Agents that operate a graphical computer appeared in public beta in October 2024 ([Anthropic, computer use announcement](https://www.anthropic.com/news/3-5-models-and-computer-use)). The Model Context Protocol, an open standard for connecting agents to tools, was released in November 2024 ([Anthropic announcement](https://www.anthropic.com/news/model-context-protocol)) and moved to vendor-neutral governance under the Linux Foundation’s Agentic AI Foundation in December 2025 ([MCP blog](https://blog.modelcontextprotocol.io/posts/2025-12-09-mcp-joins-agentic-ai-foundation/)). Through 2025 and 2026, coding agents became the first agent category in mass daily use, and the length of task that frontier agents can complete at 50% reliability grew from about one hour in early 2025 to a day or more on METR’s newest task suite by late 2026 ([METR, Q4 2026 update](https://metr.org/blog/2026-11-20-q4-2026-capability-update/)). Chapter 14 examines what that measurement does and does not mean.

Two ideas from the classical era deserve to be relearned. First, STRIPS-style thinking about preconditions and effects is exactly what a good tool description should convey. Second, BDI’s distinction between a desire and a *commitment* is what separates an agent that sticks to a plan from one that is distracted by every new observation. Chapter 2 shows how modern reasoning patterns rediscover both.

## 1.5 When not to build an agent

Agents trade predictability for flexibility. Choose a fixed workflow when the steps are known in advance, the input space is narrow, latency or cost per request must be tightly bounded, or an auditor must be able to predict every action. Choose an agent when the path to the goal depends on what is discovered along the way, the space of inputs is open-ended, and a wrong intermediate step can be detected and corrected. Many strong production systems are workflows with one agentic step inside, which *Building AI Systems* covers in its chapter on tool use.

## Chapter summary

- An agent chooses its own next action in a feedback loop toward a goal; a workflow follows code paths the developer fixed.
- Every agent has a policy, an action space, memory, an environment and a harness. Most quality differences come from the harness.
- Autonomy is set per action type by deciding the human’s role, from operator to observer.
- Language-model agents inherit goals, plans and commitments from symbolic AI and learning from feedback from reinforcement learning.

## Further reading

- Russell and Norvig, [*Artificial Intelligence: A Modern Approach*](https://aima.cs.berkeley.edu/), chapters 2 and 11.
- Wang et al., [A Survey on Large Language Model based Autonomous Agents](https://arxiv.org/abs/2308.11432), 2023.
- Sumers et al., [Cognitive Architectures for Language Agents (CoALA)](https://arxiv.org/abs/2309.02427), 2023.
- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), 2024.
