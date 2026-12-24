# Chapter 12. Incident Response: Preparation, Detection and Analysis


Every organisation will have security incidents. What separates a bad week from a business-ending crisis is mostly decided before the incident starts: whether there is a plan, whether people know their roles, whether the logs exist and whether anyone has practised. This chapter covers preparing for incidents and the first critical phase of handling one: detecting it, deciding how serious it is, and working out what happened. Chapter 13 continues with containment, eradication, recovery and lessons learned.

## 12.1 Incident response frameworks

**NIST SP 800-61 Revision 3** (April 2025) is the most widely used guide. Earlier editions described a four-phase lifecycle: preparation; detection and analysis; containment, eradication and recovery; and post-incident activity. Revision 3 recasts incident response in terms of the six CSF 2.0 functions (Chapter 1): **Govern, Identify and Protect** cover preparation and continuous improvement, while **Detect, Respond and Recover** cover handling an incident. The activities are the same; the new framing stresses that incident response is part of overall risk management, not a separate silo. The **SANS** model (Preparation, Identification, Containment, Eradication, Recovery, Lessons learned) is also common, and **ISO/IEC 27035** is the international standard.

This book uses the familiar phases as chapter structure because they map to what responders actually do in order:

| Phase | Key question | Chapter |
| --- | --- | --- |
| Preparation | Are we ready? | 12 |
| Detection and analysis | What is happening, and how bad is it? | 12 |
| Containment | How do we stop it spreading? | 13 |
| Eradication and recovery | How do we remove the attacker and get back to normal? | 13 |
| Post-incident activity | What do we learn and change? | 13 |

A few definitions matter. An **event** is any observable occurrence. A **security incident** is an event that actually or potentially jeopardises the confidentiality, integrity or availability of systems or data, or violates policy. A **breach** usually means confirmed unauthorised access to data, and often carries legal notification duties. Use the words carefully in writing: calling something a "breach" too early can trigger legal consequences.

## 12.2 Preparation: the incident response plan

An incident response plan should be short enough that people read it. It answers:

1. **Scope and authority.** What counts as an incident, and who may declare one, isolate systems, shut down services or engage outside help without further approval.
2. **Roles.** Who does what (Section 12.3), with named primary and backup people and out-of-hours contacts.
3. **Severity levels** and what each triggers (Section 12.4).
4. **Communication**: internal escalation, executives, legal, communications team, customers, regulators, law enforcement, insurers.
5. **Playbooks** for common incident types (Section 12.5).
6. **Evidence handling**: how to preserve and document evidence (Chapter 14).
7. **External support**: incident response retainer, cyber insurer's panel firms, legal counsel, forensic specialists, and when to call them.
8. **Post-incident review** and how the plan is updated.

Store the plan, contact lists and playbooks somewhere that will still work if your main systems are down or compromised: printed copies, an offline store, or a separate cloud account. Ransomware that encrypts the file server holding the incident response plan is a classic and avoidable failure.

Preparation also means **having the capability**: central logging with enough retention (Chapter 5), endpoint detection and response that can isolate hosts and collect data remotely, forensic tools and storage ready to use, accounts for responders pre-created, and out-of-band communication (a separate chat or phone bridge) in case email and chat are compromised.

## 12.3 Roles

| Role | Responsibilities |
| --- | --- |
| Incident commander (incident manager) | Owns the response; sets priorities; makes or escalates decisions; runs the cadence of updates. Does not do hands-on analysis. |
| Technical lead | Directs investigation and containment; assigns analysts; owns the technical picture. |
| Analysts and responders | Investigate, collect evidence, contain, eradicate. |
| Scribe | Keeps the incident log: decisions, actions, times, who did what. |
| Communications lead | Internal and external messaging, with legal approval. |
| Legal counsel | Privilege, regulatory and contractual notification, law enforcement contact. |
| Business owner | Decides on business trade-offs (shutting down a system, paying overtime, informing customers). |
| Executive sponsor | Authority for major decisions and resources. |

In a small organisation one person may hold several roles, but keep the incident commander separate from hands-on work whenever possible. Someone has to keep the big picture while everyone else is deep in logs.

## 12.4 Severity levels

A severity scale makes escalation consistent. Base it on impact and scope, not on how alarming the alert sounds:

