# Chapter 2: Core principles and threat modelling


A handful of principles let you reason about the security of any system, from a door lock to a cloud platform, without memorising every product and attack. This chapter teaches those principles and then the most practical skill in the field: threat modelling, a structured way of asking what could go wrong before an attacker shows you.

## 2.1 The CIA triad

Almost every security goal is one of three properties, together called the **CIA triad**.

- **Confidentiality**: information is seen only by those allowed to see it. A leaked medical record, an eavesdropped Wi-Fi session and a misconfigured public cloud bucket are confidentiality failures.
- **Integrity**: information and systems are changed only in authorised ways, and changes can be detected. A tampered bank transfer, a defaced website and malware inserted into a software update are integrity failures.
- **Availability**: systems and information are there when authorised people need them. A website knocked offline by a flood of traffic, a hospital locked out of its records by ransomware and a data centre without power are availability failures.

The three often pull against each other, and the right balance depends on the asset. A hospital’s patient records need high confidentiality, but availability matters even more in an emergency: a doctor who cannot see an allergy is a greater danger than one too many people seeing it. A public weather website needs no confidentiality at all, but its integrity matters (nobody should change the forecast) and so does its availability. A good habit is to ask, for every asset, which of the three would hurt most to lose.

Ransomware is a useful case to classify. Encrypting a victim’s files attacks availability. Modern ransomware groups also steal the data first and threaten to publish it, which attacks confidentiality too. That is why backups alone no longer remove the pressure to pay.

## 2.2 Beyond the triad

Three further properties come up often enough to name.

| Property | Meaning | Typical mechanism |
| --- | --- | --- |
| **Authenticity** | You can trust who or what a message or person really is | Digital signatures, certificates, strong authentication |
| **Non-repudiation** | Someone cannot credibly deny having done something | Digital signatures with keys only they hold, tamper-evident logs |
| **Privacy** | Personal information is collected and used only in ways the person would expect and the law allows | Data minimisation, consent, access controls, retention limits |

Privacy and confidentiality overlap but are not the same. A company can keep your data perfectly confidential from outsiders and still violate your privacy by using it for purposes you never agreed to. Chapter 11 covers the privacy laws that make this a legal question as well as an ethical one.

## 2.3 Identification, authentication, authorisation and accounting

Whenever a system decides whether to let someone do something, four separate questions are being answered. Mixing them up causes real vulnerabilities, so keep them apart.

| Step | Question | Example |
| --- | --- | --- |
| **Identification** | Who do you claim to be? | Typing the username `rosa` |
| **Authentication** | Can you prove it? | Entering the right password and approving a prompt on your phone |
| **Authorisation** | What are you allowed to do? | Rosa may edit products but not see payroll |
| **Accounting** (auditing) | What did you do? | A log entry: `rosa changed price of item 112 at 09:14` |

The last three are often shortened to AAA. Many serious web vulnerabilities, including the one at the top of the OWASP Top 10, are authorisation failures in systems with perfectly good authentication: the application checks that you are logged in, but not that the record you asked for is yours. Chapter 5 covers authentication and authorisation in depth, and Chapter 7 shows how they fail in web applications.

## 2.4 Principles of secure design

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

## 2.5 Defence in depth and types of control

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

## 2.6 Zero trust

Traditional networks were built like castles: a strong perimeter firewall, and anything inside trusted by default. That model broke down as staff worked from home, data moved to the cloud and attackers learned to get inside by phishing one employee. Once inside a flat, trusting network, an attacker could reach almost everything.

**Zero trust** replaces location-based trust with continuous verification. NIST Special Publication 800-207, published in 2020, describes its core ideas:

- No implicit trust based on network location. Being on the office network grants nothing on its own.
- Every request to a resource is authenticated and authorised, using the identity of the user, the health of their device and the context of the request.
- Access is granted per session and with least privilege, to a specific resource rather than to a whole network.
- Everything is monitored, and policy adapts to what is observed.

Zero trust is an architecture and a direction of travel, not a product you can buy in one box, despite vendor marketing. In practice it means strong identity (Chapter 5), healthy managed devices (Chapter 6), fine-grained access to applications instead of broad network access, and good logging.

