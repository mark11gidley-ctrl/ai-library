# Chapter 6: Computer and browser use


Computer-use agents operate software the way people do: they look at the screen, move a pointer, click and type. This gives them access to every application with a graphical interface, including the many that have no API, at the price of slower, more error-prone and more attackable operation than tool calls.

## 6.1 Two ways to see a screen

A GUI agent needs a representation of the interface and a way to act on it.

| Approach | What the agent sees | How it acts | Strengths | Weaknesses |
| --- | --- | --- | --- | --- |
| Structured (DOM or accessibility tree) | A text tree of elements with roles, labels and reference IDs | `click(ref)`, `type(ref, text)` | Precise, cheap in tokens, robust to visual layout | Not available for every app; trees can be huge or incomplete; misses purely visual information |
| Pixel-based (screenshots) | Images of the screen | `click(x, y)`, keyboard input, scroll | Works on any interface, including canvas apps and remote desktops | Needs strong visual grounding; costly per step; small targets are missed |
| Hybrid | Screenshot plus tree, or a screenshot annotated with numbered marks over elements | Click by mark or by ref | Best of both where available | More engineering |

The *Set-of-Mark* technique overlays numbered labels on interactive regions so a model can say “click 14” instead of predicting coordinates ([Yang et al., 2023](https://arxiv.org/abs/2310.11441)). Specialised GUI models trained on large volumes of interface data, such as CogAgent ([Hong et al., 2023](https://arxiv.org/abs/2312.08914)) and UI-TARS ([Qin et al., 2025](https://arxiv.org/abs/2501.12326)), improved grounding substantially. Frontier general models now ship native computer-use tools: Anthropic released computer use in public beta in October 2024 ([announcement](https://www.anthropic.com/news/3-5-models-and-computer-use)), and OpenAI introduced its Computer-Using Agent with the Operator product in January 2025 ([OpenAI](https://openai.com/index/computer-using-agent/)).

## 6.2 The perception-action loop

A computer-use step looks like any agent step (Chapter 2), with domain-specific details:

1. **Observe.** Take a screenshot (often downscaled to a fixed resolution the model was trained on) and, where available, read the accessibility tree.
2. **Ground.** Map the intended target (“the Submit button”) to a reference or coordinates.
3. **Act.** Issue one primitive action, or a short batch for routine sequences such as filling a form.
4. **Verify.** Take a new observation and confirm the expected change happened. Pages load asynchronously; an agent that clicks and assumes success will drift.

The most common failure modes in practice are clicking before a page has loaded, losing track after a pop-up or modal dialog, mis-grounding small or adjacent targets, and scrolling past the target. Harness-level fixes (waiting for network idle, auto-dismissing cookie banners in the most private setting, re-observing after every action) often help more than a better model.

## 6.3 Benchmarks

| Benchmark | Environment | What it measures | Source |
| --- | --- | --- | --- |
| Mind2Web | Over 2,000 tasks on 137 real websites, offline snapshots | Generalisation of web action prediction | [Deng et al., 2023](https://arxiv.org/abs/2306.06070) |
| WebArena | Self-hosted, functional replicas of e-commerce, forum, code hosting and content management sites | End-to-end task success on realistic web tasks | [Zhou et al., 2023](https://arxiv.org/abs/2307.13854) |
| WebVoyager | Live websites | Multimodal web navigation | [He et al., 2024](https://arxiv.org/abs/2401.13919) |
| OSWorld | Real Ubuntu, Windows and macOS virtual machines with 369 tasks across desktop apps | Open-ended computer tasks with execution-based checking | [Xie et al., 2024](https://arxiv.org/abs/2404.07972) |
| BrowseComp | Live web | Persistent search for hard-to-find facts | [Wei et al., 2025](https://arxiv.org/abs/2504.12516) |

Progress on OSWorld illustrates how quickly the field has moved. At publication in 2024, the best model completed about 12% of tasks against a human baseline of about 72%. By mid-2026, the top verified entries on OSWorld-Verified, a cleaned-up revision of the benchmark, exceeded 80% (figures from a mirror of the OSWorld team’s verified results, [last updated 7 August 2026](https://yutori.com/leaderboards/osworld-verified.md); check the [official leaderboard](https://os-world.github.io/) before citing a number). Passing a benchmark’s human baseline does not mean an agent is as reliable as a careful person on your workflows; Chapter 10 explains why.

## 6.4 When to use computer use

Computer use is the action space of last resort. Prefer, in order: a direct API or MCP server; a structured browser tool working on the DOM; and only then pixel-level control. Computer use is the right choice for legacy desktop applications, sites with no API, testing a user interface as a user would, and tasks that span several applications. Run it inside a dedicated virtual machine or container, never on a machine with personal credentials or unrelated data.

## 6.5 Risks specific to computer use

- **Injection through the screen.** Any text the agent can see is a potential instruction: a web page, an email preview, an image with embedded text, a notification. The agent’s whole field of view is an untrusted input channel.
- **Consequential clicks.** A single click can buy, send, delete or accept terms. Classify actions by consequence and require human approval for irreversible ones (Chapter 11).
- **Credentials.** Never let the agent see or type passwords. Have the human sign in through a takeover mechanism or use scoped tokens and password-manager integrations that fill credentials without exposing them to the model.
- **Bot detection and site terms.** Many sites restrict automated access. An agent must respect those rules; completing a CAPTCHA on a user’s behalf is a decision for the user, not the agent.

## Chapter summary

- GUI agents perceive through accessibility trees, screenshots or both, and act through primitive input events.
- The loop must verify every action; most failures come from timing, pop-ups and grounding errors.
- Computer-use success rates rose from about 12% to above 80% on OSWorld-style benchmarks between 2024 and 2026.
- Use computer use only when no API or structured tool exists, inside an isolated environment, with approval gates on consequential actions.

## Further reading

- Xie et al., [OSWorld](https://arxiv.org/abs/2404.07972).
- Zhou et al., [WebArena](https://arxiv.org/abs/2307.13854).
- Yang et al., [Set-of-Mark Prompting](https://arxiv.org/abs/2310.11441).
- OpenAI, [Computer-Using Agent](https://openai.com/index/computer-using-agent/).
