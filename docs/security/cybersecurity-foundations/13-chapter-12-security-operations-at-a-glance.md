# Chapter 12: Security operations at a glance


Prevention eventually fails, so every mature security programme also watches for attacks and responds to them. This work is called **security operations**, and it is where many people start their security careers. This chapter is a short tour so that you know how the pieces fit together. The companion book on defensive security and incident response in this library covers every topic here in depth, with hands-on detection engineering, investigations and full incident walkthroughs.

## 12.1 The security operations centre

A **security operations centre (SOC)** is the team, processes and technology that monitor an organisation for threats and respond to them, often around the clock. Large organisations run their own; many smaller ones buy the service from a **managed security service provider (MSSP)** or a **managed detection and response (MDR)** provider. Traditional SOCs are organised in tiers:

| Role | Main work |
| --- | --- |
| Tier 1 analyst | Triage incoming alerts: is this real, is it serious, does it need escalating? |
| Tier 2 analyst or incident responder | Investigate escalated alerts in depth, scope incidents and contain them |
| Tier 3, threat hunter or detection engineer | Hunt for threats that evaded alerts; build and tune detections; reverse-engineer malware |
| SOC manager | Run the team, processes and metrics |

Many modern teams blur the tiers, automate routine triage, and expect analysts to write detections as well as respond to them. AI assistants increasingly summarise alerts, draft investigation queries and propose responses, leaving analysts to verify and decide.

## 12.2 Logs, SIEM and SOAR

Detection starts with data. Useful **log sources** include identity providers and authentication systems, EDR on endpoints, firewalls, proxies and DNS, email security, cloud audit logs (Section 8.5), SaaS audit logs, and application logs. Logs need accurate, synchronised timestamps (Section 3.3), central collection so an attacker cannot erase them from one host, and retention long enough to investigate intrusions discovered months later.

A **security information and event management (SIEM)** platform collects logs from everywhere, normalises them into common fields, stores them for search, and runs **detection rules** that correlate events into alerts. Examples include Splunk, Microsoft Sentinel, Google Security Operations and the open-source Elastic and Wazuh stacks. **Security orchestration, automation and response (SOAR)** tools run **playbooks** that automate repetitive steps, such as enriching an alert with threat intelligence, disabling an account or isolating a host, with an analyst approving risky actions.

## 12.3 Detection engineering

A detection is a rule or model that turns raw events into an alert worth a human’s time. Good detections target behaviours (Section 9.4), are mapped to ATT&CK techniques, are tested against real or simulated attack data, and are tuned to keep false positives low, because analysts drowning in noise miss the real attack, a problem called **alert fatigue**.

Here is a simple behavioural detection for **password spraying** (Section 10.4): one source failing against many different accounts in a short window, especially if it then succeeds. Authentication events, in a common JSON-lines format, are saved as `events.jsonl`:

```text
{"time": "2026-12-22T02:00:01Z", "event": "login_failed", "user": "ana", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T02:00:03Z", "event": "login_failed", "user": "ben", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T02:00:04Z", "event": "login_failed", "user": "carla", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T02:00:06Z", "event": "login_failed", "user": "dev", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T02:00:07Z", "event": "login_failed", "user": "eli", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T02:00:09Z", "event": "login_success", "user": "fay", "src_ip": "198.51.100.23"}
{"time": "2026-12-22T08:15:00Z", "event": "login_failed", "user": "tom", "src_ip": "192.168.10.31"}
{"time": "2026-12-22T08:15:20Z", "event": "login_success", "user": "tom", "src_ip": "192.168.10.31"}
```

```python
"""Detect password spraying: one source failing against many accounts in a short window."""
import json, sys
from collections import defaultdict
from datetime import datetime, timedelta

WINDOW = timedelta(minutes=5)
THRESHOLD = 4                      # distinct accounts failed from one source

events = [json.loads(line) for line in open(sys.argv[1])]
for e in events:
    e["time"] = datetime.fromisoformat(e["time"].replace("Z", "+00:00"))

failures = defaultdict(list)       # src_ip -> [(time, user)]
for e in sorted(events, key=lambda e: e["time"]):
    ip = e["src_ip"]
    if e["event"] == "login_failed":
        failures[ip].append((e["time"], e["user"]))
    recent = [(t, u) for t, u in failures[ip] if e["time"] - t <= WINDOW]
    users = {u for _, u in recent}
    if e["event"] == "login_success" and len(users) >= THRESHOLD:
        print(f"ALERT high: {ip} failed for {len(users)} accounts then logged in as {e['user']} "
              f"at {e['time']:%H:%M:%S} (possible password spray success)")
    elif e["event"] == "login_failed" and len(users) == THRESHOLD:
        print(f"ALERT medium: {ip} failed for {THRESHOLD} different accounts within 5 minutes")
```

```console
$ python3 detect_spray.py events.jsonl
ALERT medium: 198.51.100.23 failed for 4 different accounts within 5 minutes
ALERT high: 198.51.100.23 failed for 5 accounts then logged in as fay at 02:00:09 (possible password spray success)
```

Tom’s single mistyped password in the morning raises nothing; the 2 a.m. spray raises a medium alert, and the success that follows it raises a high one, because `fay`’s account is probably compromised. In a SIEM, the same logic is written in the platform’s query language. Detections can also be written once in **Sigma**, an open, vendor-neutral format for detection rules in YAML that converts to most SIEM languages, which lets teams share detections widely.