| Severity | Criteria (examples) | Response |
| --- | --- | --- |
| SEV1 Critical | Widespread ransomware; confirmed theft of sensitive data; compromise of domain admin or cloud org admin; outage of critical services | Incident commander and executives engaged immediately; 24x7 response; consider external IR firm and legal counsel; regulatory clocks may start |
| SEV2 High | Confirmed compromise of a server or privileged account, contained to a limited scope; malware on several machines | IR team engaged within an hour; management informed; working-hours plus on-call |
| SEV3 Medium | Single compromised workstation or user account with no sign of spread; successful phishing with credentials changed quickly | Handled by SOC or IR during working hours |
| SEV4 Low | Blocked attacks; policy violations; suspicious activity under investigation | Normal SOC process |

Severity can and should change as you learn more. Re-assess at each update.

## 12.5 Playbooks

A **playbook** is a step-by-step guide for a specific incident type: what to check first, what data to collect, containment options and their trade-offs, who to involve and when. Start with the incident types you are most likely to face:

- Phishing and credential compromise
- Business email compromise (attackers in a mailbox, often redirecting payments)
- Malware on a workstation
- Ransomware
- Compromised cloud credentials (Chapter 11)
- Data exposure or exfiltration
- Insider misuse
- Denial of service
- Compromise of an internet-facing system (web shell, edge-device exploit)

Keep playbooks as checklists, not essays, and test them in tabletop exercises (Chapter 16). Automate the repetitive parts (enrichment, isolation, account disablement) with SOAR where you can, with a human approving disruptive steps.

## 12.6 Detection: where incidents come from

Incidents reach the responders from many sources: SIEM and EDR alerts, threat hunts, users reporting phishing or odd behaviour, IT staff noticing something strange, third parties (a customer, a partner, a security researcher, law enforcement or a government agency), and sometimes the attacker (a ransom note). A surprising number of serious incidents are first reported externally. Make it easy to report: a clear internal address or button, a `security.txt` for outsiders, and an on-call rota that answers.

## 12.7 Triage: the first hour

The first decisions set the course of the incident. Work through these questions quickly, writing down answers and times:

1. **Is it real?** Confirm the activity with a second source if you can (EDR plus network, logs plus a user).
2. **What is affected?** Which hosts, accounts, data and services?
3. **Is it ongoing?** Is the attacker active now, and are they spreading?
4. **What is the potential impact?** Sensitive data, critical services, safety, legal obligations?
5. **What severity is it**, and who needs to know now?
6. **What evidence might we lose?** Volatile data on running machines, logs about to roll over, cloud resources an attacker might delete (Chapter 14 covers order of volatility).
7. **Do we need to act immediately** to stop harm (Chapter 13), or can we observe a little longer to understand scope?

Open an incident record straight away, even for a suspected incident. A simple template:

```text
Incident ID:        IR-2026-0147
Status:             Open (investigating)      Severity: SEV2 (provisional)
Declared:           2026-12-22 09:41 UTC by A. Analyst
Incident commander: R. Lead               Technical lead: S. Responder
Summary:            PowerShell script downloaded from external IP by WS-040 (10.0.10.40)
                    after macro execution; possible related beacon from 10.0.10.25.
Affected assets:    WS-040, WS-025 (suspected), user j.doe
Indicators:         203.0.113.50 (download), 198.51.100.66:8080 (beacon), update.ps1
Actions log:        (time, who, what, result)
Decisions log:      (time, decision, who decided, why)
Evidence log:       (item, hash, collected by, time, location)
Next update:        11:00 UTC
```

## 12.8 Analysis: building the picture

Analysis answers three questions: **how did they get in, what did they do, and where are they now?** The main tools are the timeline, scoping and pivoting.

**The timeline** is the backbone of every investigation. Gather events from every relevant source, normalise timestamps to UTC (Chapter 5), and order them. Patterns that are invisible in one log become obvious across several. This script merges three of the formats used earlier in this book (normalised SSH events, Suricata alerts and CloudTrail records) into one timeline, with filters for time and text, and optional CSV output for a spreadsheet or report:

