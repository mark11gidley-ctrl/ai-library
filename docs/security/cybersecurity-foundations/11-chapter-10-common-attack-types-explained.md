# Chapter 10: Common attack types explained


Earlier chapters introduced attacks one technology at a time. This chapter gathers the main attack types into one place and explains each conceptually: how it works, why it succeeds, and what stops it. The aim is recognition and defence. Step-by-step offensive technique belongs in the ethical hacking books, practised in authorised labs.

## 10.1 Social engineering and phishing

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

### Email authentication: SPF, DKIM and DMARC

Email was designed without sender verification, so anyone can put any address in the From line. Three DNS-based standards fix this for domains that use them:

- **SPF** (Sender Policy Framework) publishes which servers may send mail for a domain.
- **DKIM** (DomainKeys Identified Mail) has the sending server sign each message, with the public key published in DNS (Chapter 4’s signatures at work).
- **DMARC** (Domain-based Message Authentication, Reporting and Conformance) ties them to the visible From address and tells receivers what to do with failures: nothing, quarantine or reject. It also sends reports to the domain owner.

A domain with DMARC set to `p=reject` cannot easily be spoofed exactly. Attackers respond with **look-alike domains** (`rosas-bakery-invoices.example` instead of `rosasbakery.example`), compromised real accounts, and display-name tricks, which DMARC does not stop. Major mailbox providers have required SPF, DKIM and DMARC from bulk senders since 2024, which has made DMARC far more common.

### Worked example: dissecting a business email compromise attempt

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

## 10.2 Malware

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

## 10.3 Ransomware in depth

Ransomware has been the most disruptive form of cybercrime for most of the last decade, and it was involved in nearly half of breaches in the 2026 DBIR. Modern ransomware is a business model more than a piece of malware:

- **Human-operated**: affiliates break in, explore, escalate and spread manually over days, as in the timeline of Section 9.6, then deploy encryption everywhere at once, often overnight or at a weekend.
- **Double extortion**: data is stolen before encryption and the victim is threatened with its publication on a leak site. Some groups skip encryption entirely and simply extort with stolen data. **Triple extortion** adds denial-of-service attacks or contacting the victim’s customers.
- **Ransomware-as-a-service**: developers rent their malware and infrastructure to affiliates for a share of the ransom (Section 1.3).
- **Targeting backups and hypervisors**: attackers delete backups and encrypt virtualisation hosts to take down hundreds of servers at once.

Whether to pay is a business, legal and ethical decision that should be considered before an incident, not during one. Payment does not guarantee working decryption or deletion of stolen data, funds further crime, may mark the victim as willing to pay again, and can be illegal if the group is subject to sanctions. Several governments have moved to restrict payments, particularly by public bodies. The best position is never to need to decide, which means prevention, detection, and backups that the attacker cannot reach (Section 6.8).

## 10.4 Password and credential attacks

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

## 10.5 Denial of service

A **denial-of-service (DoS)** attack makes a system unavailable, attacking the A in CIA. A **distributed denial-of-service (DDoS)** attack uses many machines at once, typically a **botnet** of compromised computers, routers and IoT devices. In 2016 the Mirai botnet, built from cameras and routers still using default passwords, knocked major websites offline by attacking the DNS provider Dyn, a vivid demonstration of how insecure consumer devices become everyone’s problem.

DDoS attacks come in three broad kinds:

- **Volumetric**: flood the target’s internet connection with more traffic than it can carry, often using **amplification** (Section 3.4). Attackers send small requests with the victim’s forged address to open services that send much larger replies: DNS and NTP have been widely abused, and misconfigured memcached servers once offered amplification factors in the tens of thousands.
- **Protocol**: exhaust connection tables or other resources in servers, firewalls and load balancers, as with SYN floods.
- **Application layer**: send requests that look legitimate but are expensive to serve, such as searches or logins, at high rates. These are harder to distinguish from real users.

Defences: absorb attacks with a content delivery network or DDoS scrubbing service that has far more capacity than any single organisation; rate-limit and cache at the application; design for scaling; disable or secure services that can be abused for amplification; and have a response plan with your providers. Network operators can also stop forged source addresses leaving their networks (ingress filtering, described in the internet best practice BCP 38), which removes the root cause of amplification.

## 10.6 Man-in-the-middle attacks

In a **man-in-the-middle** (or adversary-in-the-middle) attack, the attacker secretly relays and possibly alters communication between two parties who believe they are talking directly. Routes into the middle include ARP spoofing and rogue access points on local networks (Chapter 3), DNS spoofing, compromised routers, malicious proxies and, at the application layer, phishing kits that sit between a user and a real login page (Section 5.4).

Correctly implemented TLS defeats most network-level interception, because the attacker cannot present a valid certificate for the real site. The attacker’s remaining options are to persuade the user to click through a certificate warning, to downgrade the connection to plain HTTP (defeated by HSTS), to compromise a device so it trusts the attacker’s certificate authority, or to move up to the application layer with phishing. Hence the defences: TLS everywhere with HSTS, never ignoring certificate warnings, phishing-resistant authentication, and end-to-end encryption for messaging.

## 10.7 Exploiting vulnerabilities

With vulnerability exploitation now the leading way in (Section 1.5), it is worth understanding the life of a vulnerability. A flaw exists in software. Someone discovers it: the vendor, a researcher, a criminal or an intelligence agency. If attackers exploit it before a fix exists, it is a **zero-day**. Once the vendor publishes a fix, attackers often study the patch to work out the flaw, and exploitation of the now-public **n-day** can begin within hours. Organisations that patch in weeks are exposed for weeks.

