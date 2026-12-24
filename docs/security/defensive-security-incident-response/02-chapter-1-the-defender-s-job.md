# Chapter 1. The Defender's Job


Defense starts with knowing what you protect, who might attack it and how. This chapter gives you the mental tools the rest of the book uses: assets, threat models, defense in depth, and the three frameworks almost every security team works with (NIST CSF 2.0, the CIS Controls and MITRE ATT&CK).

## 1.1 What a blue team does

A **blue team** is the group that defends an organisation's systems. In a small company it may be one administrator; in a large one it is several teams. The work falls into five recurring activities:

| Activity | Question | Typical outputs |
| --- | --- | --- |
| Prevent | How do we stop attacks working? | Hardened builds, patching, access control, secure code |
| Detect | How do we notice an attack in progress? | Logging, detection rules, alerts, threat hunts |
| Respond | What do we do once we notice? | Playbooks, containment, investigation |
| Recover | How do we get back to normal? | Backups, rebuilds, lessons learned |
| Improve | How do we get better over time? | Metrics, exercises, new controls |

No defense prevents everything. A mature team assumes some attacks will succeed and invests in detection and response as heavily as in prevention. The phrase you will hear is **assume breach**.

## 1.2 Assets, threats, vulnerabilities and risk

Four words appear in every security conversation. Use them precisely.

- An **asset** is anything of value: data, systems, accounts, reputation, the ability to operate.
- A **threat** is something that could harm an asset: a criminal group, an insider, a fire, a mistake.
- A **vulnerability** is a weakness a threat could use: an unpatched server, a reused password, a missing backup.
- **Risk** combines how likely harm is with how bad it would be.

A simple working formula is **risk = likelihood × impact**, each scored 1 to 5. It is crude, but it forces a conversation about priorities, which is its real value.

**Worked example: ranking risks for a small online shop**

A shop with ten staff runs a web store, uses cloud email and keeps customer data in a hosted database. The team lists its top risks and scores them.

| Risk | Likelihood (1 to 5) | Impact (1 to 5) | Score | First action |
| --- | --- | --- | --- | --- |
| Phishing steals a staff email password | 5 | 4 | 20 | Phishing-resistant MFA on email |
| Ransomware encrypts the office file server | 3 | 5 | 15 | Offline, tested backups |
| Web store plugin has a known vulnerability | 4 | 4 | 16 | Patch process and inventory of plugins |
| Database exposed to the internet by mistake | 2 | 5 | 10 | Cloud configuration checks |
| Laptop stolen from a car | 3 | 2 | 6 | Full-disk encryption |

The ranking makes the first quarter's work obvious: MFA, patching and backups before anything exotic. Most real-world breaches use exactly these ordinary weaknesses.

## 1.3 Threat modelling

**Threat modelling** asks four questions, popularised by Adam Shostack:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

For question 2, two lenses help. **STRIDE** names six kinds of threat against a system: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege. Chapter 10 uses STRIDE on software designs. For a whole organisation, think in terms of **adversaries**: who would attack you, why, and with what skill.

| Adversary | Motive | Typical methods |
| --- | --- | --- |
| Opportunistic criminals | Money | Mass phishing, scanning for known vulnerabilities, ransomware |
| Targeted criminal groups | Money | Business email compromise, extortion, data theft |
| Hacktivists | Publicity | Defacement, denial of service, leaks |
| Insiders | Money, grievance, mistakes | Misusing legitimate access, accidental exposure |
| State-sponsored groups | Espionage, disruption | Long-term stealthy access, supply-chain attacks |

Most organisations face the first two rows every day. Defending well against them is the foundation for everything else.

## 1.4 Defense in depth and zero trust

**Defense in depth** means layering controls so that one failure does not become a breach. A phishing attack might pass the email filter, but phishing-resistant MFA stops the stolen password working, endpoint protection blocks the malware, and network segmentation stops it spreading. Each layer only needs to catch some attacks for the combination to be strong.

Controls are often grouped by type:

- **Preventive** controls stop an attack (a firewall rule, MFA).
- **Detective** controls notice it (an alert on a suspicious login).
- **Corrective** controls limit or repair damage (restoring from backup).
- **Deterrent** and **compensating** controls make attacks less attractive or stand in for a control you cannot apply.

**Zero trust**, described in NIST SP 800-207, removes the idea of a trusted internal network. Every request is authenticated, authorised and checked against device and context, wherever it comes from. In practice zero trust means strong identity, device health checks, least-privilege access per application and good logging. It is a direction of travel, not a product.

## 1.5 NIST Cybersecurity Framework 2.0

The **NIST Cybersecurity Framework (CSF) 2.0**, released in February 2024, organises security outcomes into six functions:

| Function | Purpose | Example outcomes |
| --- | --- | --- |
| Govern (GV) | Set strategy, roles, policy and oversight | Risk strategy agreed, roles assigned, supply-chain risk managed |
| Identify (ID) | Know your assets and risks | Asset inventory, risk assessment |
| Protect (PR) | Safeguard assets | Identity management, training, data security, platform security |
| Detect (DE) | Find attacks and anomalies | Continuous monitoring, adverse event analysis |
| Respond (RS) | Act on detected incidents | Incident management, analysis, reporting, mitigation |
| Recover (RC) | Restore operations | Recovery plan execution, communication |