```python
#!/usr/bin/env python3
"""timeline.py: merge events from several log sources into one UTC timeline.

Supported inputs (detected by file content):
  ECS-style JSON lines (for example from auth_to_json.py, Chapter 5)
  Suricata EVE JSON (alerts only), Chapter 7
  AWS CloudTrail JSON ({"Records": [...]}), Chapter 11
Usage: python3 timeline.py FILE... [--grep TEXT] [--since ISO] [--until ISO] [--csv out.csv]
"""
import argparse
import csv
import json
from datetime import datetime, timezone


def utc(ts):
    """Parse the timestamp styles these sources use and return an aware UTC datetime."""
    ts = ts.replace("Z", "+00:00")
    if len(ts) > 5 and ts[-5] in "+-" and ts[-3] != ":":      # +0000 -> +00:00
        ts = ts[:-2] + ":" + ts[-2:]
    return datetime.fromisoformat(ts).astimezone(timezone.utc)


def read_cloudtrail(data):
    for r in data["Records"]:
        who = r["userIdentity"].get("userName") or r["userIdentity"]["type"]
        detail = r["eventName"] + (f" ({r['errorCode']})" if r.get("errorCode") else "")
        yield utc(r["eventTime"]), "cloudtrail", who, r["sourceIPAddress"], detail


def read_lines(path):
    with open(path) as f:
        for line in f:
            e = json.loads(line)
            if e.get("event_type") == "alert":                       # Suricata EVE
                yield (utc(e["timestamp"]), "suricata", e["src_ip"], e["dest_ip"],
                       e["alert"]["signature"])
            elif "event" in e and "@timestamp" in e:                 # ECS
                yield (utc(e["@timestamp"]), e["host"]["name"], e.get("user", {}).get("name", ""),
                       e.get("source", {}).get("ip", ""),
                       f"{e['event']['action']} {e['event']['outcome']}")


def read_any(path):
    with open(path) as f:
        first = f.read(1)
        f.seek(0)
        if first == "{":
            try:
                data = json.load(f)
                if "Records" in data:
                    yield from read_cloudtrail(data)
                    return
            except json.JSONDecodeError:
                pass                                                 # JSON lines, not one object
    yield from read_lines(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--grep", help="keep rows containing this text (case-insensitive)")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--csv")
    args = ap.parse_args()

    rows = sorted(row for p in args.files for row in read_any(p))
    if args.since:
        rows = [r for r in rows if r[0] >= utc(args.since)]
    if args.until:
        rows = [r for r in rows if r[0] <= utc(args.until)]
    if args.grep:
        rows = [r for r in rows if args.grep.lower() in " ".join(map(str, r)).lower()]

    for ts, source, actor, addr, detail in rows:
        print(f"{ts:%Y-%m-%d %H:%M:%S}Z  {source:<11} {actor:<15} {addr:<16} {detail}")
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["timestamp_utc", "source", "actor", "address", "detail"])
            w.writerows([[r[0].isoformat(), *r[1:]] for r in rows])
    print(f"\n{len(rows)} events")


if __name__ == "__main__":
    main()
```

Asking "what else happened in the 40 minutes around the first alert?" across all three sources from earlier chapters:

```text
$ python3 timeline.py ssh_events.jsonl eve.json cloudtrail.json \
      --since 2026-12-22T09:00:00Z --until 2026-12-22T09:40:00Z --csv window.csv
2026-12-22 09:02:46Z  web01       pi              198.51.100.23    ssh_login_invalid_user failure
2026-12-22 09:05:00Z  suricata    10.0.10.25      198.51.100.66    BOOK HTTP request with a raw IP address as the Host
2026-12-22 09:14:52Z  web01       ubuntu          198.51.100.23    ssh_login_invalid_user failure
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK HTTP request with a raw IP address as the Host
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK PowerShell script downloaded over plain HTTP
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK Windows PowerShell user agent to external host
2026-12-22 09:30:05Z  cloudtrail  j.chen          203.0.113.200    ConsoleLogin
2026-12-22 09:33:28Z  suricata    10.0.10.31      10.0.20.53       BOOK DNS query with a 40+ character label (possible tunnelling)
2026-12-22 09:35:17Z  web01       oracle          198.51.100.23    ssh_login_invalid_user failure

9 events
```

