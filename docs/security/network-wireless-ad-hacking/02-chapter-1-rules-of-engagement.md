# Chapter 1: Rules of engagement


Every other chapter teaches you to break something. This one teaches you when you are allowed to, which is the only thing standing between a career and a conviction. Read it even if you came for the Wi-Fi cracking. Especially then.

## 1.1 Authorisation is the whole job

A penetration test is an authorised simulation of an attack. Strip out the word *authorised* and you have just an attack. The techniques are identical. What changes is that someone with the authority to say yes has said yes, in writing, and has defined exactly what you may touch.

That authorisation does three things at once. It gives you a legal defence, because the owner consented. It protects the owner, because the rules say what you will and will not do to their live systems. And it protects third parties, because it draws a hard line around what is in scope. A test that drifts outside its scope — onto a cloud provider's shared infrastructure, onto a partner company's network, onto a staff member's personal phone — can break the law even though the client hired you.

The person who signs must actually own the risk. A helpful IT manager saying "yeah, go for it" over coffee is not authorisation. The signature has to come from someone with the authority to accept the consequences of the test: a CISO, a system owner, a director, someone who can lawfully consent on the organisation's behalf. If the target is hosted by a third party — a cloud platform, a managed data centre, a SaaS vendor — you often need that third party's permission too, and the major cloud providers publish their own penetration-testing policies that you must follow.

## 1.2 The documents that make it real

Four documents turn an intention into a lawful engagement. You do not need to become a lawyer, but you need to recognise each one.

**The contract or master services agreement** is the commercial and legal backbone. It covers liability, insurance, confidentiality and payment. It is where the limitation of liability lives — the clause that matters enormously the day a test knocks a production server over.

**The scope** is the list of exactly what you may test. It is usually expressed as IP ranges, domain names, URLs, wireless SSIDs or physical locations, plus an explicit list of what is *out* of scope. "The 10.0.5.0/24 subnet and the corp.example.com domain; not the payment system, not anything in the 10.0.9.0/24 range, not the CEO's laptop." Scope is the single most common thing testers get wrong, and getting it wrong is how you end up scanning a hospital you were never hired to touch because it shared an IP block with your client.

**The rules of engagement (RoE)** say *how* you may test. Testing window (dates, and often hours, so you are not crashing the warehouse system during the night shift). Permitted techniques — is social engineering allowed? phishing? physical entry? denial-of-service testing is almost always forbidden. Whether exploitation is allowed or you stop at proof of a vulnerability. Data handling: what you may extract, how you store it, how you destroy it afterwards. And the escalation and emergency-stop procedure: who you phone, day or night, if you find a live breach already in progress, or if your test is causing an outage.

**The authorisation letter**, sometimes called a "get out of jail" letter, is a signed statement that you are permitted to do this work, naming the systems and dates, with the signatory's contact details. You carry it, physically, especially on a physical or wireless engagement, so that when a security guard or a suspicious employee finds you, you can prove within thirty seconds that you are supposed to be there.

**Lab only — but learn the shape now.** You will not sign any of these to practise in your own lab. You sign them with yourself, in effect, by deciding your lab is in scope and nothing else is. But every professional engagement you ever run will stand on these four documents, so meet them here.

## 1.3 The law, in broad strokes

This is not legal advice, and laws differ by country and change over time. But the shape is similar across jurisdictions, and it is worth carrying in your head.

Unauthorised access to a computer system is a criminal offence. The United States prosecutes it under the **Computer Fraud and Abuse Act (CFAA)**, 18 U.S.C. § 1030, which turns on accessing a computer "without authorization" or "exceeding authorized access". The United Kingdom uses the **Computer Misuse Act 1990**, whose section 1 offence is simply causing a computer to perform a function with intent to secure unauthorised access — no damage required. Across the EU, member states criminalise illegal access, illegal interception and illegal system interference under laws implementing **Directive 2013/40/EU**.

Three points follow that beginners underestimate.

First, **intent and damage are often not required**. Under the UK's section 1, the mere act of trying to get in without permission is the crime. You do not have to steal anything or break anything.

Second, **intercepting communications is its own offence**, separate from access. Capturing wireless traffic that is not yours can break wiretapping statutes (in the US, the Wiretap Act) and data-protection law, even if you never crack it. This is exactly why the wireless chapters confine you to your own access point.

Third, **"exceeding authorised access" is a real and slippery line**. Logging into a system you are allowed to use, then poking into areas you are not, can be an offence even though your initial access was legitimate. In a penetration test, the scope document is what keeps you on the right side of this line.