## 2.7 Security, usability and cost

Security is never the only goal. Every control costs money, time or convenience, and the people who bear those costs will push back if the benefit is not clear. A password policy demanding 20 random characters changed monthly produces passwords written on sticky notes. A firewall so strict that developers cannot work produces unofficial cloud accounts that nobody secures, a problem called **shadow IT**.

Good security professionals think like engineers and economists: they ask what risk a control reduces, what it costs, and whether a cheaper or easier control would do nearly as well. The best controls are nearly invisible. Password managers and passkeys (Chapter 5) improve security and convenience at the same time, which is why they spread.

## 2.8 Threat modelling

**Threat modelling** is the practice of systematically identifying what could go wrong with a system, so that defences can be designed in rather than bolted on after an incident. It can be done on a whiteboard in an hour for a single feature, or over weeks for a large platform. Adam Shostack, who led threat modelling at Microsoft, reduced it to four questions that are now widely used, including in the industry’s Threat Modeling Manifesto:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

### Question 1: model the system

Draw how the system works. The most common format is a **data-flow diagram** with four kinds of element: external entities (users, other systems), processes (code that runs), data stores (databases, files) and data flows (arrows between them). Then draw **trust boundaries**: lines where data passes between areas with different levels of trust, such as from the internet to your web server, or from your application to a third-party API. Most vulnerabilities live where data crosses a trust boundary, because that is where an attacker’s input meets your code.

### Question 2: find threats with STRIDE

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

### Question 3: decide what to do

For each threat there are four possible responses, the same four used in risk management generally (Chapter 11):

- **Mitigate**: add a control that reduces the risk.
- **Eliminate**: remove the feature or data that creates the risk. Data you never collect cannot leak.
- **Transfer**: make someone else carry the risk, for example by using a payment processor so you never touch card numbers, or by buying insurance.
- **Accept**: decide consciously that the risk is low enough to live with, and record that decision.

### Question 4: check your work

Review the model with someone who did not build the system. Confirm each mitigation was actually built and tested. Revisit the model when the design changes. A threat model is a living document, not a box ticked once.

## 2.9 Worked example: threat modelling a password-reset feature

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

## Exercises

1. Classify each of these as mainly a confidentiality, integrity or availability failure, and explain any that involve more than one: (a) a student changes their grade in a school system; (b) a power cut takes down an online shop; (c) a laptop with unencrypted payroll data is stolen; (d) ransomware encrypts files and the group leaks some of them.
2. For a hospital’s patient-records system and for a public train timetable website, rank confidentiality, integrity and availability in order of importance and justify your ranking.
3. A web application checks that a user is logged in before showing any invoice, and fetches the invoice whose number appears in the URL. Which of the AAA steps is missing, and what could an attacker do?
4. Give an everyday, non-computer example of each of these principles: least privilege, separation of privilege, fail-safe defaults and defence in depth.
5. Classify each control by function and type (from the table in Section 2.5): (a) quarterly review of who has access to the finance system; (b) full-disk encryption on laptops; (c) a badge reader on the office door; (d) restoring a deleted file from last night’s backup; (e) a sign saying the car park is monitored.
6. Explain in your own words why a flat network with a strong perimeter firewall is risky, and what zero trust changes.
7. Draw a simple data-flow diagram for a mobile app that lets users upload a profile photo, which is stored in cloud storage and shown to other users. Mark the trust boundaries, then list at least one threat for each STRIDE category.

## Key takeaways

- Confidentiality, integrity and availability describe almost every security goal; the right balance depends on the asset.
- Identification, authentication, authorisation and accounting are separate questions. Many serious bugs come from checking one and forgetting another.
- Saltzer and Schroeder’s principles, especially least privilege, fail-safe defaults and complete mediation, still guide secure design.
- Layer preventive, detective and corrective controls, because every single control will eventually fail.
- Zero trust removes trust based on network location and verifies every request.
- Threat modelling with four questions and STRIDE finds most design flaws cheaply, before an attacker does.
