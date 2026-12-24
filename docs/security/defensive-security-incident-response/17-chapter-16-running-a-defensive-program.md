# Chapter 16. Running a Defensive Program


The previous chapters covered techniques. This one is about turning them into a program: deciding what to protect first, organising people and processes, measuring whether things are getting better, testing yourself before attackers do, and explaining all of it to the people who fund it. Whether you are the first security hire at a small company or an analyst wondering why your SOC works the way it does, these are the ideas that separate a collection of tools from a defence that improves year after year. Two worked examples, both run for this book, show how to measure detection coverage and alert quality.

## 16.1 Frameworks: borrowing a structure

You do not need to invent a program's structure. Three frameworks are widely used, and they complement each other:

- **NIST Cybersecurity Framework (CSF) 2.0**, published in February 2024, organises security outcomes into six functions: **Govern**, **Identify**, **Protect**, **Detect**, **Respond** and **Recover**. Govern, new in version 2.0, covers strategy, roles, policy and supply-chain risk. The CSF says *what* outcomes to achieve, not how, which makes it a good map for describing your program to leadership.
- **CIS Critical Security Controls v8.1** list 18 controls with specific safeguards, grouped into three Implementation Groups. Implementation Group 1 (IG1), 56 safeguards, is described as essential cyber hygiene and is the right starting point for a small organisation.
- **ISO/IEC 27001:2022** specifies a certifiable information security management system: the governance, risk assessment and continual improvement process around your controls, with a catalogue of 93 controls in its Annex A. Organisations pursue it when customers or regulators want independent assurance.

A practical approach: use CIS IG1 as your first technical checklist, the CSF functions to report progress, and ISO 27001 if and when you need certification. The defensive chapters of this book map onto the CSF roughly as follows: hardening and secure development to Protect, logging, detection, monitoring and hunting to Detect, incident response and forensics to Respond, and recovery planning to Recover.

## 16.2 Start from risk, not from tools

A common failure is to buy tools first and ask what they protect later. Start instead with four questions:

1. **What matters most?** The systems and data whose loss would hurt the organisation badly: customer data, payment systems, the production environment, the identity system that controls everything else.
2. **Who is likely to attack, and how?** For most organisations: criminal groups using phishing, stolen credentials and exposed vulnerabilities, ending in ransomware or fraud. Threat intelligence (Chapter 8) refines this for your sector.
3. **Where are we weakest?** An honest assessment against a framework, plus what recent incidents and tests revealed.
4. **What would most reduce the risk for the effort?** Usually the basics: asset inventory, MFA everywhere (phishing-resistant for administrators), patching of internet-facing systems (Chapter 9), good backups that attackers cannot delete, EDR on endpoints, and central logging.

Write the answers down as a short risk register with an owner for each risk, and revisit it at least quarterly.

## 16.3 Organising security operations

**Who watches the alerts?** Three common models:

| Model | Suits | Trade-offs |
| --- | --- | --- |
| In-house SOC | Large organisations, or those with strict data or regulatory needs | Full control and context; expensive, and covering 24 hours a day, 7 days a week needs at least five or six analysts per seat on rotation |
| Managed detection and response (MDR) or managed security service provider (MSSP) | Small and medium organisations | Round-the-clock coverage at lower cost; the provider lacks your business context, so agree clearly who contains what and how fast |
| Hybrid | Many mid-sized organisations | Provider covers nights and first triage; your team handles investigation, tuning and response |

Whichever you choose, someone internal must own detection quality, incident response and the relationship with any provider. Outsourcing monitoring does not outsource accountability.