Security research has a complicated relationship with these laws. Good-faith research has sometimes been protected and sometimes prosecuted. The safe posture for everyone reading this book is simple: get permission in writing, stay inside scope, and when in doubt, stop and ask.

## 1.4 Responsible disclosure and bug bounties

Not all legitimate hacking happens under a signed contract. Two other models matter.

**Coordinated disclosure** is the practice of reporting a vulnerability you have found to the owner, privately, and giving them reasonable time to fix it before any public mention. If you stumble on a flaw in software you use, the right move is to find the vendor's security contact — often a `security.txt` file at `/.well-known/security.txt`, or a security page — and report it. Do not test it against their live systems beyond what you accidentally found. Do not demand payment. Do not publish it to force their hand.

**Bug bounty programs** are the one place you can legally test systems you do not own, because the owner has published a standing invitation. Platforms such as HackerOne, Bugcrowd and Intigriti host programs where companies define a scope and rules and pay for valid findings. The scope and rules *are* your authorisation, and they are narrower than people assume: a program may invite testing of `app.example.com` while explicitly forbidding `www.example.com`, forbidding denial-of-service and automated scanning, and forbidding any access to other users' data. Read the policy completely before you touch anything, and treat it with the same seriousness as a contract. It is one.

## 1.5 An ethical spine

Rules tell you what you must not do. Ethics tell you what you should not do even when you could. A few principles hold across every engagement.

- **Minimise harm.** Prefer the gentlest technique that proves the point. You rarely need to actually delete the database to show that you could.
- **Protect the data you touch.** Treat anything you access as confidential. Store evidence encrypted, keep only what you need, and destroy it when the engagement ends per the contract.
- **Stay in scope, always.** The moment something interesting appears outside scope, you stop and report it; you do not follow it.
- **Report honestly.** Do not exaggerate a finding to look clever, and do not quietly drop one because it is embarrassing to explain. The client makes decisions based on your report.
- **Know when to pull the cord.** If you find signs of a real, pre-existing compromise, or your testing starts causing an outage, you invoke the emergency contact immediately. The test is never more important than the business.

## 1.6 What this book will and will not do

This book teaches offensive techniques so you can test defences and build better ones. It deliberately does not do certain things, and it is worth being plain about them, because you should expect the same restraint from yourself.

It does not provide working malware, ready-to-run attack payloads aimed at real targets, or techniques whose only purpose is to evade a specific security product so an intrusion goes unnoticed. Those belong to active criminal operations, not to learning. Where a real tool has an evasion feature, the book explains that the feature exists and how a defender detects its use — because that is the half that makes you better at the job — without turning into a manual for staying hidden on networks you have no right to be on. Every technique is shown against the lab, paired with its detection, and framed by the authorisation that makes it lawful.

If that framing ever feels like it is getting in the way, remember Section 1.1. The framing is the job.

## Exercises

1. Write a one-paragraph scope statement for your own lab: which machines and networks are in scope, and which of your real devices are explicitly out. Keep it; it is your authorisation for the rest of the book.
2. Find the `security.txt` file for two large technology companies. (Try `https://<company>.com/.well-known/security.txt`.) Note how they want vulnerabilities reported.
3. Read the public program policy of one bug-bounty program on HackerOne or Bugcrowd. List three things that are out of scope and two techniques that are forbidden even in scope.
4. Explain, in your own words, why capturing your neighbour's Wi-Fi traffic could break two different laws even if you never crack the encryption.

## Solutions

1. A good statement names specific lab hosts and subnets (for example "the 10.10.0.0/24 lab network and the `lab.local` domain running on my own hypervisor") and explicitly excludes everything else you own: your real home router, your phone, your work laptop, your actual home Wi-Fi except where Chapter 9 permits testing your own AP. The value is in writing down the boundary before you are tempted to cross it.
2. Most large vendors publish one. It typically lists a contact email or a bug-bounty URL, a PGP key, and a disclosure policy link. The point of the exercise is to see that there is an expected, front-door way to report, so you never have to "just test it a bit more" to get someone's attention.
3. Common out-of-scope items: physical attacks, social engineering of staff, denial-of-service, and any subdomain not listed. Common forbidden-in-scope techniques: automated scanning at high rates, accessing or modifying other users' data, and any test that degrades service. The lesson is that an invitation to test is always bounded.
4. Capturing the traffic can breach interception/wiretapping law the instant you record it, regardless of cracking. Separately, once it contains personal data, handling it can breach data-protection law. Cracking the key to read it would add an unauthorised-access offence on top. Three potential offences, none of which require you to *do* anything with what you capture.