Two categories of target stand out. **Edge devices**, such as VPN appliances, firewalls, file-transfer servers and email gateways, sit on the internet by design, often run closed software that cannot host endpoint protection, and hold the keys to the network; they have been the focus of many mass-exploitation campaigns. **Widely used components**, such as logging libraries or file-transfer products, give one exploit thousands of victims. Real attacks often chain several vulnerabilities, such as a bug that gives code execution as an ordinary user and a second that escalates to administrator.

Defences: an accurate asset inventory, rapid patching prioritised by exploitation (KEV and EPSS, Section 6.6), minimising internet-facing services, monitoring edge devices’ logs closely, and assuming any exposed device could be compromised, so that it does not offer free access to everything behind it.

## 10.8 Supply chain attacks

A **supply chain attack** compromises a trusted supplier to reach its customers. Section 7.11 covered software components; the wider picture includes:

- **Software vendors and update channels**: SolarWinds, NotPetya.
- **Managed service providers**, who hold administrative access to many customers at once. Ransomware groups have compromised remote-management tools to hit hundreds of companies through one provider.
- **Open-source maintainers**: the XZ Utils backdoor.
- **Hardware and firmware**, including counterfeit components.
- **SaaS and cloud suppliers** that hold customer data.

Defences combine vendor due diligence (security questionnaires, certifications such as ISO 27001 and SOC 2, contractual requirements), least-privilege access for suppliers, monitoring of supplier connections, software bills of materials and signed updates, and planning for a key supplier’s compromise. NIST CSF 2.0 added a dedicated supply chain risk management category for this reason (Chapter 11).

## 10.9 Insider threats

An **insider threat** comes from someone with legitimate access: an employee, contractor or partner. Insiders may be **malicious** (stealing data before joining a competitor, sabotage after a dispute, selling access to criminals), **compromised** (their account or device taken over by an outside attacker) or **negligent** (emailing a spreadsheet to the wrong person, misconfiguring a storage bucket). Negligence causes the most incidents; malicious insiders cause some of the most damaging ones, because they know where the valuable data is and how to avoid controls.

Defences are mostly principles from earlier chapters: least privilege and access reviews, separation of duties, prompt removal of leavers’ access, monitoring for unusual data access and movement (**data loss prevention** and user behaviour analytics), and a healthy workplace culture with clear policies and a way to raise concerns. Monitoring must be lawful, proportionate and transparent to staff.

## 10.10 Physical attacks

Cybersecurity depends on physical security. An attacker with physical access can steal laptops and drives (defeated by full-disk encryption), plug a malicious device into a network port or USB socket, install a keylogger, read sensitive information left on desks and screens, or tailgate into restricted areas. Defences include locked server rooms, badge access with anti-tailgating measures, visitor procedures, clear-desk and screen-lock policies, disabled unused network ports, network access control that rejects unknown devices, and secure disposal of old hardware, which often still contains data.

## 10.11 AI-enabled attacks and attacks on AI

AI is changing attacks in two directions.

**AI as a tool for attackers.** Generative models write fluent, personalised phishing at scale in any language, removing the spelling mistakes people were once taught to look for. Voice cloning and video deepfakes enable impersonation: in early 2024, an employee of the engineering firm Arup in Hong Kong was tricked into transferring about 25 million US dollars after a video call in which every other participant, including the apparent chief financial officer, was a deepfake. AI also speeds up vulnerability discovery and exploit development, and helps less skilled attackers write malware. IBM’s 2026 study found one in four malicious breaches involved AI-enabled techniques (Section 1.5).

The defences are not new, which is the important point. Verification processes that use a separate, trusted channel defeat deepfakes and AI-written phishing alike; phishing-resistant MFA defeats fluent credential theft; and faster patching meets faster exploitation.

**Attacks on AI systems.** As organisations deploy AI models and agents, those systems become targets:

- **Prompt injection**: instructions hidden in content a model reads override its intended behaviour (Section 7.4). For AI agents that can send email, browse or run code, this can turn the agent against its user.
- **Data poisoning**: corrupting training or retrieval data to change a model’s behaviour.
- **Model extraction and inversion**: querying a model to copy it or to recover sensitive training data.
- **Insecure integrations**: AI applications with excessive permissions, exposed API keys and unvalidated outputs. IBM’s 2026 study found that compromised APIs, applications and plug-ins, and cloud misconfigurations, were the most common causes of breaches targeting AI.

OWASP’s Top 10 for large language model applications and MITRE ATLAS catalogue these risks. The AI safety and governance book in this library covers them in depth.

## Exercises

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

## Key takeaways

- Social engineering exploits human nature; defend with filtering, phishing-resistant MFA, out-of-band verification for payments and resets, and a reporting culture.
- SPF, DKIM and DMARC stop exact domain spoofing but not look-alike domains or compromised accounts.
- Malware ranges from loaders and infostealers to ransomware and wipers; behaviour-based detection and allowlisting beat signatures.
- Ransomware is a human-operated, double-extortion business; immutable backups and early detection are the best answers.
- MFA defeats most password attacks; CDNs and scrubbing services absorb DDoS; TLS with HSTS defeats most interception.
- Vulnerability exploitation, especially of edge devices, is now the top way in; patch by exploitation risk.
- Supply chains, insiders and physical access are attack surfaces too.
- AI makes attacks faster and more convincing but does not change the defences that work; AI systems themselves need protecting.