**Tiers and their limits.** Traditional SOCs use tiers: tier 1 triages alerts, tier 2 investigates, tier 3 hunts and engineers detections. Tiering can trap junior analysts in repetitive triage and lead to burnout. Many teams now rotate people between triage, detection engineering and hunting, and automate repetitive enrichment (looking up an IP's reputation, a user's manager, a host's owner) with security orchestration, automation and response (SOAR) tools or simple scripts, so people spend their time on judgement.

**Runbooks.** Every alert rule should have a short runbook: what the alert means, how to triage it, what the common benign causes are, and when to escalate (Chapter 6). Runbooks make triage consistent and let new analysts contribute quickly.

## 16.4 Managing detections as a portfolio

Detections are code that ages. Systems change, attackers adapt, and rules that were precise last year flood the queue this year. Manage them as a portfolio with two regular checks.

**Worked example: coverage of priority techniques.** Coverage asks: for the techniques most likely to be used against us, do we have a detection, and has it been tested? This script reads a list of priority techniques (from threat intelligence), the Sigma rules and their tests from Chapter 6, and an inventory of other detections from Chapters 2, 7 and 15 with how each was tested:

```python
#!/usr/bin/env python3
"""coverage.py: which priority ATT&CK techniques do our detections cover, and are they tested?

Inputs: a CSV of priority techniques (from threat intelligence, Chapter 8), a folder of Sigma rules
(tags like attack.t1059.001), the Sigma test file from Chapter 6, and a CSV of other detections
(audit rules, IDS signatures, scripts) with the evidence that they were tested.
A detection for a parent technique (T1110) counts for a sub-technique (T1110.001) and vice versa.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import yaml


def related(a, b):
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def load_detections(rules_dir, tests_file, other_csv):
    tested_rules = set((yaml.safe_load(open(tests_file)) or {}).keys())
    dets = []
    for path in sorted(Path(rules_dir).glob("*.yml")):
        for doc in yaml.safe_load_all(open(path)):
            if not doc or "title" not in doc:
                continue
            techs = [t.split(".", 1)[1].upper() for t in doc.get("tags", []) if t.startswith("attack.t")]
            dets.append({"name": doc["title"], "techs": techs,
                         "tested": f"rules/{path.name}" in tested_rules})
    for row in csv.DictReader(open(other_csv)):
        dets.append({"name": row["name"], "techs": row["techniques"].split(";"),
                     "tested": bool(row["tested"].strip())})
    return dets


def main(priority_csv, rules_dir, tests_file, other_csv):
    dets = load_detections(rules_dir, tests_file, other_csv)
    by_tactic = defaultdict(lambda: [0, 0, 0])
    print(f"{'technique':<11}{'name':<40}{'status':<20}detections")
    for p in csv.DictReader(open(priority_csv)):
        hits = [d for d in dets if any(related(p["technique"], t) for t in d["techs"])]
        if not hits:
            status = "NOT COVERED"
        elif any(d["tested"] for d in hits):
            status = "covered, tested"
        else:
            status = "covered, untested"
        counts = by_tactic[p["tactic"]]
        counts[0] += 1
        counts[1] += bool(hits)
        counts[2] += status == "covered, tested"
        names = "; ".join(d["name"] for d in hits[:2]) + (f" (+{len(hits) - 2})" if len(hits) > 2 else "")
        print(f"{p['technique']:<11}{p['name'][:38]:<40}{status:<20}{names}")
    print(f"\n{'tactic':<22}{'priority':>9}{'covered':>9}{'tested':>8}")
    tot = [0, 0, 0]
    for tactic, (n, cov, tst) in by_tactic.items():
        print(f"{tactic:<22}{n:>9}{cov:>9}{tst:>8}")
        tot = [tot[0] + n, tot[1] + cov, tot[2] + tst]
    print(f"{'total':<22}{tot[0]:>9}{tot[1]:>9}{tot[2]:>8}   "
          f"({100 * tot[1] // tot[0]}% covered, {100 * tot[2] // tot[0]}% covered and tested)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
```

```text
$ python3 coverage.py priority_techniques.csv rules tests.yml other_detections.csv
technique  name                                    status              detections
T1566.001  Spearphishing attachment                NOT COVERED         
T1078      Valid accounts                          covered, tested     SSH Password Login From an External Address
T1110      Brute force                             covered, tested     SSH Brute Force Followed by Successful Login; SSH Password Login From an External Address
T1558.003  Kerberoasting                           covered, tested     Kerberos Service Ticket Requested With RC4 Encryption
T1003.001  LSASS memory dumping                    NOT COVERED         
T1204.002  User runs a malicious file              covered, tested     Office Application Spawns a Command Shell
T1059.001  PowerShell                              covered, tested     Office Application Spawns a Command Shell; PowerShell Started With an Encoded Command (+1)
T1053.003  Cron job                                covered, tested     auditd key persistence
T1136.001  Local account created                   covered, tested     auditd key identity
T1543.002  Systemd service                         covered, tested     auditd key persistence
T1027      Obfuscated commands                     covered, tested     PowerShell Started With an Encoded Command
T1021.001  Remote desktop                          NOT COVERED         
T1071.001  Command and control over web protocols  covered, tested     Suricata sid 9000002 PowerShell user agent; beacon_detect.py
T1048      Exfiltration over another protocol      covered, tested     Suricata sid 9000003 long DNS label
T1486      Data encrypted for impact               NOT COVERED         

tactic                 priority  covered  tested
initial-access                2        1       1
credential-access             3        2       2
execution                     2        2       2
persistence                   3        3       3
defense-evasion               1        1       1
lateral-movement              1        0       0
command-and-control           1        1       1
exfiltration                  1        1       1
impact                        1        0       0
total                        15       11      11   (73% covered, 73% covered and tested)
```

Four priority techniques have no detection at all: spearphishing attachments, LSASS memory dumping, remote desktop lateral movement and ransomware encryption. Those are the next detection engineering tasks, probably in that order of likelihood. But read the "covered" rows with suspicion too. T1027, obfuscated commands, shows as covered and tested because of the PowerShell encoded-command rule, yet Chapter 15's purple-team check showed the same technique going unseen on Linux. A tick against a technique ID says that *some* detection exists for *some* form of it on *some* platform. Add a platform column to your inventory and count coverage per platform, and treat any coverage figure as a prompt for questions, not a score to maximise. MITRE's ATT&CK Navigator can colour a matrix from the same data for presentations.

**Worked example: alert quality.** Quality asks: which rules are worth the analyst time they consume? This script reads an export of closed alerts with their disposition and triage time (the data here is synthetic, generated by `make_alerts.py`, listed in Appendix D):

```python
#!/usr/bin/env python3
"""alert_quality.py: per-rule alert volume, precision and analyst time, with a suggested action.

Input: an export of closed alerts with columns rule, disposition (true_positive,
benign_true_positive or false_positive) and triage_minutes.
A benign true positive means the rule matched what it was written for, but the activity was
authorised (an administrator running an encoded script, say). It is a tuning target, not a rule bug.
"""
import csv
import statistics
import sys
from collections import defaultdict


def suggest(n, tp, btp, days):
    precision = tp / n
    per_day = n / days
    if tp == 0 and n >= 30:
        if btp > n / 2:
            return "fix the cause or exclude it: matches are authorised activity"
        return "rewrite or retire: no true positives"
    if precision < 0.05 and per_day >= 2:
        return "tune: high volume, low precision" + ("; mostly benign, add exclusions" if btp > n / 2 else "")
    if precision < 0.2:
        return "review: precision below 20%"
    return "keep"


def main(path, days=90):
    days = int(days)
    rows = defaultdict(list)
    for r in csv.DictReader(open(path)):
        rows[r["rule"]].append(r)
    print(f"{'rule':<50}{'alerts':>7}{'/day':>6}{'TP':>5}{'prec.':>7}{'hours':>7}  suggestion")
    total_hours = wasted = 0
    for rule, alerts in sorted(rows.items(), key=lambda kv: -len(kv[1])):
        n = len(alerts)
        tp = sum(a["disposition"] == "true_positive" for a in alerts)
        btp = sum(a["disposition"] == "benign_true_positive" for a in alerts)
        minutes = [int(a["triage_minutes"]) for a in alerts]
        hours = sum(minutes) / 60
        total_hours += hours
        wasted += sum(int(a["triage_minutes"]) for a in alerts if a["disposition"] != "true_positive") / 60
        print(f"{rule[:49]:<50}{n:>7}{n / days:>6.1f}{tp:>5}{tp / n:>7.0%}{hours:>7.1f}  {suggest(n, tp, btp, days)}")
    print(f"\n{sum(map(len, rows.values()))} alerts, {total_hours:.0f} analyst hours in {days} days; "
          f"{wasted:.0f} hours ({wasted / total_hours:.0%}) went on alerts that were not true positives")


if __name__ == "__main__":
    main(*sys.argv[1:])
```

```text
$ python3 alert_quality.py alerts.csv
rule                                               alerts  /day   TP  prec.  hours  suggestion
PowerShell Started With an Encoded Command            610   6.8    7     1%   64.9  tune: high volume, low precision; mostly benign, add exclusions
Impossible Travel Sign-in                             240   2.7   12     5%   67.0  review: precision below 20%
Kerberos Service Ticket Requested With RC4 Encryp      95   1.1    0     0%   24.8  fix the cause or exclude it: matches are authorised activity
Antivirus Detection Not Cleaned                        48   0.5   38    79%    8.6  keep
New Inbox Forwarding Rule to External Domain           21   0.2    7    33%    6.3  keep
Office Application Spawns a Command Shell              14   0.2    4    29%    7.0  keep
SSH Brute Force Followed by Successful Login            6   0.1    3    50%    3.5  keep

1034 alerts, 182 analyst hours in 90 days; 164 hours (90%) went on alerts that were not true positives
```

Ninety per cent of 182 analyst hours over the quarter went on alerts that were not true positives, and three rules account for most of it:

- **PowerShell encoded command**: almost seven alerts a day, mostly *benign true positives*, meaning the rule matched exactly what it was written to find but the activity was authorised (here, management tools running encoded scripts). Adding precise exclusions for those tools, as Chapter 6 did for SCCM, removes most of the volume without blinding the rule.
- **Kerberos RC4**: no true positives in 90 days, almost all matches authorised. The right fix is usually not to retire the rule but to remove the cause, by moving the legacy service accounts to AES encryption (Chapter 3), after which any remaining RC4 request becomes highly suspicious.
- **Impossible travel**: 5% precision. Typical causes are VPN exit points and mobile networks; enrich the rule with known corporate egress addresses before deciding anything.

The suggestions are prompts for review, never automatic decisions. A rule that fires once a year on a real intrusion can be worth more than all the others combined, so never retire a rule on precision alone without asking what it protects against and whether another detection covers that.

## 16.5 Metrics that matter

Good metrics show whether risk is going down and help you decide what to do next. Bad metrics (number of alerts handled, number of attacks blocked at the firewall) are easy to count and say little about risk.

| Area | Metric | Source in this book |
| --- | --- | --- |
| Exposure | Percentage of internet-facing systems patched within your service level target for known exploited vulnerabilities | Chapter 9 |
| Identity | Percentage of accounts with MFA; percentage of administrators with phishing-resistant MFA | Chapter 3 |
| Visibility | Percentage of assets sending logs to the SIEM; percentage of endpoints with EDR | Chapters 5 and 6 |
| Detection | Priority techniques covered and tested, per platform | Section 16.4 |
| Detection quality | Precision per rule; analyst hours on non-true-positive alerts | Section 16.4 |
| Response | Median and outlier times to detect, contain and recover; who or what detected each incident | Chapter 13 |
| Resilience | Percentage of critical systems with tested restores in the last quarter | Chapter 13 |
| People | Phishing report rate (reports divided by simulated phishing emails delivered), not just click rate | Section 16.7 |

Report trends over time, not single numbers, and pair each metric with a target and an owner. When a metric improves, ask whether risk actually fell or people learned to game the measure.

## 16.6 Testing yourself

Waiting for real incidents to find weaknesses is expensive. Test regularly, in increasing order of realism and cost:

- **Tabletop exercises** walk a team through a scenario in a meeting room or video call. They test decisions, communication and plans, not technology, and they are cheap enough to run every quarter.
- **Purple-team exercises** pair attack simulation with defenders watching in real time, as in Chapter 15 but on production-like systems with agreed scope. Each technique ends with "did we see it, and if not, why not?".
- **Penetration tests** have specialists find and exploit vulnerabilities within an agreed scope and time. The sister books in this series cover how testers work, which helps defenders get value from a test.
- **Red-team exercises** emulate a real adversary against the whole organisation, often unannounced to defenders, to test detection and response end to end. They suit mature programs; without the basics in place, a red team simply confirms what you already know.

All offensive testing needs written authorisation from someone entitled to give it, an agreed scope and rules of engagement, and a way to stop the test immediately.

**Running a tabletop.** Choose a realistic scenario (ransomware and business email compromise are good first choices), invite the people who would really be involved, including legal, communications and an executive, and prepare four to six *injects*: new pieces of information revealed one at a time. For example:

| Time | Inject | Questions for the group |
| --- | --- | --- |
| Monday 07:40 | The help desk reports several users cannot open files on the shared drive; file names end in `.locked` | Who is called first? Who declares an incident, and at what severity? |
| 08:15 | EDR shows the same encryption process on 40 servers, including a backup server | What do we isolate, and who authorises disconnecting sites? |
| 09:30 | A ransom note threatens to publish stolen HR data in 72 hours | Who decides about notification and law enforcement? What do we tell staff? |
| 11:00 | A journalist emails asking for comment | Who speaks for us, and what do they say? |
| Day 2 | Backups from 10 days ago are clean, but restoring everything will take a week | Which services come back first, and how do we run the business meanwhile? |

Assign a facilitator who does not play and a note-taker. Afterwards, produce actions with owners and dates, exactly as for a real incident's lessons-learned review (Chapter 13).

## 16.7 People

Technology is only as good as the people using it, and security teams are often small and stretched.

**Roles** you will meet in defensive teams: SOC analyst, incident responder, detection engineer, threat hunter, threat intelligence analyst, digital forensic analyst, security engineer (who builds and runs the tools), cloud security engineer, vulnerability management analyst, and security architect. Small teams combine several of these in each person.

**Avoiding burnout.** Alert fatigue, night shifts and the stress of incidents wear people down. Protect your team by tuning noisy detections (Section 16.4), automating repetitive work, rotating on-call fairly with real time off afterwards, running blameless reviews, and recognising the invisible work of preventing incidents.

**Security awareness** for the whole organisation works best when it is short, frequent and practical, and when reporting is easy and rewarded. Measure how many people report a suspicious email, and how quickly, not just how many click; one fast report can let the SOC remove a phishing campaign from every inbox before most people see it.

**Careers.** Entry routes into defensive security include help desk and system administration roles, SOC analyst positions and internships. Practical evidence of skill matters most: a lab notebook (Chapter 15), write-ups of hosted investigations, detection rules you have written and tested, and contributions to open-source security projects. Certifications can help you get past hiring filters; common defensive ones include CompTIA Security+ and CySA+, Blue Team Level 1 (BTL1), Microsoft's SC-200, and the GIAC certifications GCIH (incident handling), GCIA (intrusion analysis) and GCFA (forensics). Choose them for what you want to learn, and check current content and prices yourself, since both change.

## 16.8 Budget and the business case

Leaders fund what they understand. Speak in terms of risk to the business, not technology:

- **Tie requests to specific risks.** "Our backups can be deleted by anyone with domain administrator rights; a ransomware attack could stop operations for weeks. Immutable backup storage costs X per year and removes that risk" is far stronger than "we need a better backup product".
- **Show options.** Present doing nothing, a minimum option and a recommended option, each with cost and the risk it leaves.
- **Use your own data.** Incident metrics, coverage gaps, test findings and near misses make risks concrete.
- **Count people and time.** Tools need people to run them; a SIEM nobody tunes or watches is an expensive log archive.

A one-page quarterly report works well: top risks and their trend, the metrics from Section 16.5, incidents and what they taught, progress on last quarter's actions, and decisions or funding needed.

## 16.9 A first-year plan for a small organisation

If you are starting from little, this sequence follows the risk logic above. Adjust it to what you find.

| When | Focus |
| --- | --- |
| Days 1 to 30 | Asset and account inventory; MFA for email, remote access and administrators; check that backups exist, are offline or immutable, and restore; identify internet-facing systems and patch the worst |
| Days 31 to 90 | EDR on all endpoints; central logging of identity, email, endpoint and firewall events; an incident response plan with contacts and a severity scale; first tabletop |
| Months 4 to 6 | Hardening baselines for Windows and Linux (Chapters 2 and 3); vulnerability scanning with service level targets; decide between in-house monitoring and MDR |
| Months 7 to 9 | Detection engineering for priority techniques with tests; runbooks; secure development basics for in-house software (Chapter 10); cloud configuration checks (Chapter 11) |
| Months 10 to 12 | Purple-team exercise; restore test of a critical system; review metrics and risks; plan year two |

## 16.10 Closing thoughts

Defence is never finished, and that is not failure. Attackers need one gap; defenders need layers, visibility, practised response and the habit of learning from every incident, test and near miss. If you take one idea from this book, take the loop that runs through every chapter: decide what matters, make it harder to attack, make sure you would see an attack, practise responding, and measure honestly whether it is working. Then do it again, a little better each time.

## Key points

- Borrow structure: CIS Controls IG1 as a first checklist, NIST CSF 2.0 functions for reporting, ISO 27001 when certification is needed.
- Start from the organisation's most important assets and likely attacks, not from tools.
- Outsourcing monitoring to an MDR provider can work well, but accountability and business context stay inside.
- Manage detections as a portfolio: measure coverage of priority techniques per platform, and alert quality per rule.
- Choose metrics that track risk, report trends with owners and targets, and beware metrics that are easy to game.
- Test yourself with tabletops, purple teams, penetration tests and, when mature, red teams, always with written authorisation.
- Protect your people from burnout, and make the business case in the language of business risk.

## Exercises

1. **(E)** Map each of these activities to a NIST CSF 2.0 function: restoring a server from backup, tuning a SIEM rule, keeping an asset inventory, approving the security policy, enforcing MFA.
2. **(E)** Why is "number of attacks blocked by the firewall" a poor metric for leadership? Suggest a better one for the same concern.
3. **(M)** Add a `platform` column to `priority_techniques.csv` (allowing one technique to appear once per platform) and to the detection inventory, and change `coverage.py` to count coverage per platform. Does T1027 still show as covered on Linux?
4. **(M)** Extend `alert_quality.py` to report the median time to triage per rule and to flag rules whose true positives took longer than four hours to be picked up. Why might a rule with good precision still be a problem?
5. **(M)** Write a tabletop scenario with five injects for a business email compromise in which a supplier's bank details were changed and a payment has already been sent.
6. **(H)** Write a one-page business case asking for immutable backup storage for a 200-person company, using the structure in Section 16.8. Include doing-nothing, minimum and recommended options, and state which risks each option leaves.