The merged view puts the internet scanner's background noise, the beacon from `10.0.10.25`, the PowerShell download on `10.0.10.40`, a cloud console login without MFA and the DNS tunnel from `10.0.10.31` side by side. An analyst can now ask the right questions: are the three internal hosts related (same user, same phishing email, same malware)? Is `j.chen`'s MFA-less login from `203.0.113.200` connected, or a coincidence? For serious investigations, dedicated tools build super-timelines from hundreds of artifact types: **Plaso** (`log2timeline`) for disk images and logs, and **Timesketch** for collaborative analysis of large timelines.

**Scoping** finds every affected system and account. Take each indicator you confirm (a hash, an IP address, a domain, a user agent, a file name, a scheduled task name, a compromised account) and search the whole environment for it. Each new finding produces new indicators; repeat until the set stops growing. Use EDR to search endpoints, the SIEM for logs, and DNS and proxy logs for network indicators.

**Pivoting** follows relationships: from a malicious process to its parent and children, from a host to the accounts that logged on to it, from an account to every host it touched, from a domain to every host that resolved it.

Write down what you know, what you suspect and what you do not know, and keep them separate. Investigations go wrong when an early guess hardens into an assumption nobody re-checks.

## 12.9 Communication during an incident

- **Use out-of-band channels** when there is any chance the attacker can read email or chat. Assume they can in any serious intrusion involving identity systems.
- **Set a cadence**: regular, short updates at fixed times (for example every two hours for SEV1) stop people interrupting responders for news.
- **Separate audiences**: technical working channel, management updates (impact, actions, decisions needed, next update) and external communications (approved by legal and communications).
- **Be precise and honest**: say what is confirmed, what is suspected and what is unknown.

## 12.10 Legal and regulatory duties

Many incidents trigger legal obligations with short deadlines, so involve legal counsel early. Examples (check which apply to you):

| Rule | Who it applies to | Duty |
| --- | --- | --- |
| EU GDPR, Article 33 | Organisations processing personal data of people in the EU | Notify the supervisory authority within 72 hours of becoming aware of a personal data breach, unless it is unlikely to result in risk to people |
| EU NIS2 Directive | Essential and important entities in covered sectors | Early warning within 24 hours of becoming aware of a significant incident, notification within 72 hours, final report within one month |
| US SEC rules (Form 8-K, Item 1.05) | US-listed public companies | Disclose a material cybersecurity incident within four business days of determining it is material |
| US HIPAA Breach Notification Rule | Health care entities and business associates | Notify affected individuals without unreasonable delay and no later than 60 days after discovery |
| Contracts and cyber insurance | Varies | Notify customers or insurers within agreed periods; insurers often require using their approved firms |

Clocks often start when you "become aware", so the incident record's timestamps matter. Keep evidence and analysis under legal privilege where your jurisdiction allows, which usually means engaging outside forensic firms through counsel.

## Key points

- NIST SP 800-61r3 frames incident response within CSF 2.0; the practical phases are preparation, detection and analysis, containment, eradication and recovery, and lessons learned.
- Write a short plan with clear authority, roles, severity levels, communication paths and playbooks, and keep it available offline.
- Keep the incident commander out of hands-on work; appoint a scribe and log every action and decision with its time.
- Triage fast: confirm, scope, assess impact, set severity, protect volatile evidence, decide whether to act now.
- Build a UTC timeline across all sources, scope by searching for every indicator, and keep facts, suspicions and unknowns separate.
- Communicate out of band on a fixed cadence, and involve legal counsel early because notification clocks are short.

## Exercises

1. **(E)** What is the difference between a security event, a security incident and a breach? Why does the word you use in an email matter?
2. **(E)** Why should the incident commander avoid doing hands-on analysis?
3. **(M)** Assign a severity from Section 12.4 to each scenario and explain your reasoning: (a) one user entered their password on a phishing site, and the account was disabled 10 minutes later with no logins in between; (b) ransomware notes appear on three file servers; (c) a developer's laptop shows a known infostealer, and the developer has production cloud access.
4. **(M)** Extend `timeline.py` to read the Linux `auth.log` lines directly (reuse the parser from Chapter 5) and the process events from Chapter 8, and produce a merged timeline for host `WS017`.
5. **(M)** Write a one-page playbook (as a checklist) for business email compromise, covering detection signs, first actions, evidence to collect, containment, people to involve and customer communication.
6. **(H)** Draft an incident response plan for a 200-person company following Section 12.2. Keep it under four pages, and include the severity table, roles with backups, and the first-hour checklist.
