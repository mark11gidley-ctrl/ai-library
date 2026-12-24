# Chapter 1: What cybersecurity is and the threat landscape


Cybersecurity is the practice of keeping computer systems, the data they hold and the people who rely on them safe from deliberate harm. It is a contest between people: attackers who want something a system protects, and defenders who want to keep it. This chapter introduces the vocabulary the rest of the book uses, the people on the other side, and the numbers that tell us where attacks actually come from.

## 1.1 The six words every security conversation uses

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

## 1.2 A short history in ten incidents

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

## 1.3 Who attacks, and why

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

## 1.4 The attack surface

The **attack surface** is the sum of all the points where an attacker could try to get in or get data out. It has three layers.

- **Digital**: every internet-facing server, web application, API, VPN, email account, cloud service and remote-access tool, plus all the software components inside them.
- **Human**: every person who can be tricked into clicking, typing a password, approving a login or sending money.
- **Physical**: offices, data centres, laptops, phones, USB ports and paper.

The attack surface has grown enormously in the last fifteen years. Cloud services moved data outside the office walls. Remote work put company laptops on home networks. Phones carry the same email and chat as desktops. Internet-of-things devices such as cameras and smart thermostats added computers that are rarely updated. And modern software is assembled from hundreds of open-source packages, each one a potential way in. A large part of practical security is simply knowing what you have, which is why asset inventory is the first category in nearly every framework you will meet in Chapter 11.

## 1.5 Where attacks come from: the numbers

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

## 1.6 Why defence is hard, and why it is winnable

People often describe security as an unfair fight. The attacker needs to find one way in; the defender must close them all. Systems are complex, staff are busy, budgets are limited, and software ships with bugs. All of this is true.

But defenders have advantages too, and good security uses them.

- **Home ground.** Defenders know their own network. An attacker inside it must move through unfamiliar territory, and every step is a chance to be noticed. This is the idea behind detection, covered briefly in Chapter 12 and in depth in the companion book on defensive security.
- **The attacker must succeed many times.** A real intrusion is a chain of steps: get in, stay in, find the valuable data, get it out. Breaking any link stops the attack. Chapter 9 shows this chain in detail.
- **Most attacks are cheap and generic.** Opportunistic attackers move on to easier targets when they meet resistance. Patching, multi-factor authentication and backups defeat most of them.
- **Defenders can prepare.** Attackers improvise; defenders can rehearse.

## 1.7 AI and the threat landscape

AI has become part of both sides of security. Attackers use generative models to write convincing phishing messages in any language, to clone voices and faces for fraud, to speed up finding and exploiting vulnerabilities, and to write malware faster. The 2026 DBIR reported generative AI assisting 15 different attack techniques, and IBM’s 2026 study found AI-enabled breaches had grown 56% in a year. Defenders use the same technology to triage alerts, spot unusual behaviour, review code for flaws and fix vulnerabilities faster.

The principles in this book do not change because of AI. A deepfake voice asking for an urgent payment is still pretexting, and the defence is still a verification process that does not rely on recognising a voice. A vulnerability found by an AI model is still patched the same way. What AI changes is speed: the time between a weakness becoming known and attackers exploiting it at scale keeps shrinking, which makes fast patching and good fundamentals more important, not less.

## 1.8 Worked example: the threat landscape of a small online bakery

Apply the vocabulary to a concrete case. Rosa runs a bakery with eight staff. It sells cakes through a website built on a popular hosted e-commerce platform, takes card payments through the platform’s payment processor, keeps a customer mailing list of 6,000 addresses, and runs its accounts on a cloud accounting service. Staff share two office laptops and use their own phones for email.

**Step 1: list the assets.** The website and its ability to take orders (availability matters most in the run-up to holidays). The customer list (names, emails, addresses, order history). Card payments (handled by the processor, so the bakery never stores card numbers, which is good). The accounts and bank login. The email accounts, because email resets every other password. The laptops. The bakery’s reputation.

**Step 2: name the likely threat actors.** Opportunistic criminals who phish small businesses for email and bank logins. Fraudsters who send fake supplier invoices or impersonate Rosa to ask staff for payments. Ransomware affiliates who encrypt any computer they can reach. A disgruntled former employee who still knows the shared password. Nation-state groups are not a realistic threat here.

**Step 3: find the vulnerabilities.** The two laptops share one account and the password is written on a sticky note. Email accounts have no multi-factor authentication. The former employee who left last month still has a login to the e-commerce platform. Nobody checks whether the laptops have installed their updates. There is no backup of the recipes and order spreadsheets beyond the laptops themselves.

**Step 4: judge the risk.** The highest risks are a phished email account (likely, and it unlocks everything else), payment fraud through a fake invoice (likely, and money sent is hard to recover), and ransomware wiping the only copy of business files (less likely, but very damaging).

**Step 5: choose controls.** Turn on multi-factor authentication for email, the e-commerce platform, the accounting service and the bank. Remove the former employee’s access and give every person their own login. Turn on automatic updates. Back up business files to a cloud service with version history. Agree a rule that any change to supplier bank details is confirmed by phoning a number already on file. Total cost: a few hours and almost no money.

This five-step reasoning is a simple form of threat modelling, and Chapter 2 makes it systematic. Notice that none of the controls is exotic. Most real risk reduction comes from doing ordinary things consistently.

## Exercises

1. For each statement, name the term from Section 1.1 it describes: (a) a laptop running a version of a web browser with a known flaw; (b) a criminal group targeting accounting firms; (c) installing the browser update; (d) the tax records stored on the laptop; (e) a web page crafted to take over that browser version.
2. Explain the difference between a security incident and a data breach, and give one example of an incident that is not a breach.
3. Choose two incidents from the table in Section 1.2 and explain which threat actor type was responsible and what single control might have prevented or limited each one.
4. A friend says, “My business is too small for hackers to bother with.” Using Section 1.3, write a three-sentence reply.
5. List at least eight elements of the attack surface of a typical secondary school, divided into digital, human and physical.
6. The 2026 DBIR found vulnerability exploitation overtook credential abuse as the top initial access vector. Suggest two reasons this might have happened and one caution about reading too much into a single year’s figure.
7. Repeat the five steps of Section 1.8 for a dental practice with three dentists, a receptionist, a booking website and patient records in a cloud practice-management system. Identify the single most important control.

## Key takeaways

- Threats exploit vulnerabilities to harm assets; risk measures likelihood and impact; controls reduce risk. Perfect security does not exist, so the goal is acceptable risk.
- Attackers range from opportunists to nation states. Most attacks are automated and impersonal, so no organisation is too small to be hit.
- The attack surface spans systems, people and places, and it has grown with cloud, remote work and software supply chains.
- Breach data consistently shows unpatched software, phishing and stolen passwords as the main ways in. Fundamentals stop most attacks.
- Defenders have real advantages: home ground, attack chains that can be broken at any link, and time to prepare.
