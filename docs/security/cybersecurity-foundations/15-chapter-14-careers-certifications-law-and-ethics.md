# Chapter 14: Careers, certifications, law and ethics


Cybersecurity is a broad profession with room for people who love code, people who love puzzles, people who love policy and people who love explaining things. This final chapter maps the roles, explains how to build skills and credentials, and sets out the legal and ethical framework that every security professional must work within. That framework is not an afterthought: it is what separates a security professional from a criminal using the same knowledge.

## 14.1 The roles

Security work divides into a few families, with many specialisations.

| Role | What the work involves | Good fit if you enjoy |
| --- | --- | --- |
| SOC analyst | Triage alerts, investigate suspicious activity, escalate incidents (Chapter 12) | Pattern-spotting, fast decisions, varied problems |
| Incident responder and digital forensics | Lead investigations, reconstruct timelines, contain and recover; recover evidence from devices and logs | Detective work under pressure |
| Detection engineer and threat hunter | Build and tune detections; hunt for hidden intruders | Data, queries, thinking like an attacker |
| Threat intelligence analyst | Research adversaries and campaigns; turn findings into defensive advice | Research, writing, geopolitics |
| Penetration tester and red teamer | Attack systems with permission to find weaknesses before criminals do | Breaking things, creativity, persistence |
| Security engineer | Design, build and run security controls: identity, endpoint, network, logging | Building systems that work at scale |
| Cloud security engineer | Secure cloud accounts, platforms and infrastructure as code (Chapter 8) | Automation, cloud platforms |
| Application and product security | Threat model designs, review code, run secure development programmes (Chapter 7) | Software development and design |
| Security architect | Design secure systems and set technical direction across an organisation | Big-picture design, trade-offs |
| Governance, risk and compliance (GRC) | Risk assessments, policies, audits, frameworks and regulation (Chapter 11) | Organisation, writing, business thinking |
| Privacy specialist | Data protection programmes, privacy impact assessments, regulatory compliance | Law, ethics, policy |
| Security awareness and culture | Training, phishing simulations, behaviour change | Teaching, communication |
| OT and ICS security | Protect industrial control systems in power, water, manufacturing and transport | Engineering, physical systems |
| AI security | Secure AI systems and use AI in defence; red-team models and agents | Machine learning and security together |
| CISO and security leadership | Lead the programme, manage risk with executives and the board | Strategy, people, influence |

Many people start in a SOC, IT support, system administration, networking or software development and move into security, carrying valuable experience with them. Others come from law, audit, journalism, the military or the sciences. There is no single entry route.

## 14.2 What employers look for

