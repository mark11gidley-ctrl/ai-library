# Appendix B. Glossary


Terms already defined in the companion book *Cybersecurity Foundations* (such as encryption, hashing and TCP) are not repeated here.

| Term | Meaning |
| --- | --- |
| Allowlist | A list of things explicitly permitted; everything else is denied or flagged. |
| ASR rules | Attack Surface Reduction rules in Microsoft Defender that block risky behaviours such as Office applications starting child processes. |
| ATT&CK | MITRE's public knowledge base of adversary tactics and techniques, identified by IDs such as T1059.001. |
| auditd | The Linux audit daemon, which records system calls and file accesses matching configured rules. |
| Baseline | A documented secure configuration, or a record of normal behaviour, against which changes are compared. |
| BEC | Business email compromise: fraud carried out from or by impersonating a legitimate mailbox. |
| Beaconing | Malware contacting its command-and-control server at regular intervals. |
| Benign true positive | An alert where the rule matched exactly what it was written to find, but the activity was authorised. |
| Blast radius | How much an attacker can reach from one compromised account or machine. |
| Body file | The Sleuth Kit's text format of file timestamps, turned into a timeline by `mactime`. |
| Chain of custody | The documented history of an evidence item's collection, storage and handling. |
| CloudTrail | AWS's service that records API calls made in an account. |
| Compensating control | A control that reduces risk when the normal control, such as a patch, cannot be applied. |
| Conditional Access | Microsoft Entra ID's policy engine that decides how and whether a sign-in is allowed. |
| Containment | Actions that stop an incident spreading or causing further harm. |
| Correlation rule | A detection that matches a pattern across several events, such as failures followed by a success. |
| CSF | The NIST Cybersecurity Framework, organised into the functions Govern, Identify, Protect, Detect, Respond and Recover. |
| CVSS | Common Vulnerability Scoring System, rating a vulnerability's technical severity from 0 to 10. |
| Detection engineering | Designing, testing, deploying and maintaining detections as a disciplined, code-like process. |
| DMARC | An email authentication policy that tells receivers what to do with mail failing SPF and DKIM alignment. |
| Dwell time | The time between an attacker's first malicious activity and its detection. |
| ECS | Elastic Common Schema, a standard set of field names for log events. |
| EDR | Endpoint detection and response: agents that record endpoint activity and can isolate machines. |
| Egress filtering | Controlling outbound network traffic, not only inbound. |
| EPSS | Exploit Prediction Scoring System, estimating the probability that a vulnerability is exploited in the next 30 days. |
| Eradication | Removing every trace of an attacker's access and tools. |
| EVE JSON | Suricata's structured JSON event output (alerts, flows, DNS, HTTP and more). |
| False positive | An alert on activity that does not match what the rule intended to detect. |
| Forensic image | A bit-for-bit copy of a storage device, including unallocated space. |
| Hardening | Reducing a system's attack surface by removing, disabling and restricting what is not needed. |
| Hunting hypothesis | A specific, testable statement about attacker activity that a hunt sets out to confirm or rule out. |
| IaC | Infrastructure as code: cloud and server configuration written as files, such as Terraform. |
| Immutable backup | A backup that cannot be changed or deleted until its retention period ends, even by administrators. |
| Incident commander | The person who coordinates an incident response and makes or escalates decisions. |
| IOC | Indicator of compromise: an observable such as a hash, domain or IP address linked to malicious activity. |
| KEV | CISA's Known Exploited Vulnerabilities catalog. |
| KRBTGT | The Active Directory account whose key signs Kerberos tickets; reset twice after domain compromise. |
| LAPS | Local Administrator Password Solution: unique, rotated local admin passwords for each Windows machine. |
| Lateral movement | An attacker moving from one compromised system to others. |
| Living off the land | Attacker use of legitimate built-in tools, such as PowerShell or certutil, to avoid detection. |
| MDR | Managed detection and response: an external provider that monitors, investigates and often contains threats. |
| MTTD / MTTR | Mean time to detect and mean time to respond (or recover); report medians and outliers too. |
| NSM | Network security monitoring: collecting and analysing network traffic for signs of intrusion. |
| Order of volatility | Collecting the most short-lived evidence first, as set out in RFC 3227. |
| Phishing-resistant MFA | Authentication, such as FIDO2 security keys, that cannot be relayed through a fake site. |
| Playbook | A documented, step-by-step response to a specific type of incident. |
| Purple teaming | Attack simulation and defenders working together, checking detection for each technique. |
| Pyramid of Pain | David Bianco's model ranking indicators by how much pain it causes attackers when defenders use them. |
| Runbook | Instructions for triaging and handling a specific alert. |
| SBOM | Software bill of materials: a list of the components and dependencies in a piece of software. |
| SCP | Service Control Policy: an AWS Organizations guardrail limiting what principals in member accounts can do. |
| Segmentation | Dividing a network into zones with controlled traffic between them. |
| Severity | A rating of an incident's impact and urgency that sets the level of response. |
| Sigma | A vendor-neutral format for writing log detection rules, converted into SIEM queries. |
| SIEM | Security information and event management: a platform that collects, searches and alerts on logs. |
| SOAR | Security orchestration, automation and response: tools that automate enrichment and response steps. |
| SOC | Security operations centre: the team, processes and tools that monitor and respond to threats. |
| SPF / DKIM | Email authentication by sender IP list (SPF) and by cryptographic signature (DKIM). |
| Stacking | Counting how often values occur across many systems to find rare outliers. |
| STRIDE | Threat categories: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. |
| Suricata | An open-source network intrusion detection and prevention engine. |
| Sysmon | A free Microsoft Sysinternals tool that logs detailed Windows activity such as process creation. |
| Tabletop exercise | A discussion-based walk-through of an incident scenario to test plans and decisions. |
| TAP / SPAN | A hardware device (TAP) or switch feature (SPAN) that copies network traffic to a sensor. |
| Tiering | Separating administrative accounts by the sensitivity of the systems they manage. |
| Timestomping | Changing file timestamps to hide when a file was created or modified. |
| Triage collection | A quick, scripted collection of the most useful volatile and system data from a live machine. |
| Volatility | The open-source memory forensics framework; also, how quickly evidence disappears. |
| Write blocker | A device that lets an analysis computer read a disk while preventing any writes to it. |
| YARA | A pattern-matching language for identifying files, used to classify malware and hunt. |
| Zeek | An open-source network analysis framework that writes detailed protocol logs. |
