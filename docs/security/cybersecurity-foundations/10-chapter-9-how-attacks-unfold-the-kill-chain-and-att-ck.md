# Chapter 9: How attacks unfold: the kill chain and ATT&CK


Real intrusions are not single events. They are campaigns of many steps, spread over hours, days or months, and each step leaves traces and offers defenders a chance to intervene. This chapter introduces the two models security teams use to describe that sequence, the Cyber Kill Chain and MITRE ATT&CK, and walks through a realistic ransomware intrusion step by step to show where it could have been stopped.

## 9.1 Attacks are chains

In Chapter 1 we noted that defenders have an advantage: an attacker must succeed at every step, while a defender needs to break only one. That idea only becomes useful when you can name the steps. Doing so lets a team ask precise questions. Which steps can we prevent? Which can we detect, and how quickly? Where would an attacker who got past our email filter be stopped next? If our antivirus failed, what would notice? Models of the attack sequence turn the vague goal of “being secure” into a map of specific opportunities.

## 9.2 The Cyber Kill Chain

In 2011, researchers at Lockheed Martin borrowed the military idea of a “kill chain”, the sequence of steps needed to strike a target, and applied it to intrusions. Their **Cyber Kill Chain** has seven stages:

| Stage | What the attacker does | Example defender actions |
| --- | --- | --- |
| 1. Reconnaissance | Researches the target: staff, email formats, technologies, exposed systems | Limit public information; monitor your own internet exposure |
| 2. Weaponisation | Builds the attack: a malicious document, an exploit, a phishing site | Mostly invisible to the defender; threat intelligence on attacker tooling |
| 3. Delivery | Sends it: email, malicious website, USB drive, exploit against an exposed service | Email filtering, web filtering, patching exposed services |
| 4. Exploitation | Triggers code execution through a vulnerability or a user’s action | Patching, exploit mitigations, user awareness, application control |
| 5. Installation | Installs malware or a backdoor for persistence | EDR, application allowlisting, least privilege |
| 6. Command and control | Establishes a channel to control the compromised system | Egress filtering, DNS and proxy monitoring |
| 7. Actions on objectives | Steals data, encrypts systems, sabotages, moves on to other targets | Segmentation, data loss prevention, backups, detection and response |

The kill chain’s strength is its simplicity: it is easy to explain to a board and it emphasises that early stages are the cheapest place to stop an attack. Its weaknesses are that it is shaped around malware delivered from outside, it compresses everything after the first foothold into one final stage, and it fits poorly with attacks that use stolen credentials and no malware at all, or that start from inside, as insider threats and cloud account takeovers do.

## 9.3 MITRE ATT&CK

**MITRE ATT&CK** (Adversarial Tactics, Techniques and Common Knowledge) is a free, continuously updated knowledge base of how real attackers behave, built from public reports of actual intrusions. It has become the common language of threat intelligence, detection engineering and red teaming. ATT&CK is organised in three levels, often abbreviated **TTPs**:

- **Tactics**: the attacker’s goal at a given step, the “why”. For example, Credential Access.
- **Techniques** and **sub-techniques**: how the goal is achieved. For example, OS Credential Dumping (T1003), with sub-techniques for specific methods.
- **Procedures**: the specific way a particular group or malware family implements a technique, documented with references.