The ISC2 Cybersecurity Workforce Study, published each December from a survey of thousands of professionals and hiring managers, gives a useful picture. Its 2026 edition found that 95% of security teams had at least one skills need, with AI and machine learning the most frequently cited need, and security operations rising sharply to third place. Hiring managers continued to rank non-technical skills, such as problem-solving, judgement and critical thinking, and teamwork, at the top of their priorities, with AI skills close behind ([ISC2 2026 Cybersecurity Workforce Study](https://www.isc2.org/Insights/2026/12/2026-ISC2-Cybersecurity-Workforce-Study)).

In practice, strong candidates for entry-level roles usually show:

- **Fundamentals**: networking (Chapter 3), operating systems including the Linux command line (Chapter 6), how the web works (Chapter 7) and basic cryptography (Chapter 4).
- **Scripting**: enough Python, PowerShell or Bash to automate tasks and parse logs, as in the examples throughout this book.
- **Hands-on evidence**: labs, capture-the-flag write-ups, projects and home-lab notes that show what you can actually do.
- **Communication**: the ability to explain a technical risk clearly to someone who is not technical, in writing and in person. Every role in Section 14.1 depends on it.
- **Curiosity and integrity**: the habit of digging into why something happened, and the trustworthiness that comes with access to sensitive systems.

## 14.3 Building skills

The best way to learn security is to do it, legally. Some proven approaches:

- **Build a home lab** (Appendix C): a few virtual machines on your own computer, including deliberately vulnerable practice systems, where you can attack, defend and break things safely.
- **Play capture-the-flag (CTF) competitions and training platforms.** picoCTF (aimed at students), OverTheWire’s wargames, TryHackMe, Hack The Box and similar platforms provide legal targets with guided paths from beginner to advanced, for both offence and defence.
- **Work through deliberately vulnerable applications** such as OWASP Juice Shop to practise web security (Chapter 7) on software designed to be attacked.
- **Build defensive projects**: set up a SIEM in your lab, write detections, threat model an app you use, harden a server against a CIS Benchmark.
- **Read and write**: follow incident reports, vendor research and government advisories; write up what you learn in a blog or portfolio. Teaching something is the fastest way to discover what you do not understand.
- **Join the community**: local OWASP chapters, BSides conferences, university societies and online communities welcome newcomers and are where many people find mentors and jobs.
- **Contribute to open source**: documentation, detection rules, tools. It is public evidence of skill and a way to give back.

## 14.4 Certifications

Certifications are not a substitute for skill, but they give structure to learning, help applications pass screening, and are required for some roles, especially in government and defence. A sensible path moves from broad foundations to specialisation.

| Level | Certification | Body | Notes |
| --- | --- | --- | --- |
| Entry | Certified in Cybersecurity (CC) | ISC2 | Foundational concepts; no experience required |
| Entry | Security+ | CompTIA | The most widely recognised entry-level certification; version 8 (SY0-801) launched in November 2026, with the previous version retiring in June 2027 |
| Entry | Google Cybersecurity Certificate and similar course-based certificates | Various | Structured introductory programmes with hands-on labs |
| Intermediate | CySA+, PenTest+ | CompTIA | Security analysis and penetration testing |
| Intermediate | GSEC, GCIH and other GIAC certifications | GIAC (associated with SANS training) | Respected, practical, but expensive |
| Intermediate | Cloud security certifications from AWS, Microsoft and Google | Cloud providers | Valuable for cloud roles |
| Advanced | OSCP | OffSec | A demanding hands-on penetration testing exam |
| Advanced | CISSP | ISC2 | Broad management-level certification; requires five years’ experience across its domains (one year can be waived) |
| Advanced | CISM, CISA | ISACA | Security management, and IT audit |
| Advanced | CCSP | ISC2 | Cloud security, at a level similar to CISSP |

([CompTIA Security+](https://www.comptia.org/en-us/certifications/security/)). Certification details, prices and requirements change, so check each body’s current information. A good rule is to choose certifications for the job you want next, not the one after, and to pair each with hands-on practice so that the credential reflects real ability.

## 14.5 The law

This section gives a general orientation, not legal advice; laws differ between countries and change over time.

**Computer misuse laws.** Almost every country criminalises unauthorised access to computer systems. In the United States, the **Computer Fraud and Abuse Act (CFAA)** of 1986 is the main federal law; in the UK, the **Computer Misuse Act 1990**; in the EU, Directive 2013/40/EU on attacks against information systems sets common standards; and the Council of Europe’s **Budapest Convention** on Cybercrime (2001) coordinates laws and cooperation among dozens of countries. These laws typically cover accessing a system without authorisation, exceeding authorised access, modifying or damaging data, and making or supplying tools for these offences. Intent matters in some offences, but not all: “I was only looking” or “I was trying to help” is not a defence to unauthorised access.

**Authorisation is everything.** The difference between a penetration test and a crime is permission. Professional testing is governed by:

- a **written authorisation** from someone with the authority to grant it, for the specific systems involved (an employee cannot authorise testing of a cloud provider’s infrastructure, and a customer cannot authorise testing of a shared hosting platform);
- a **scope** listing exactly which systems, addresses and applications may be tested, and which may not;
- **rules of engagement** covering dates and times, allowed techniques, how to handle sensitive data found, and who to contact if something breaks or a real intruder is discovered.

Attitudes to good-faith research have softened somewhat: in 2022 the US Department of Justice announced that it would not prosecute good-faith security research under the CFAA, and several countries have discussed reforms to protect researchers. These policies are narrow and are not a licence to test systems without permission. When in doubt, don’t.

**Other relevant law** includes data protection law (Section 11.6), which applies to personal data you encounter during testing or investigations; laws on intercepting communications, which can apply to monitoring network traffic; employment law on monitoring staff; and export controls, which apply to some security tools and cryptography.

## 14.6 Coordinated vulnerability disclosure

What should you do if you find a vulnerability in someone else’s software or service? The accepted approach is **coordinated vulnerability disclosure (CVD)**: report it privately to the vendor or owner, give them reasonable time to fix it (90 days is a common default, adjusted by agreement), and publish details only after a fix is available or the deadline passes, ideally in coordination with them.

The infrastructure for this has matured:

- Many organisations publish a **vulnerability disclosure policy** describing how to report issues and promising not to pursue good-faith researchers who follow it. A `security.txt` file at `/.well-known/security.txt` on a website (RFC 9116) tells researchers where to send reports.
- **Bug bounty programmes**, run directly or through platforms such as HackerOne and Bugcrowd, pay researchers for valid findings within a published scope.
- **CVE Numbering Authorities** assign CVE identifiers (Section 6.6) so that vulnerabilities can be tracked consistently.
- National bodies such as CISA and the UK’s NCSC can help coordinate when a vendor is unresponsive.
- International standards ISO/IEC 29147 and 30111 describe how vendors should receive and handle reports.

If you find a vulnerability by accident, for instance while using a website normally, stop, do not access more data than you already saw, do not keep copies of personal data, and report it through the organisation’s published channel. If there is no channel and you are unsure, seek advice before acting.

## 14.7 Ethics

Security professionals are trusted with access to systems, data and secrets that others cannot see. That trust is the profession’s foundation, and professional bodies codify it. The ISC2 Code of Ethics, for example, has four canons: protect society, the common good, necessary public trust and confidence, and the infrastructure; act honourably, honestly, justly, responsibly and legally; provide diligent and competent service to principals; and advance and protect the profession. ACM, ISACA and other bodies have similar codes.

Ethical questions arise constantly in practice:

- **Privacy.** You may be able to read colleagues’ email in an investigation. Access only what the investigation requires, and handle it with discretion.
- **Dual use.** Tools and knowledge that defend can also attack. Share responsibly, and think about who benefits from what you publish.
- **Honesty about risk.** Neither exaggerate threats to win budget nor play them down to please leaders. Report findings accurately, including your own mistakes.
- **Conflicts of interest.** Recommending a product you have a stake in, or testing a system you designed, needs disclosure.
- **Pressure to cut corners.** Being asked to sign off a risk you believe is unacceptable, or to hide a breach, are moments when the profession’s codes, the law and, where necessary, whistleblowing protections matter.
- **Offensive work.** Even authorised attacks can cause harm: a test that takes down a hospital system or exposes customer data. Care, scope discipline and clear communication are ethical obligations, not just professional ones.

A simple test helps: would you be comfortable explaining what you did, and why, to the people whose systems and data were affected?

## 14.8 Where the field is heading

Several trends will shape security careers over the next decade, and they run through this book:

- **AI on both sides** (Sections 1.7 and 10.11): faster attacks and faster defence, new attack surfaces in AI systems and agents, and changing roles as routine analysis is automated. Professionals who understand both AI and security are in especially high demand.
- **Identity as the perimeter** (Chapter 5): passkeys replacing passwords, and the growing challenge of non-human identities.
- **Post-quantum migration** (Section 4.12): a long, organisation-wide upgrade of cryptography.
- **Regulation and accountability** (Section 11.6): secure-by-design obligations on software makers, incident reporting duties and personal accountability for leaders, creating demand for GRC skills.
- **Operational technology**: as factories, grids and vehicles connect, the line between cyber and physical safety blurs.
- **Fundamentals still win**: whatever the technology, most breaches still come from unpatched systems, phished people and stolen credentials. Doing the basics well remains the most valuable skill of all.

## 14.9 Worked example: a twelve-month plan into the field

Priya works in IT support and wants to become a SOC analyst. A realistic plan:

| Months | Focus | Evidence produced |
| --- | --- | --- |
| 1 to 2 | Fundamentals: work through this book; refresh networking and Linux; learn enough Python to parse logs | Exercise solutions and small scripts on a public code repository |
| 3 to 4 | Build a home lab (Appendix C) with a Windows machine, a Linux server and a free SIEM; collect logs | Lab write-up with diagrams |
| 4 to 5 | Study for and pass an entry-level certification such as Security+ | Certification |
| 5 to 8 | Defensive practice: blue-team rooms on training platforms, write detections for attacks run in the lab, map them to ATT&CK | Blog posts explaining three detections |
| 6 to 9 | Volunteer for security tasks at work: patch reporting, phishing-report triage, access reviews | Real-world experience on the CV |
| 9 to 12 | Join a local security meet-up, enter a beginner CTF as part of a team, and apply for SOC roles, using the portfolio in interviews | Network, references, applications |

By the end, Priya can show rather than tell. In interviews she walks through a detection she wrote, explains why it fires, how she tuned it and what she would do when it alerts. That is the kind of evidence hiring managers remember.

## Exercises

1. Choose two roles from Section 14.1 that interest you. For each, list three skills from this book that the role uses and one you would need to develop.
2. Find a job advertisement for an entry-level security role and map each requirement to a chapter of this book or to a gap in your skills.
3. Explain why written authorisation from the right person is essential before any security test, and give an example where an employee could not legally authorise a test.
4. You notice that changing a number in a website’s URL shows another customer’s order. Describe exactly what you should and should not do next.
5. Look up an organisation’s `security.txt` file (for example, at a large technology company’s website) and summarise what it tells a researcher.
6. Discuss an ethical dilemma from Section 14.7 with a friend or classmate, and write down the arguments on each side and what you would do.
7. Write your own twelve-month plan, in the style of Section 14.9, for the role you want.

## Key takeaways

- Security offers many roles across operations, engineering, offence, governance and leadership; people enter from many backgrounds.
- Employers value fundamentals, scripting, hands-on evidence, communication and integrity; build them through labs, CTFs, projects and community.
- Certifications give structure and open doors; pair them with practice and choose them for your next role.
- Computer misuse laws make unauthorised access a crime; authorisation, scope and rules of engagement define legitimate testing.
- Report vulnerabilities through coordinated disclosure, and follow a professional code of ethics.
- AI, identity, post-quantum cryptography and regulation will shape the field, but fundamentals will keep stopping most attacks.