Govern is new in version 2.0 and sits at the centre: security is a business decision, not just a technical one. The CSF tells you *what* outcomes to aim for, not *how*. Teams use it to describe their current profile, set a target profile and plan the gap.

## 1.6 CIS Critical Security Controls

The **CIS Critical Security Controls** (version 8.1, June 2024) are a prioritised list of 18 controls with specific safeguards. They answer *how*. Safeguards are grouped into three Implementation Groups: IG1 is essential cyber hygiene that every organisation should do (56 safeguards), and IG2 and IG3 add more for larger or higher-risk organisations.

The first controls are the foundation of everything in this book:

1. Inventory and control of enterprise assets
2. Inventory and control of software assets
3. Data protection
4. Secure configuration of enterprise assets and software
5. Account management
6. Access control management
7. Continuous vulnerability management
8. Audit log management

The remaining controls cover email and browser protection, malware defenses, data recovery, network infrastructure, network monitoring, security awareness, service providers, application software security, incident response and penetration testing. If you do not know where to start, start with IG1.

## 1.7 MITRE ATT&CK and D3FEND

**MITRE ATT&CK** is a public knowledge base of attacker behaviour drawn from real incidents. It is organised as a matrix: columns are **tactics** (the attacker's goal at that stage) and cells are **techniques** (how they achieve it), many with **sub-techniques**. The Enterprise matrix has 14 tactics:

Reconnaissance, Resource Development, Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact.

Every technique has an ID. For example, T1059.001 is *Command and Scripting Interpreter: PowerShell* and T1078 is *Valid Accounts*. Defenders use ATT&CK to:

- describe incidents in a shared language,
- map detection coverage and find gaps (Chapter 6),
- plan threat hunts (Chapter 8),
- choose which attacks to simulate in testing (Chapter 15).

ATT&CK is updated about twice a year, so always check the current version at attack.mitre.org.

**MITRE D3FEND** is the defensive counterpart: a catalogue of countermeasure techniques (such as *Multi-factor Authentication* or *Process Spawn Analysis*) linked to the attacker techniques they address. It is useful when you need to explain which controls cover which threats.

## 1.8 The cyber kill chain and the pyramid of pain

Two older models remain useful for thinking.

The **Lockheed Martin Cyber Kill Chain** describes an intrusion as seven stages: reconnaissance, weaponisation, delivery, exploitation, installation, command and control, and actions on objectives. The lesson is that breaking any link stops the attack, and the earlier the better.

David Bianco's **Pyramid of Pain** ranks indicators by how much it hurts an attacker when you detect them:

| Level | Indicator | Cost to attacker to change |
| --- | --- | --- |
| Top | Tactics, techniques and procedures (TTPs) | Very high: they must change how they work |
| | Tools | High |
| | Network and host artifacts | Moderate |
| | Domain names | Low |
| | IP addresses | Very low |
| Bottom | File hashes | Trivial |

Blocking a hash or an IP address is quick and worth doing, but attackers change them in minutes. Detections built on behaviour (TTPs) last much longer. Chapter 6 puts this into practice.

## 1.9 Worked example: a first-year security plan

Return to the online shop from Section 1.2. With one part-time security person, a sensible first year, mapped to the CSF and CIS IG1, looks like this:

| Quarter | Focus | CSF function | CIS controls |
| --- | --- | --- | --- |
| Q1 | Asset and account inventory; MFA everywhere; password manager | Identify, Protect | 1, 2, 5, 6 |
| Q2 | Patch process; secure baseline builds; backups tested monthly | Protect, Recover | 4, 7, 11 |
| Q3 | Central logging; alerts for the ten most important events | Detect | 8, 13 |
| Q4 | Incident response plan; first tabletop exercise; supplier review | Respond, Govern | 15, 17 |

The plan is boring on purpose. Boring, consistently applied basics stop most attacks.

## Key points

- Defense combines prevention, detection, response and recovery; assume some attacks will succeed.
- Risk is likelihood times impact. Use it to rank work, not as a precise number.
- Defense in depth layers controls so one failure is not a breach; zero trust removes implicit trust in the network.
- NIST CSF 2.0 gives outcomes (Govern, Identify, Protect, Detect, Respond, Recover); CIS Controls give prioritised safeguards; ATT&CK describes attacker behaviour.
- Behaviour-based detections are worth more than hashes and IP addresses because they are harder for attackers to change.

## Exercises

1. **(E)** Classify each as asset, threat or vulnerability: a customer database; an expired TLS certificate; a ransomware group; a shared admin password; a payroll system.
2. **(E)** For each control, name its type (preventive, detective or corrective): MFA; a nightly backup; an alert on 20 failed logins; disk encryption; restoring a deleted file.
3. **(M)** Pick an organisation you know (a school, club or employer). List five risks, score them, and choose the first action for the top two.
4. **(M)** Look up ATT&CK technique T1566 on attack.mitre.org. Name its sub-techniques, one mitigation and one data source you could use to detect it.
5. **(M)** A colleague proposes blocking a list of 500 malicious IP addresses as the team's main defense against a ransomware group. Using the Pyramid of Pain, explain what you would add.
6. **(H)** Write a one-page CSF 2.0 current profile for the online shop in Section 1.2, rating each of the six functions as *not started*, *partial* or *established*, with one sentence of evidence each. Then write the target profile for one year later.