ATT&CK has separate matrices for enterprise IT (Windows, macOS, Linux, cloud, network devices, containers and more), mobile platforms and industrial control systems. As of December 2026, the Enterprise matrix has 15 tactics ([MITRE ATT&CK Enterprise tactics](https://attack.mitre.org/tactics/enterprise/)):

| ID | Tactic | The attacker is trying to |
| --- | --- | --- |
| TA0043 | Reconnaissance | gather information to plan the operation |
| TA0042 | Resource Development | set up infrastructure, accounts and tools |
| TA0001 | Initial Access | get into the network |
| TA0002 | Execution | run malicious code or commands |
| TA0003 | Persistence | keep their foothold across reboots and password changes |
| TA0004 | Privilege Escalation | gain higher permissions |
| TA0005 | Stealth | hide their actions and blend in with normal behaviour |
| TA0112 | Defense Impairment | break or blind security tools, logging and pipelines |
| TA0006 | Credential Access | steal account names and passwords |
| TA0007 | Discovery | learn about the environment |
| TA0008 | Lateral Movement | move through the environment |
| TA0009 | Collection | gather data of interest |
| TA0011 | Command and Control | communicate with compromised systems |
| TA0010 | Exfiltration | steal data |
| TA0040 | Impact | manipulate, interrupt or destroy systems and data |

Older books and training materials show 14 tactics, with a single tactic called Defense Evasion where the current matrix has Stealth and Defense Impairment. MITRE split it because hiding from defenders and actively breaking their tools are different goals that call for different detections. Technique identifiers also change occasionally as the knowledge base is reorganised, so always check the live site.

The tactics are not a strict sequence. Attackers return to Discovery after each move, establish persistence at several points and may skip tactics entirely. Under each tactic sit dozens of techniques; the full Enterprise matrix lists several hundred techniques and sub-techniques.

Organisations use ATT&CK in four main ways:

1. **Threat intelligence.** Reports describe attacker groups in ATT&CK terms, so a defender can see exactly which techniques a group known to target their industry uses.
2. **Detection coverage.** Teams map their detections and controls onto the matrix to find gaps: “we detect credential dumping on workstations but not on servers.” Free tools such as the ATT&CK Navigator help colour in the matrix.
3. **Adversary emulation.** Red teams and purple teams (Chapter 12) plan exercises that reproduce a real group’s techniques, then check whether defences responded.
4. **Common vocabulary.** Analysts, vendors and managers can describe the same behaviour precisely.

MITRE also publishes **D3FEND**, a matching knowledge base of defensive techniques, and **ATLAS**, which applies the ATT&CK approach to attacks on machine-learning and AI systems.

## 9.4 Indicators and the Pyramid of Pain

Defenders search for evidence of attacks using **indicators of compromise (IOCs)**: observable artefacts associated with known malicious activity, such as a file hash, an IP address or a domain used by an attacker. IOCs are easy to share and to search for, but attackers can change most of them trivially.

In 2013 David Bianco described the **Pyramid of Pain**, which ranks indicator types by how much pain it causes an attacker when defenders detect and block them:

| Level (bottom to top) | Example | Pain to the attacker when blocked |
| --- | --- | --- |
| Hash values | SHA-256 of a malware file | Trivial: recompile or change one byte |
| IP addresses | A command-and-control server address | Easy: move to another server |
| Domain names | `update-check.example` | Simple: register another domain |
| Network and host artefacts | A distinctive URL pattern or registry key | Annoying: must change their tools’ behaviour |
| Tools | A specific credential-dumping program | Challenging: must find or build a new tool |
| TTPs | Dumping credentials from memory at all | Tough: must change how they operate |

The lesson is to detect behaviour, not just artefacts. A rule that alerts on any process reading the memory of the Windows process that holds credentials catches every tool that does it, including ones nobody has seen yet. This is why modern detection, and ATT&CK, focus on techniques. Some practitioners call behaviour-based signals **indicators of attack (IOAs)**, to contrast them with the after-the-fact artefacts of IOCs.

## 9.5 Reconnaissance: what attackers can learn about you

Attacks start with research, and most of it uses public information, called **open-source intelligence (OSINT)**. From a company’s website, job adverts, social media, professional networking profiles, DNS records, certificate transparency logs, code repositories and breach data, an attacker can often learn:

- staff names, roles and email address formats, which make convincing phishing easy;
- technologies in use (a job advert for “an engineer experienced with our VPN appliance” names the VPN);
- internet-facing systems and subdomains, including forgotten test servers;
- leaked credentials from old breaches of other services;
- organisational details useful for pretexting, such as who approves payments and which suppliers are used.

Defenders should look at themselves the same way. **External attack surface management** means continuously discovering your own internet-facing assets, as an attacker would, and fixing what should not be there. Reducing unnecessary public detail, monitoring certificate transparency logs for new subdomains, and checking breach data for staff credentials are all cheap and effective. Doing this research against other organisations without authorisation can be unethical or illegal even when the information is public; the ethical hacking books cover how professionals scope and authorise reconnaissance.

## 9.6 Worked example: anatomy of a ransomware intrusion

This composite scenario is typical of the human-operated ransomware attacks that dominate incident-response caseloads. An accounting firm with 200 staff is hit. The incident responders reconstruct the timeline from logs, EDR data and forensic images, and record each step with its ATT&CK tactic and technique, plus the control that could have stopped or caught it. Keeping the timeline as data makes it easy to analyse:

```python
"""Map an intrusion timeline to MITRE ATT&CK tactics and find where it could have been stopped."""
from datetime import datetime

TACTICS = ["Reconnaissance", "Resource Development", "Initial Access", "Execution",
           "Persistence", "Privilege Escalation", "Stealth", "Defense Impairment",
           "Credential Access", "Discovery", "Lateral Movement", "Collection",
           "Command and Control", "Exfiltration", "Impact"]

# (time, tactic, technique, what happened, control that could have stopped or caught it)
EVENTS = [
    ("2026-03-02 09:12", "Initial Access", "T1566 Phishing", "Fake invoice email with a link to a file", "Email filtering, user reporting"),
    ("2026-03-02 09:14", "Execution", "T1204 User Execution", "Accountant opens the downloaded file", "Application allowlisting"),
    ("2026-03-02 09:15", "Execution", "T1059 Command and Scripting Interpreter", "Script downloads a remote-access tool", "EDR behaviour rule"),
    ("2026-03-02 09:16", "Persistence", "T1547 Boot or Logon Autostart Execution", "Tool set to start at every logon", "EDR, autorun monitoring"),
    ("2026-03-02 09:20", "Command and Control", "T1071 Application Layer Protocol", "Tool calls home over HTTPS every 5 minutes", "DNS and proxy monitoring"),
    ("2026-03-04 22:40", "Discovery", "T1087 Account Discovery", "Lists domain admins and servers", "Alert on directory enumeration"),
    ("2026-03-04 23:05", "Credential Access", "T1003 OS Credential Dumping", "Steals a cached admin credential from memory", "Credential Guard, EDR"),
    ("2026-03-05 01:10", "Privilege Escalation", "T1078 Valid Accounts", "Logs in with the stolen admin account", "Separate admin accounts, MFA"),
    ("2026-03-05 01:30", "Lateral Movement", "T1021 Remote Services", "Uses remote desktop to reach file servers", "Segmentation, admin tiering"),
    ("2026-03-07 02:00", "Exfiltration", "T1567 Exfiltration Over Web Service", "Uploads 80 GB to a cloud storage site", "Egress monitoring, DLP"),
    ("2026-03-08 03:00", "Defense Impairment", "T1685 Disable or Modify Tools", "Stops antivirus on servers", "Tamper protection, alert on agent loss"),
    ("2026-03-08 03:10", "Impact", "T1490 Inhibit System Recovery", "Deletes shadow copies and online backups", "Immutable, offline backups"),
    ("2026-03-08 03:15", "Impact", "T1486 Data Encrypted for Impact", "Encrypts 40 servers; ransom note left", "Backups and recovery plan"),
]

fmt = "%Y-%m-%d %H:%M"
start = datetime.strptime(EVENTS[0][0], fmt)
for when, tactic, technique, what, control in EVENTS:
    elapsed = datetime.strptime(when, fmt) - start
    print(f"+{elapsed.days}d {elapsed.seconds // 3600:02d}h  {tactic:20} {technique}")
    print(f"{'':10}{what}  [could stop: {control}]")

used = {e[1] for e in EVENTS}
print(f"\nTactics used: {len(used)} of {len(TACTICS)}")
print("Not seen:", ", ".join(t for t in TACTICS if t not in used))
dwell = datetime.strptime(EVENTS[-1][0], fmt) - start
print(f"Time from first click to encryption: {dwell.days} days {dwell.seconds // 3600} hours")
```

Output:

```text
+0d 00h  Initial Access       T1566 Phishing
          Fake invoice email with a link to a file  [could stop: Email filtering, user reporting]
+0d 00h  Execution            T1204 User Execution
          Accountant opens the downloaded file  [could stop: Application allowlisting]
+0d 00h  Execution            T1059 Command and Scripting Interpreter
          Script downloads a remote-access tool  [could stop: EDR behaviour rule]
+0d 00h  Persistence          T1547 Boot or Logon Autostart Execution
          Tool set to start at every logon  [could stop: EDR, autorun monitoring]
+0d 00h  Command and Control  T1071 Application Layer Protocol
          Tool calls home over HTTPS every 5 minutes  [could stop: DNS and proxy monitoring]
+2d 13h  Discovery            T1087 Account Discovery
          Lists domain admins and servers  [could stop: Alert on directory enumeration]
+2d 13h  Credential Access    T1003 OS Credential Dumping
          Steals a cached admin credential from memory  [could stop: Credential Guard, EDR]
+2d 15h  Privilege Escalation T1078 Valid Accounts
          Logs in with the stolen admin account  [could stop: Separate admin accounts, MFA]
+2d 16h  Lateral Movement     T1021 Remote Services
          Uses remote desktop to reach file servers  [could stop: Segmentation, admin tiering]
+4d 16h  Exfiltration         T1567 Exfiltration Over Web Service
          Uploads 80 GB to a cloud storage site  [could stop: Egress monitoring, DLP]
+5d 17h  Defense Impairment   T1685 Disable or Modify Tools
          Stops antivirus on servers  [could stop: Tamper protection, alert on agent loss]
+5d 17h  Impact               T1490 Inhibit System Recovery
          Deletes shadow copies and online backups  [could stop: Immutable, offline backups]
+5d 18h  Impact               T1486 Data Encrypted for Impact
          Encrypts 40 servers; ransom note left  [could stop: Backups and recovery plan]

Tactics used: 11 of 15
Not seen: Reconnaissance, Resource Development, Stealth, Collection
Time from first click to encryption: 5 days 18 hours
```

Several lessons stand out.

**The attack took almost six days.** The time an attacker spends inside before being detected is called **dwell time**. Here the firm had nearly six days in which detecting any one of a dozen steps would have prevented the encryption. Ransomware dwell times have shortened over the years, sometimes to under a day, which makes fast detection and response more valuable still.

**There were thirteen chances to win.** Each line names a control that could have stopped or exposed the attack. Email filtering might have caught the message; an alert user might have reported it; application allowlisting would have blocked the file; EDR would likely have flagged the script and the credential dumping; separate admin accounts with MFA would have made the stolen credential useless; segmentation would have kept remote desktop away from the file servers; egress monitoring would have noticed 80 GB leaving at 2 a.m.; and immutable backups would have made the final step survivable.

**“Not seen” does not mean “did not happen”.** Reconnaissance and resource development happened before the email arrived, outside the firm’s view. Collection probably happened on the file servers, but nothing logged it. Gaps in the timeline are often gaps in visibility, a finding in itself.

**The quiet phase is the opportunity.** Between the first click and the overnight discovery activity two days later, the attacker sat quietly, likely an initial access broker handing over to a ransomware affiliate (Section 1.3). The beaconing every five minutes was the only sign, and it is exactly what network monitoring is designed to find.

Incident responders turn timelines like this into improvement plans, ranked by how many paths each control would break. The companion book on defensive security and incident response covers how such investigations are run.

## 9.7 Other models worth knowing

- The **Unified Kill Chain**, published by Paul Pols in 2017, merges the kill chain and ATT&CK into 18 phases grouped as getting in, getting through and getting out, and covers post-compromise activity in more depth than the original kill chain.
- The **Diamond Model of Intrusion Analysis** (2013) describes every event by four connected features: the adversary, their capability, the infrastructure they use and the victim. Analysts pivot between features, for example from one known piece of infrastructure to other victims it was used against.
- **F3EAD**, **intelligence-driven defence** and similar approaches tie these models to the cycle of collecting intelligence, detecting and responding.

## Exercises

1. Place each of these events in a Cyber Kill Chain stage and an ATT&CK tactic: (a) an attacker buys a domain resembling a supplier’s; (b) a malicious macro runs when a document is opened; (c) a scheduled task is created to rerun malware daily; (d) files are compressed and uploaded to an attacker’s server; (e) an attacker lists file shares on the network.
2. Explain two weaknesses of the Cyber Kill Chain for describing a cloud account takeover using a stolen password, and how ATT&CK handles the same attack.
3. Using the Pyramid of Pain, explain why blocking a malware hash is less valuable than detecting the behaviour of dumping credentials from memory.
4. Look up ATT&CK technique T1078 (Valid Accounts) on the ATT&CK website. List the tactics it belongs to, and explain why a single technique can serve several tactics.
5. Modify `timeline.py` to print, for each tactic, how many events used it, and to list the controls in order of how early in the timeline they would have acted.
6. In the worked example, suppose the firm had only three controls in place: MFA on admin accounts, egress monitoring and immutable backups. Walk through the timeline and describe how the attack would most likely have played out.
7. Explain why gaps in a reconstructed timeline might reflect missing logs rather than missing attacker activity, and recommend two logging improvements for the firm.
8. List five kinds of public information an attacker could gather about your school, college or workplace, and a way to reduce each.

## Key takeaways

- Intrusions are chains of steps; each step is a chance to prevent or detect the attack.
- The Cyber Kill Chain is simple and emphasises early prevention; MITRE ATT&CK gives a detailed, evidence-based vocabulary of tactics, techniques and procedures.
- ATT&CK’s Enterprise matrix now has 15 tactics, with Stealth and Defense Impairment replacing the older Defense Evasion.
- Detect behaviours (TTPs), not just indicators that attackers can change in seconds.
- Attackers research targets with public information; manage your own external attack surface.
- Timelines mapped to ATT&CK reveal dwell time, missed opportunities and visibility gaps, and turn incidents into improvement plans.