## 12.4 Threat intelligence and threat hunting

**Threat intelligence** is information about adversaries, their tools and their targets, used to make better defensive decisions. It ranges from **strategic** (which groups target our sector and why, for leaders) through **operational** (details of a current campaign) to **tactical** (indicators and TTPs for detection). It is shared through industry groups called **ISACs** (information sharing and analysis centres), government agencies such as CISA and the UK’s National Cyber Security Centre, commercial feeds, and standards such as STIX and TAXII for exchanging it automatically. Intelligence is only useful when it leads to action: a new detection, a patch priority, a blocked domain.

**Threat hunting** is the proactive search for attackers who have evaded existing detections. A hunter starts from a hypothesis, often from intelligence or ATT&CK (“a group targeting our sector uses scheduled tasks for persistence; are there unusual scheduled tasks on our servers?”), searches the data, and either finds an intrusion or turns what they learned into a new automated detection.

## 12.5 Incident response

An **incident response (IR)** plan defines how an organisation handles an incident from first sign to final lessons. The classic lifecycle, from NIST Special Publication 800-61, has four phases:

1. **Preparation**: plans, roles, contact lists, tools, logging, training and exercises, all in place before anything happens.
2. **Detection and analysis**: recognising an incident, determining its scope and severity, and documenting evidence.
3. **Containment, eradication and recovery**: stopping the spread (isolating hosts, disabling accounts), removing the attacker’s access and tools, and restoring systems safely, usually from known-good backups.
4. **Post-incident activity**: a blameless review of what happened, what worked and what to improve, feeding back into preparation.

NIST revised SP 800-61 in April 2025 (Revision 3) to align incident response with the six functions of CSF 2.0 (Section 11.5), emphasising that incident response is part of overall risk management rather than a separate discipline. The SANS Institute describes a similar six-step model: preparation, identification, containment, eradication, recovery and lessons learned.

Three practical points matter from day one:

- **Preserve evidence.** Rebooting or wiping a compromised machine destroys the memory and logs investigators need. Isolate it from the network instead, and record what you do.
- **Communicate deliberately.** Incidents involve legal, regulatory, insurance, customer and media communications with deadlines (Section 11.6). Use an out-of-band channel, because attackers may be reading company email.
- **Rehearse.** A **tabletop exercise** walks leaders and responders through a realistic scenario in a meeting room, exposing gaps such as missing contacts, unclear decision rights and untested backups, cheaply and safely.

## 12.6 Testing defences: red, blue and purple teams

Organisations test their defences by attacking them, with permission and clear rules of engagement.

| Activity | What it is |
| --- | --- |
| Vulnerability scanning | Automated tools check systems for known vulnerabilities and misconfigurations |
| Penetration testing | Skilled testers try to exploit weaknesses in a defined scope, such as an application or network, and report what they achieved |
| Red teaming | A longer, goal-based emulation of a real adversary across people, processes and technology, often without most defenders knowing, to test detection and response |
| Blue team | The defenders: SOC, incident responders and the engineers who run controls |
| Purple teaming | Red and blue work together, running attack techniques one at a time and checking whether each is detected, to improve detections quickly |
| Bug bounty and vulnerability disclosure | Outside researchers report vulnerabilities, sometimes for rewards, under published rules |

The ethical hacking books in this library teach the offensive side of these activities. Chapter 14 covers the authorisation and legal framework that separates them from crime.

## 12.7 Measuring security operations

Common metrics include **mean time to detect (MTTD)** and **mean time to respond (MTTR)**, alert volume and the share that are false positives, dwell time in confirmed incidents (Section 9.6), detection coverage mapped to ATT&CK, and patching speed for critical vulnerabilities. Metrics should drive improvement, not become targets that teams game: closing alerts quickly is not the same as handling them well.

## Exercises

1. List six log sources you would collect first for a 500-person company using Microsoft 365, laptops and a cloud-hosted web application, and one attack each would help detect.
2. Explain the difference between a SIEM and a SOAR platform, and give an example playbook.
3. Change `detect_spray.py` so the threshold and window are command-line arguments, and add a rule that alerts when one account fails from more than three different source addresses in ten minutes. What attack does the new rule detect?
4. Why do behavioural detections produce more false positives than indicator matches, and how do detection engineers manage that?
5. Put these incident actions in the order of the NIST lifecycle: restoring a server from backup; writing the lessons-learned report; isolating an infected laptop; buying an EDR product; confirming an alert is a real intrusion.
6. Design a one-hour tabletop exercise for a small company hit by ransomware on a Friday night. List five questions to ask the participants.
7. Explain the difference between penetration testing and red teaming, and when each is appropriate.

## Key takeaways

- Security operations detect and respond to the attacks prevention misses; SOCs can be in-house or bought as MDR.
- Centralised, well-timed, long-retained logs feed SIEM detections and SOAR automation.
- Detection engineering targets behaviours, maps to ATT&CK, and fights alert fatigue through testing and tuning.
- Threat intelligence and hunting find what alerts miss, and turn findings into new detections.
- Incident response follows a prepared lifecycle; preserve evidence, communicate out of band and rehearse with tabletop exercises.
- Red, blue and purple teams test and improve defences; the companion defensive security book and the ethical hacking books go deeper.
