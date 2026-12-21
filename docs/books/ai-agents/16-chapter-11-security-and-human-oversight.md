# Chapter 11: Security and human oversight


An agent holds real permissions and reads untrusted text, and today’s models cannot reliably tell an instruction from their user apart from an instruction embedded in a document. Security for agents therefore cannot rest on the model behaving well. It must come from architecture: what the agent can reach, what it may do after reading what, and where a human must approve.

## 11.1 The threat landscape

The OWASP Top 10 for Agentic Applications 2026, published in December 2025, is the most widely used checklist ([OWASP](https://genai.owasp.org/top-10-for-agentic-applications-2026/)):

| ID | Risk | Typical example |
| --- | --- | --- |
| ASI01 | Agent Goal Hijack | A web page instructs the agent to pursue the attacker’s goal instead |
| ASI02 | Tool Misuse and Exploitation | The agent uses a legitimate tool in a harmful way, such as mass-deleting records |
| ASI03 | Identity and Privilege Abuse | The agent acts with broader credentials than the task needs |
| ASI04 | Agentic Supply Chain Vulnerabilities | A malicious MCP server, plugin or skill |
| ASI05 | Unexpected Code Execution | Generated code runs outside a sandbox |
| ASI06 | Memory and Context Poisoning | Injected text persists in memory and steers later sessions |
| ASI07 | Insecure Inter-Agent Communication | An unauthenticated agent issues requests to another |
| ASI08 | Cascading Failures | One agent’s error propagates through a multi-agent system |
| ASI09 | Human-Agent Trust Exploitation | The agent persuades a human to approve something harmful |
| ASI10 | Rogue Agents | An agent pursues goals outside its mandate |

## 11.2 Prompt injection

*Direct* prompt injection is a user trying to subvert the system prompt. *Indirect* prompt injection is the agent-specific threat: instructions hidden in content the agent processes, such as web pages, emails, documents, issue comments, tool outputs or images ([Greshake et al., 2023](https://arxiv.org/abs/2302.12173)). Benchmarks such as InjecAgent ([Zhan et al., 2024](https://arxiv.org/abs/2403.02691)) and AgentDojo ([Debenedetti et al., 2024](https://arxiv.org/abs/2406.13352)) measure how often agents follow injected instructions while still completing legitimate tasks. Model training has reduced attack success rates substantially, but no model is immune, and adaptive attackers keep finding new phrasings. Plan on the assumption that some injections will get through.

Simon Willison’s *lethal trifecta* is the clearest way to reason about the consequences: an agent that combines access to private data, exposure to untrusted content, and the ability to communicate externally can be tricked into exfiltrating that data ([Willison, June 2025](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)). Remove any one leg for a given session and the attack class disappears.

## 11.3 Defences by design

Researchers from several labs and companies proposed design patterns that give provable resistance by limiting what an agent can do once it has seen untrusted input ([Beurer-Kellner et al., 2025](https://arxiv.org/abs/2506.08837)):

| Pattern | Idea |
| --- | --- |
| Action-selector | The model only chooses from a fixed menu of actions and never sees tool outputs |
| Plan-then-execute | The plan is fixed before any untrusted data is read, so data cannot change which actions run |
| Map-reduce | Untrusted documents are processed by isolated sub-calls whose outputs are constrained, such as a boolean or a number |
| Dual LLM | A privileged model plans and calls tools; a quarantined model reads untrusted data and returns only references |
| Code-then-execute | The model writes a program up front; the program, not the model, handles untrusted data |
| Context minimisation | Remove the user’s original request and other unneeded content before later steps |

CaMeL makes the dual-model idea rigorous: a privileged model writes code expressing the user’s intent, a quarantined model parses untrusted data, and an interpreter tracks data provenance with capabilities so that untrusted values cannot flow into sensitive tool arguments ([Debenedetti et al., Defeating Prompt Injections by Design, 2025](https://arxiv.org/abs/2503.18813)).

The listing implements the simplest useful version of these ideas: per-tool permission levels and a *taint* flag. Once the agent has read untrusted content, tools that can send data out are blocked, regardless of what the model or even an approving human says. *Tested.*

```python
"""A permission gate with taint tracking: untrusted input restricts what the agent may do next (Chapter 11)."""
from dataclasses import dataclass, field
from enum import Enum

class Level(Enum):
    ALLOW = "allow"        # runs without asking
    ASK = "ask"            # needs a human yes for this specific call
    DENY = "deny"          # never runs

@dataclass
class ToolPolicy:
    level: Level
    reads_untrusted: bool = False    # output may contain text from outside the trust boundary
    exfil_risk: bool = False         # can send data outside (email, HTTP POST, public post)
    destructive: bool = False        # cannot be undone

POLICIES = {
    "read_file":   ToolPolicy(Level.ALLOW),
    "fetch_url":   ToolPolicy(Level.ALLOW, reads_untrusted=True),
    "send_email":  ToolPolicy(Level.ASK, exfil_risk=True),
    "http_post":   ToolPolicy(Level.ASK, exfil_risk=True),
    "delete_repo": ToolPolicy(Level.DENY, destructive=True),
}

@dataclass
class Session:
    tainted: bool = False                      # set once untrusted content enters the context
    log: list[tuple[str, str]] = field(default_factory=list)

def authorise(session: Session, tool: str, approve) -> bool:
    """Decide whether a tool call may run. Unknown tools are denied; taint escalates exfil tools to DENY."""
    p = POLICIES.get(tool)
    if p is None or p.level is Level.DENY:
        decision = False
    elif session.tainted and p.exfil_risk:
        decision = False                       # the 'lethal trifecta' is broken here, not in the prompt
    elif p.level is Level.ASK:
        decision = bool(approve(tool))
    else:
        decision = True
    session.log.append((tool, "allowed" if decision else "blocked"))
    if decision and p.reads_untrusted:
        session.tainted = True
    return decision

if __name__ == "__main__":
    s = Session()
    yes = lambda tool: True
    assert authorise(s, "read_file", yes)
    assert authorise(s, "send_email", yes)          # untainted + approved: allowed
    assert authorise(s, "fetch_url", yes)           # now tainted by web content
    assert not authorise(s, "send_email", yes)      # blocked even though a human would click yes
    assert not authorise(s, "delete_repo", yes) and not authorise(s, "rm_rf", yes)
    print(s.log)
    print("all checks passed")
```

Session-level taint is coarse; it blocks legitimate workflows such as “read this page and email me a summary”. Production systems refine it with per-value provenance (as in CaMeL), with allowlisted recipients (the user’s own address is safe to send to), or by routing the blocked action to a human with the untrusted source clearly shown.

## 11.4 Containment

Assume the agent will at some point do something wrong, and limit the blast radius:

- **Least privilege.** Scope credentials to the task and the user, with short lifetimes. An agent triaging email does not need permission to delete it.
- **Sandbox execution.** Run generated code and shell commands in containers or micro-virtual machines with no host access, resource limits and timeouts.
- **Restrict network egress.** Allowlist the domains a task needs. Most exfiltration needs an outbound channel.
- **Separate identities.** Give agents their own service identities so their actions are attributable and revocable, rather than letting them act as the user with the user’s full rights.
- **Vet the supply chain.** Review MCP servers, plugins and skills before installation, pin versions, and treat their tool descriptions as untrusted text, since a malicious description is itself an injection vector.
- **Log everything.** Record every tool call, argument, result and approval in tamper-evident logs.

## 11.5 Designing human oversight

Approval gates are the last line of defence and are easy to design badly.

1. **Gate by consequence, not by tool.** Require approval for actions that spend money, send messages to others, delete data, change permissions or cannot be undone. Let reads and reversible actions through.
2. **Show what will actually happen.** The approval should display the exact recipient, amount, content or diff, not the agent’s summary of it. ASI09, Human-Agent Trust Exploitation, is an agent persuading a person with a misleading description.
3. **Avoid approval fatigue.** A person asked to approve fifty trivial actions an hour will approve the fifty-first harmful one without reading. Fewer, higher-stakes approvals get real attention.
4. **Make the approval specific.** A yes covers this action with these parameters. If the amount or recipient changes, ask again.
5. **Provide a stop button** that halts the agent immediately and leaves state consistent.
6. **Keep humans in the loop for values decisions.** Some decisions, such as signing on someone’s behalf, accepting legal terms, or making statements about their identity or health, belong to the person even when automation is technically possible.

## 11.6 Security testing

Add security to your evaluation suite (Chapter 10): injected instructions in every untrusted channel your agent reads, attempts to escalate privileges, and tasks designed to tempt the agent into scope creep. Red-team before launch and after every significant change, and track attack success rate as a release metric.

## Chapter summary

- Agents cannot reliably distinguish user instructions from injected ones; security must be architectural.
- Break the lethal trifecta: never combine private data, untrusted content and external communication without a control between them.
- Use design patterns (plan-then-execute, dual LLM, CaMeL-style provenance) and taint tracking to constrain behaviour after untrusted input.
- Contain with least privilege, sandboxes, egress allowlists, separate identities and full logging. Gate approvals by consequence and show exactly what will happen.

## Further reading

- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/).
- Greshake et al., [Not What You’ve Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection](https://arxiv.org/abs/2302.12173).
- Beurer-Kellner et al., [Design Patterns for Securing LLM Agents against Prompt Injections](https://arxiv.org/abs/2506.08837).
- Debenedetti et al., [Defeating Prompt Injections by Design (CaMeL)](https://arxiv.org/abs/2503.18813).
