# Breaking In On Purpose: Network, Wireless and Active Directory Hacking

Dec 23, 2026 · @Mark Gidley

## Preface

This book teaches you to attack networks the way a professional penetration tester does: on purpose, with permission, to find the holes before a criminal does. It covers three layers that sit under almost every real intrusion. The **wired network** that moves packets between machines. The **wireless network** that lets those machines join without a cable. And **Active Directory**, the identity system that decides who is allowed to do what across a Windows estate. An attacker who understands all three can often walk from a single foothold to complete control of an organisation. A defender who understands all three can stop them.

Everything in this book is built to be practised safely and legally, on equipment you own, inside a lab you build in Chapter 2. Every attack is paired with the question that matters more than the attack: how do you see it happening, and how do you shut it down?

### A warning you must read before anything else

Scanning, intercepting, cracking or logging into a network, a wireless access point or a computer you do not own, without clear written permission, is a crime in most of the world. In the United States it falls under the Computer Fraud and Abuse Act; in the United Kingdom, the Computer Misuse Act 1990; in the EU, national laws implementing the Directive on attacks against information systems (2013/40/EU). Capturing other people's wireless traffic can additionally break wiretapping and privacy law. People go to prison for things that this book will teach you to do in an afternoon.

The difference between a penetration tester and a criminal is not skill. It is **authorisation**. Chapter 1 is about nothing else, and it is the most important chapter in the book. The hands-on work in every later chapter targets one of exactly three things: a lab you built on your own hardware, your own home Wi-Fi, or a practice platform whose owners have published rules that permit it. There is no fourth option. If you ever find yourself reaching for "it's just a quick scan of the coffee-shop network", close the laptop.

### Who this book is for

It is written for the person who can use a computer confidently, has met the command line, and wants to understand offensive security properly rather than by copying commands they do not understand. You do not need prior security experience. You should be comfortable installing software, editing text files, and reading a short Python script. If you have read the companion volume on Git, the command line and developer tools in this library, you have everything you need.

Three readers in particular will get the most from it. The aspiring penetration tester or red teamer who wants a grounded first path through network, wireless and AD attacks. The defender, blue-teamer or system administrator who keeps getting told these attacks exist and wants to see them from the other side so the defences finally make sense. And the curious engineer who wants to know how the identity and network plumbing they rely on every day can actually be broken.

### Where it sits in the series

This is one of several security books in this library. Companion volumes cover general penetration-testing methodology, web application hacking, and capture-the-flag practice. To avoid repeating them, this book stays in its lane. It does not teach broad methodology, web vulnerabilities such as SQL injection and cross-site scripting, binary exploitation, or how to compete in a CTF. Where one of those topics touches our path, the text names it and points you to the right companion rather than re-explaining it. What this book owns is the network, the air around it, and the directory that governs it.

### How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Groundwork | 1 to 3 | Work legally and safely, build a full home lab with a Windows domain, and read a network the way an attacker does |
| II. The wired network | 4 to 7 | Discover hosts, enumerate services, understand machine-in-the-middle attacks, and pivot through a foothold |
| III. The air | 8 to 10 | Understand 802.11, test your own Wi-Fi's WPA2 and WPA3, and recognise rogue access points |
| IV. The directory | 11 to 15 | Enumerate Active Directory, attack Kerberos and NTLM, and trace privilege-escalation paths in your lab domain |
| V. Defend and report | 16 to 17 | Detect every attack in the book and write the report that makes the work worth something |

Read Part I in order; everything later assumes you have a working lab. After that the parts are fairly independent, though the Active Directory chapters build on each other and should be read in sequence. Chapter 16 gathers the defensive material into one place, but you will have met most of it already, because every attack chapter ends with detection and defence for the attack it just showed.

### Conventions

- `$ command` is typed at a Linux shell (on your Kali attacker box unless stated). Do not type the `$`.
- `PS>` is a Windows PowerShell prompt; `C:\>` is the old Windows command prompt.
- `kali>` is used when it matters that a command runs on the attacker machine specifically.
- Lines with no prompt are output.
- Placeholders look `<like-this>` and you replace them, brackets and all.
- A box marked **Lab only** means the technique is shown against lab machines you built and must never be pointed anywhere else.
- A box marked **Detect** or **Defend** is the blue-team side of the attack just described.

### How the examples were tested

This book was written and its runnable examples executed on 23 December 2026, in a Linux sandbox running Python 3.13. The sandbox is deliberately a plain machine, not a hacking distribution: it has no `nmap`, no `aircrack-ng`, no `hashcat`, no Impacket and no Windows domain. That shaped an honest split, which the library insists on and which Appendix E records in full.

The examples that compute something from a password, a key or a protocol — the WPA2 pairwise master key, the NTLM hash, the Kerberos RC4 key, the password-spray lockout arithmetic, the attack-path graph — are **run**. Their outputs in the text are real, and several are checked against published test vectors so you can verify them yourself. The examples that drive a security tool against a live host or domain — `nmap`, `aircrack-ng`, `hashcat`, `responder`, `ntlmrelayx`, BloodHound, and everything that needs a running Windows domain or a wireless card in monitor mode — are **not run** here. They are written to match the official documentation and the tools' real behaviour as of December 2026, and they are the exact commands you will run in the lab from Chapter 2. Every such block is marked **not run**. Nothing in this book was executed against any network, host or access point that the author did not own.

A short note on realism: screen output from tools like `nmap` and `hashcat` changes slightly between versions and wildly between targets. Treat the tool outputs shown as representative of shape and fields, not as something your machine will reproduce byte for byte. The computed outputs are a different matter — those are exact.

---

# Part I — Groundwork

## Chapter 1: Rules of engagement

Every other chapter teaches you to break something. This one teaches you when you are allowed to, which is the only thing standing between a career and a conviction. Read it even if you came for the Wi-Fi cracking. Especially then.

### 1.1 Authorisation is the whole job

A penetration test is an authorised simulation of an attack. Strip out the word *authorised* and you have just an attack. The techniques are identical. What changes is that someone with the authority to say yes has said yes, in writing, and has defined exactly what you may touch.

That authorisation does three things at once. It gives you a legal defence, because the owner consented. It protects the owner, because the rules say what you will and will not do to their live systems. And it protects third parties, because it draws a hard line around what is in scope. A test that drifts outside its scope — onto a cloud provider's shared infrastructure, onto a partner company's network, onto a staff member's personal phone — can break the law even though the client hired you.

The person who signs must actually own the risk. A helpful IT manager saying "yeah, go for it" over coffee is not authorisation. The signature has to come from someone with the authority to accept the consequences of the test: a CISO, a system owner, a director, someone who can lawfully consent on the organisation's behalf. If the target is hosted by a third party — a cloud platform, a managed data centre, a SaaS vendor — you often need that third party's permission too, and the major cloud providers publish their own penetration-testing policies that you must follow.

### 1.2 The documents that make it real

Four documents turn an intention into a lawful engagement. You do not need to become a lawyer, but you need to recognise each one.

**The contract or master services agreement** is the commercial and legal backbone. It covers liability, insurance, confidentiality and payment. It is where the limitation of liability lives — the clause that matters enormously the day a test knocks a production server over.

**The scope** is the list of exactly what you may test. It is usually expressed as IP ranges, domain names, URLs, wireless SSIDs or physical locations, plus an explicit list of what is *out* of scope. "The 10.0.5.0/24 subnet and the corp.example.com domain; not the payment system, not anything in the 10.0.9.0/24 range, not the CEO's laptop." Scope is the single most common thing testers get wrong, and getting it wrong is how you end up scanning a hospital you were never hired to touch because it shared an IP block with your client.

**The rules of engagement (RoE)** say *how* you may test. Testing window (dates, and often hours, so you are not crashing the warehouse system during the night shift). Permitted techniques — is social engineering allowed? phishing? physical entry? denial-of-service testing is almost always forbidden. Whether exploitation is allowed or you stop at proof of a vulnerability. Data handling: what you may extract, how you store it, how you destroy it afterwards. And the escalation and emergency-stop procedure: who you phone, day or night, if you find a live breach already in progress, or if your test is causing an outage.

**The authorisation letter**, sometimes called a "get out of jail" letter, is a signed statement that you are permitted to do this work, naming the systems and dates, with the signatory's contact details. You carry it, physically, especially on a physical or wireless engagement, so that when a security guard or a suspicious employee finds you, you can prove within thirty seconds that you are supposed to be there.

**Lab only — but learn the shape now.** You will not sign any of these to practise in your own lab. You sign them with yourself, in effect, by deciding your lab is in scope and nothing else is. But every professional engagement you ever run will stand on these four documents, so meet them here.

### 1.3 The law, in broad strokes

This is not legal advice, and laws differ by country and change over time. But the shape is similar across jurisdictions, and it is worth carrying in your head.

Unauthorised access to a computer system is a criminal offence. The United States prosecutes it under the **Computer Fraud and Abuse Act (CFAA)**, 18 U.S.C. § 1030, which turns on accessing a computer "without authorization" or "exceeding authorized access". The United Kingdom uses the **Computer Misuse Act 1990**, whose section 1 offence is simply causing a computer to perform a function with intent to secure unauthorised access — no damage required. Across the EU, member states criminalise illegal access, illegal interception and illegal system interference under laws implementing **Directive 2013/40/EU**.

Three points follow that beginners underestimate.

First, **intent and damage are often not required**. Under the UK's section 1, the mere act of trying to get in without permission is the crime. You do not have to steal anything or break anything.

Second, **intercepting communications is its own offence**, separate from access. Capturing wireless traffic that is not yours can break wiretapping statutes (in the US, the Wiretap Act) and data-protection law, even if you never crack it. This is exactly why the wireless chapters confine you to your own access point.

Third, **"exceeding authorised access" is a real and slippery line**. Logging into a system you are allowed to use, then poking into areas you are not, can be an offence even though your initial access was legitimate. In a penetration test, the scope document is what keeps you on the right side of this line.

Security research has a complicated relationship with these laws. Good-faith research has sometimes been protected and sometimes prosecuted. The safe posture for everyone reading this book is simple: get permission in writing, stay inside scope, and when in doubt, stop and ask.

### 1.4 Responsible disclosure and bug bounties

Not all legitimate hacking happens under a signed contract. Two other models matter.

**Coordinated disclosure** is the practice of reporting a vulnerability you have found to the owner, privately, and giving them reasonable time to fix it before any public mention. If you stumble on a flaw in software you use, the right move is to find the vendor's security contact — often a `security.txt` file at `/.well-known/security.txt`, or a security page — and report it. Do not test it against their live systems beyond what you accidentally found. Do not demand payment. Do not publish it to force their hand.

**Bug bounty programs** are the one place you can legally test systems you do not own, because the owner has published a standing invitation. Platforms such as HackerOne, Bugcrowd and Intigriti host programs where companies define a scope and rules and pay for valid findings. The scope and rules *are* your authorisation, and they are narrower than people assume: a program may invite testing of `app.example.com` while explicitly forbidding `www.example.com`, forbidding denial-of-service and automated scanning, and forbidding any access to other users' data. Read the policy completely before you touch anything, and treat it with the same seriousness as a contract. It is one.

### 1.5 An ethical spine

Rules tell you what you must not do. Ethics tell you what you should not do even when you could. A few principles hold across every engagement.

- **Minimise harm.** Prefer the gentlest technique that proves the point. You rarely need to actually delete the database to show that you could.
- **Protect the data you touch.** Treat anything you access as confidential. Store evidence encrypted, keep only what you need, and destroy it when the engagement ends per the contract.
- **Stay in scope, always.** The moment something interesting appears outside scope, you stop and report it; you do not follow it.
- **Report honestly.** Do not exaggerate a finding to look clever, and do not quietly drop one because it is embarrassing to explain. The client makes decisions based on your report.
- **Know when to pull the cord.** If you find signs of a real, pre-existing compromise, or your testing starts causing an outage, you invoke the emergency contact immediately. The test is never more important than the business.

### 1.6 What this book will and will not do

This book teaches offensive techniques so you can test defences and build better ones. It deliberately does not do certain things, and it is worth being plain about them, because you should expect the same restraint from yourself.

It does not provide working malware, ready-to-run attack payloads aimed at real targets, or techniques whose only purpose is to evade a specific security product so an intrusion goes unnoticed. Those belong to active criminal operations, not to learning. Where a real tool has an evasion feature, the book explains that the feature exists and how a defender detects its use — because that is the half that makes you better at the job — without turning into a manual for staying hidden on networks you have no right to be on. Every technique is shown against the lab, paired with its detection, and framed by the authorisation that makes it lawful.

If that framing ever feels like it is getting in the way, remember Section 1.1. The framing is the job.

### Exercises

1. Write a one-paragraph scope statement for your own lab: which machines and networks are in scope, and which of your real devices are explicitly out. Keep it; it is your authorisation for the rest of the book.
2. Find the `security.txt` file for two large technology companies. (Try `https://<company>.com/.well-known/security.txt`.) Note how they want vulnerabilities reported.
3. Read the public program policy of one bug-bounty program on HackerOne or Bugcrowd. List three things that are out of scope and two techniques that are forbidden even in scope.
4. Explain, in your own words, why capturing your neighbour's Wi-Fi traffic could break two different laws even if you never crack the encryption.

### Solutions

1. A good statement names specific lab hosts and subnets (for example "the 10.10.0.0/24 lab network and the `lab.local` domain running on my own hypervisor") and explicitly excludes everything else you own: your real home router, your phone, your work laptop, your actual home Wi-Fi except where Chapter 9 permits testing your own AP. The value is in writing down the boundary before you are tempted to cross it.
2. Most large vendors publish one. It typically lists a contact email or a bug-bounty URL, a PGP key, and a disclosure policy link. The point of the exercise is to see that there is an expected, front-door way to report, so you never have to "just test it a bit more" to get someone's attention.
3. Common out-of-scope items: physical attacks, social engineering of staff, denial-of-service, and any subdomain not listed. Common forbidden-in-scope techniques: automated scanning at high rates, accessing or modifying other users' data, and any test that degrades service. The lesson is that an invitation to test is always bounded.
4. Capturing the traffic can breach interception/wiretapping law the instant you record it, regardless of cracking. Separately, once it contains personal data, handling it can breach data-protection law. Cracking the key to read it would add an unauthorised-access offence on top. Three potential offences, none of which require you to *do* anything with what you capture.

## Chapter 2: Building the lab

You cannot learn to attack networks by reading. You learn by doing it to machines you are allowed to break. This chapter builds that place: a self-contained lab on your own computer, with an attacker machine, some Linux targets, and a small Windows Active Directory domain. Everything in Parts II and IV runs here. Build it once and you will use it for years.

### 2.1 Why a lab, and what "isolated" means

Two reasons to build a lab rather than practise on the internet. The obvious one is legality: the lab is yours, so it is in scope. The subtler one is that a lab lets you see both sides. You can run an attack and immediately open the target's logs to see what it looked like to a defender. That feedback loop is what turns commands you copied into understanding you own.

Isolation is the safety rule that makes a lab a lab. Your vulnerable machines must not be reachable from the internet, and ideally cannot reach *out* to the internet except when you deliberately allow it (to download updates or tools). A deliberately broken Windows domain on a network that can talk to the world is not a lab; it is a liability that will be found and abused. We will use a **host-only** or **internal** virtual network for the lab, which the hypervisor keeps walled off from your real network.

### 2.2 The hypervisor

A hypervisor runs virtual machines (VMs): whole computers in software. Any of the common ones works.

- **VirtualBox** (free, cross-platform) is the easiest start and is used for the examples here.
- **VMware Workstation / Fusion** (now free for personal use) is slightly slicker and widely used in training.
- **Proxmox VE** (free) is a bare-metal hypervisor for a spare physical machine, and is the nicest option if you have one.
- On Apple Silicon Macs, UTM or VMware Fusion run ARM VMs; note that some tools and Windows evaluation images assume x86-64, so an x86 host or Proxmox box is the smoothest path for the AD work.

You need RAM more than anything. A domain controller, one Windows client and a Kali box want roughly 2 GB, 2 GB and 2–4 GB respectively, so 16 GB of host RAM is comfortable and 8 GB is the tight minimum if you run machines one or two at a time.

### 2.3 The virtual network

Create one **internal/host-only network** in your hypervisor — call it `lab-net`. In VirtualBox this is a "Host-only" or "Internal" network; in VMware a "Host-only" or custom VMnet; in Proxmox a bridge with no physical NIC attached. Every lab VM gets one network adapter on `lab-net` and nothing else, so they can see each other but not your home LAN.

Give the lab its own address range — `10.10.0.0/24` is used throughout this book — and either run the hypervisor's built-in DHCP on that range or set static addresses. A sensible layout:

| Host | Role | Address |
| --- | --- | --- |
| `dc01` | Windows Server, domain controller for `lab.local` | 10.10.0.10 |
| `ws01` | Windows 10/11 client, domain-joined | 10.10.0.20 |
| `files01` | Windows Server member server (file shares) | 10.10.0.30 |
| `target01` | Linux, deliberately vulnerable services | 10.10.0.40 |
| `kali` | Attacker machine | 10.10.0.50 |

When you need the Windows machines to reach the internet briefly — to activate, patch, or install tooling — temporarily attach a second NAT adapter, do the download, then remove it. The lab's resting state is offline.

### 2.4 The attacker machine

Download **Kali Linux** (kali.org) as a prebuilt VirtualBox/VMware image, or Parrot OS if you prefer. These ship with the offensive tooling already installed: `nmap`, `aircrack-ng`, `hashcat`, `responder`, the Impacket suite, `bloodhound`, `netexec` and hundreds more. Using a prebuilt image saves you a day of dependency wrangling.

A few first-run housekeeping steps on Kali:

```
kali> sudo apt update && sudo apt full-upgrade -y
kali> ip addr                      # confirm you are on 10.10.0.50 on lab-net
kali> nmap --version               # confirm tooling is present
```

**not run** here — the sandbox this book was written in is not Kali — but these are the exact commands you will run, and `nmap --version` should report version 7.9x as of late 2026.

### 2.5 The Windows domain

This is the part people skip and then regret, because Active Directory is where modern intrusions live. You will stand up a tiny domain called `lab.local`.

You need Windows evaluation media, which Microsoft provides free for lab use:

- **Windows Server 2022 (or 2025) Evaluation** from the Microsoft Evaluation Center — this becomes `dc01` and, optionally, `files01`.
- **Windows 10/11 Enterprise Evaluation** — this becomes `ws01`.

Evaluation editions run for 180 days and are meant for exactly this. Install Server onto `dc01`, then promote it to a domain controller. The promotion is a wizard, but the scripted version shows what is really happening:

```
PS> Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
PS> Install-ADDSForest -DomainName "lab.local" -InstallDns -Force
```

**not run** (needs a Windows Server). After a reboot you have a forest with one domain, `lab.local`, a DNS server, and the directory database. Create a handful of users and groups so the attacks later have something to chew on:

```
PS> New-ADUser -Name "Alice Admin"  -SamAccountName alice -Enabled $true -AccountPassword (Read-Host -AsSecureString)
PS> New-ADUser -Name "Bob User"     -SamAccountName bob   -Enabled $true -AccountPassword (Read-Host -AsSecureString)
PS> New-ADUser -Name "svc_sql"      -SamAccountName svc_sql -Enabled $true -AccountPassword (Read-Host -AsSecureString)
PS> Add-ADGroupMember -Identity "Domain Admins" -Members alice
# Give the service account a Service Principal Name so Chapter 13 has a target:
PS> Set-ADUser svc_sql -ServicePrincipalNames @{Add="MSSQLSvc/files01.lab.local:1433"}
```

**not run.** Finally, join `ws01` and `files01` to the domain (System → Rename this PC (advanced) → Domain → `lab.local`, or `Add-Computer -DomainName lab.local -Credential lab\alice -Restart`).

**The deliberate weaknesses.** A realistic practice domain has the same soft spots real ones do. You created a service account (`svc_sql`) with a Service Principal Name — that is the bait for Kerberoasting (Chapter 13). Set one user to not require Kerberos pre-authentication to enable AS-REP roasting practice (`Set-ADUser bob -DoesNotRequirePreAuth $true`). Leave a local administrator password shared across `ws01` and `files01` to practise lateral movement, and later fix it with LAPS in Chapter 16 to see the defence. Give `bob` write access to an object he should not control, to practise ACL abuse in Chapter 15. Each of these mirrors a real misconfiguration, and Chapter 16 closes every one.

### 2.6 The vulnerable Linux target

For the network chapters you want a Linux host running old, talkative services. Two easy routes:

- **Metasploitable 2/3** — a purpose-built vulnerable Linux VM. Put it on `lab-net` as `target01`.
- A plain Ubuntu server where you deliberately install and misconfigure services (an open Samba share, an old `vsftpd`, SNMP with the `public` community string). Building it yourself teaches more.

Whatever you use, it lives only on `lab-net`.

### 2.7 Snapshots: your undo button

The single most useful lab habit is **snapshots**. Before an attack that changes a machine — dropping a payload, poisoning a cache, cracking and changing a password — take a snapshot of the target. When you are done, roll back. You get a clean machine in seconds and you can repeat the attack as many times as you like. Snapshot every VM in its clean, freshly-configured state and label it "baseline", so you can always return there.

### 2.8 A word on practice platforms

When you want targets beyond your own lab, use platforms built and licensed for it: **Hack The Box**, **TryHackMe**, **PortSwigger Web Security Academy** (for the web side, covered in the companion book), and **VulnHub** images you run in your own lab. Their terms are your authorisation, and like a bug-bounty policy they have limits — you attack the provided targets, not the platform's own infrastructure or other users. They are excellent for breadth once the fundamentals in this book are solid.

### Exercises

1. Build the lab network and stand up at least `kali` and one Linux target on an isolated `lab-net`. Confirm from Kali that you can reach the target and that you *cannot* reach your real home router.
2. Take a "baseline" snapshot of every VM in its clean state.
3. Promote `dc01` to a domain controller for `lab.local` and join `ws01` to it. Log into `ws01` as the domain user `bob`.
4. Explain why the lab's resting state should have no route to the internet, and describe the safe way to let a VM download updates.

### Solutions

1. From Kali, `ping 10.10.0.40` (the target) should succeed; `ping` of your real router's address (often 192.168.x.1) should fail or be unreachable, proving isolation. If you can reach the home router, your VMs are bridged to the real LAN — fix the adapter to host-only/internal before going further.
2. There is nothing to show here except the discipline of doing it. The first time an attack bricks a VM, the baseline snapshot turns an afternoon of rebuilding into a ten-second rollback.
3. Success looks like `ws01` showing "lab.local" as its domain and `bob` being able to log in with domain credentials. If the join fails, the usual causes are `ws01` not using `dc01` as its DNS server, or a time skew between them (Kerberos is fussy about clocks — see Chapter 11).
4. A deliberately vulnerable network exposed to the internet will be found by automated scanners within minutes and can be used to attack others, making you both a victim and, potentially, a source of harm. The safe pattern is to attach a temporary NAT adapter, patch or download, then detach it, returning the lab to its isolated resting state.

## Chapter 3: Networks the way attackers see them

You cannot attack what you do not understand. This chapter is a fast refresher on TCP/IP networking, but told from the attacker's side: for each layer, what it is, and what about it an attacker leans on. If you know networking well, skim it for the "why an attacker cares" notes. If you do not, read it carefully, because everything in Part II is an abuse of something here.

### 3.1 The layered model, briefly

Networking is built in layers so that each can change without disturbing the others. The textbook OSI model has seven; in practice four TCP/IP layers do the explaining:

| Layer | Job | Addresses | Attacker's interest |
| --- | --- | --- | --- |
| Link (Ethernet, Wi-Fi) | Move frames on the local segment | MAC addresses | ARP spoofing, rogue APs, VLAN hopping |
| Internet (IP) | Route packets across networks | IP addresses | Scanning, spoofing, routing tricks |
| Transport (TCP, UDP) | Deliver to the right program, reliably or not | Port numbers | Port scanning, session attacks |
| Application (HTTP, SMB, DNS, Kerberos…) | The actual service | Names, URLs | Enumeration, protocol attacks, credential theft |

Data is wrapped as it goes down the stack — a Kerberos message sits inside a TCP segment, inside an IP packet, inside an Ethernet frame — and unwrapped on the way up. An attacker picks the layer that gives them the leverage they need.

### 3.2 The link layer: MAC addresses and switches

On a local segment, machines are identified by 48-bit **MAC addresses** burned into (or set on) each network interface. An Ethernet **switch** learns which MAC lives on which physical port and forwards frames only to the right port. This is why you cannot simply plug in and see everyone's traffic on a modern switched network — the switch does not send you frames that are not yours.

Attackers care because the switch's helpfulness can be turned against it. The switch's MAC-to-port table is built from what it sees, and the mechanism that maps IP addresses to MAC addresses, **ARP**, has no authentication at all. That gap is Chapter 6.

### 3.3 ARP: the trust that isn't there

When `10.10.0.50` wants to send to `10.10.0.40` on the same network, it needs the target's MAC address. It broadcasts an **ARP request**: "who has 10.10.0.40? tell 10.10.0.50." The owner replies with its MAC, and the sender caches that mapping.

The fatal design feature: a host will generally accept and cache an ARP reply even if it never asked, and will believe whoever answers. Nothing proves that the machine claiming to own `10.10.0.40` actually does. An attacker who answers first, or answers at all, can poison every machine's idea of who is who. We build this carefully, from bytes up, in Chapter 6.

### 3.4 The internet layer: IP addresses and subnets

**IP addresses** identify hosts across networks. IPv4 writes them as four bytes, `10.10.0.40`. A **subnet mask** or CIDR suffix splits the address into a network part and a host part: `10.10.0.0/24` means the first 24 bits are the network, leaving 8 bits — 254 usable hosts — on that segment. Hosts on the same subnet talk directly over the link layer; to reach another subnet they send to a **router** (the default gateway).

Attackers care because the subnet defines the local attack surface. Everything on your `/24` is one ARP spoof away; everything beyond it is reached by routing, which is the pivoting problem of Chapter 7. Reading a subnet correctly is the first skill of scanning, so here is the arithmetic, run:

```python
import ipaddress
net = ipaddress.ip_network("10.10.0.0/24")
hosts = list(net.hosts())
print("network ", net.network_address)
print("broadcast", net.broadcast_address)
print("usable   ", hosts[0], "...", hosts[-1], f"({len(hosts)} hosts)")
# A /30 point-to-point link: how many usable hosts?
p2p = ipaddress.ip_network("10.10.9.0/30")
print("/30 usable:", [str(h) for h in p2p.hosts()])
```

Output (run):

```
network  10.10.0.0
broadcast 10.10.0.255
usable   10.10.0.1 ... 10.10.0.254 (254 hosts)
/30 usable: ['10.10.9.1', '10.10.9.2']
```

That second line matters on real engagements: a `/30` holds exactly two usable addresses, the classic router-to-router link, and recognising masks on sight stops you wasting a scan on addresses that cannot exist.

### 3.5 The transport layer: ports, TCP and UDP

A single host runs many services, so the transport layer adds **port numbers** to say which program a packet is for. A web server listens on TCP 443; SMB on TCP 445; Kerberos on 88; LDAP on 389. The combination of IP address and port is a socket, and it is what a scanner probes.

**TCP** is connection-oriented and reliable. It opens with a three-way handshake: the client sends `SYN`, the server replies `SYN-ACK`, the client finishes with `ACK`. That handshake is the heart of port scanning. A full connect scan completes it; a SYN ("half-open") scan sends the `SYN`, reads the server's answer, and tears down before completing — `SYN-ACK` means the port is open, `RST` means closed. **UDP** is connectionless and gives no handshake, which is why UDP scanning is slower and less certain: silence can mean "open" or "your packet was dropped".

**UDP** carries some of the juiciest services for an attacker anyway — DNS (53), SNMP (161), and the Windows name services — precisely because they are easy to overlook.

### 3.6 The application layer: the services that matter here

Up at the top are the protocols this book spends most of its time on. A quick orientation, with the ports you will scan for:

- **DNS (53)** maps names to addresses. In a Windows domain it also publishes *where the services are*: the SRV records that tell a client which host is the domain controller. Attackers read DNS to map the domain without touching a single host aggressively.
- **SMB (445)** is Windows file sharing and far more — it carries authentication, remote administration and inter-process communication. It is the workhorse of Windows lateral movement.
- **LDAP (389/636)** is how you query Active Directory's database. Enumeration (Chapter 12) is mostly LDAP.
- **Kerberos (88)** is the domain's authentication protocol, and the target of Chapter 13.
- **DHCP (67/68)** hands out IP addresses to machines as they join. An attacker who controls DHCP controls each new host's gateway and DNS, which is a man-in-the-middle position by configuration.
- **SNMP (161)**, **NFS (2049)**, **SMTP (25)**, **SSH (22)**, **RDP (3389)** and the web ports round out what you will routinely find and enumerate.

### 3.7 A packet, start to finish

Tie it together with one request. `ws01` (10.10.0.20) asks the domain controller for a Kerberos ticket.

1. `ws01` needs `dc01`'s address. DNS (application) resolves `dc01.lab.local` → `10.10.0.10`.
2. The Kerberos message (application) is placed in a TCP segment (transport) addressed to port 88.
3. The segment goes in an IP packet (internet) from 10.10.0.20 to 10.10.0.10.
4. Since both are on `10.10.0.0/24`, `ws01` uses ARP (link) to find `dc01`'s MAC, then sends the Ethernet frame straight to it through the switch.

An attacker can attack this at every step: poison the DNS answer, poison the ARP mapping to sit in the middle, read or relay the Kerberos message, or attack the Kerberos protocol itself. The rest of the book is, in a sense, a tour down and back up this stack.

### Exercises

1. For `172.16.5.0/24`, give the network address, broadcast address, and the first and last usable host. Check yourself with the Python in Section 3.4.
2. A host at `10.10.0.20/24` wants to reach `10.10.3.9`. Same subnet or different? What does the host do first in each case?
3. Explain why a SYN scan can tell "open" from "closed" without completing a TCP connection.
4. Name the port and transport for DNS, SMB, LDAP, Kerberos and RDP from memory, then check them.

### Solutions

1. Network `172.16.5.0`, broadcast `172.16.5.255`, usable `172.16.5.1` to `172.16.5.254`. The `/24` always gives 254 usable hosts.
2. Different subnet (`10.10.3.x` is not in `10.10.0.0/24`). For a same-subnet target the host would ARP for the target directly; for this different-subnet target it ARPs for the **default gateway** and sends the packet there to be routed.
3. The server's response to a lone `SYN` is diagnostic: `SYN-ACK` means a service is listening (open), `RST` means nothing is listening (closed). The scanner learns the state from that first reply and sends a `RST` instead of the final `ACK`, so no full connection is ever established.
4. DNS 53/UDP (and 53/TCP for large answers and zone transfers), SMB 445/TCP, LDAP 389/TCP (636/TCP for LDAPS), Kerberos 88/TCP and UDP, RDP 3389/TCP.

---

# Part II — The wired network

## Chapter 4: Discovery and scanning

An attacker who lands on a network knows almost nothing: an address, a subnet, maybe a gateway. The first job is to turn that into a map — which hosts are alive, and which doors are open on each. This is reconnaissance, and done badly it is also the loudest thing you will do, so this chapter is as much about *how to be seen less* (and how a defender spots you anyway) as about the scans themselves.

### 4.1 Passive before active

Before you send a single probe, listen. A machine on a network overhears broadcast and multicast traffic that gives away neighbours for free: ARP announcements, DHCP requests, Windows browser and name-resolution chatter, mDNS. Passive discovery sends nothing, so it cannot be detected by looking for scans, and on a busy network it quietly reveals much of the host list.

```
kali> sudo tcpdump -i eth0 -n 'arp or port 67 or udp port 5353'
```

**not run** (no `tcpdump` in the writing sandbox). On the lab you will watch ARP "who-has" and DHCP requests roll past and learn live addresses without probing. For a defender this is the uncomfortable half: pure listening leaves no trace in the places you usually look.

### 4.2 Host discovery

Active discovery asks "who is there?" The classic tool is **nmap**. A ping sweep over the lab:

```
kali> nmap -sn 10.10.0.0/24
```

**not run.** `-sn` means "no port scan, just discovery". On a local segment nmap actually uses ARP for this (it is faster and more reliable than ICMP and cannot be blocked by a host firewall, because ARP is answered below the firewall). Representative output:

```
Nmap scan report for 10.10.0.10
Host is up (0.00042s latency).
MAC Address: 00:0C:29:3A:1B:2C (VMware)
Nmap scan report for 10.10.0.20
Host is up (0.00051s latency).
...
Nmap done: 256 IP addresses (5 hosts up) scanned in 2.14 seconds
```

The MAC vendor prefix is a free hint: `VMware`/`VirtualBox` prefixes mark VMs, `00:50:56` is VMware, Dell/HP/Cisco prefixes hint at the device type on a real network.

### 4.3 Port scanning

Once you know a host is up, you ask which ports are open. The three scans you will use most:

```
kali> sudo nmap -sS 10.10.0.10            # SYN (half-open) scan, fast, needs root
kali> nmap -sT 10.10.0.10                 # full TCP connect, no root needed, noisier
kali> sudo nmap -sU --top-ports 50 10.10.0.10   # UDP scan, slow, for DNS/SNMP/etc.
```

**not run.** The SYN scan (Section 3.5) is the default for a reason: it is fast and never completes the handshake, so older or simpler logging may miss it (modern firewalls and IDS do not). Representative output against the domain controller:

```
PORT     STATE SERVICE
53/tcp   open  domain
88/tcp   open  kerberos-sec
135/tcp  open  msrpc
139/tcp  open  netbios-ssn
389/tcp  open  ldap
445/tcp  open  microsoft-ds
464/tcp  open  kpasswd5
636/tcp  open  ldapssl
3268/tcp open  globalcatLDAP
3389/tcp open  ms-wbt-server
```

That fingerprint — 88, 389, 445, 3268 together — screams "domain controller" before you have run anything else. Reading a port list is half of enumeration.

### 4.4 Service and version detection

Open ports are doors; you still want to know what is behind them. `-sV` probes each open port and matches the response to a database of service banners; `-O` guesses the operating system; `-A` turns on both plus default scripts.

```
kali> sudo nmap -sV -p 445,3389 10.10.0.10
```

**not run.** Representative:

```
445/tcp  open  microsoft-ds   Windows Server 2022 Standard 20348 microsoft-ds
3389/tcp open  ms-wbt-server  Microsoft Terminal Services
Service Info: OS: Windows; CPE: cpe:/o:microsoft:windows
```

Version detection is the bridge to vulnerability research: an exact version lets you look up known issues. (The general methodology of turning a version into an exploit is the companion penetration-testing book's territory; here we care that the scan *produces* the version.)

### 4.5 The Nmap Scripting Engine

Nmap ships with hundreds of **NSE** scripts that do focused enumeration. A few you will reach for constantly:

```
kali> nmap -p 445 --script smb-os-discovery,smb2-security-mode 10.10.0.10
kali> nmap -p 389 --script ldap-rootdse 10.10.0.10
kali> nmap -p 53 --script dns-srv-enum --script-args dns-srv-enum.domain=lab.local 10.10.0.10
```

**not run.** `smb-os-discovery` names the OS and domain over SMB; `ldap-rootdse` dumps the directory's root attributes (naming contexts, the DC's own name); `dns-srv-enum` asks DNS where the domain's services live. These turn a port list into an org chart.

### 4.6 Scan loudly or quietly, and the trade

Nmap's `-T0` to `-T5` set timing from paranoid-slow to insane-fast. Slower scans spread probes out to stay under rate-based detection; faster scans finish before anyone looks but light up every counter. There is no "stealthy" scan against a competent defender — there is only slower. The honest framing, and the one this book keeps, is that scanning is inherently detectable and the question is whether anyone is watching, not whether you can be invisible. We do not teach evasion of a specific IDS, because that is tradecraft for staying hidden on networks you should not be on; we teach what the scan is and how the defender catches it.

### Detect and defend

**Detect.** A port scan is one source touching many ports or many hosts in a short window — a shape that stands out sharply in flow logs and that every IDS/IPS (Snort, Suricata, Zeek) and modern firewall flags. On Windows, Event ID 5156 (Windows Filtering Platform allowed a connection) in bulk from one source is a tell. ARP-based discovery is quieter but shows as one MAC asking "who-has" for the whole subnet, which Zeek and arpwatch catch.

**Defend.** You cannot stop reconnaissance entirely on a flat network, so you shrink what it finds and make it loud. Segment the network with VLANs and firewalls so a foothold sees only its own segment (Chapter 7 shows why this matters so much). Put an IDS where it can see east-west traffic, not just the perimeter. Disable unused services so there is less to find. And deploy a few honeypot hosts or ports — nothing legitimate ever connects to them, so a single probe is a high-confidence alarm.

### Exercises

1. From Kali, run `nmap -sn` across your lab subnet and list the live hosts. Identify each by its role from Section 2.3.
2. SYN-scan `dc01` and `target01`. Which open ports let you tell the domain controller from the Linux target at a glance?
3. Run `smb-os-discovery` against `files01` and record the OS and domain it reports.
4. Watch one of your own scans with `tcpdump` on the target while it runs. How many packets does a top-1000 SYN scan send, roughly, and why is that easy to flag?

### Solutions

1. You should see five hosts (`dc01`, `ws01`, `files01`, `target01`, `kali`). If a Windows host is missing, its firewall may be dropping the discovery probe — on a local segment nmap's ARP discovery still finds it, so a missing Windows host usually means it is powered off or on the wrong network.
2. The DC shows the Kerberos/LDAP/global-catalog cluster (88, 389, 445, 3268); the Linux target shows a different mix (often 22 for SSH, 139/445 if Samba is installed, plus whatever vulnerable services you set up). The 88+3268 pair is the unambiguous DC signature.
3. Expect something like "Windows Server 2022 Standard", domain `LAB`, and the FQDN `files01.lab.local`. This one script often hands you the domain name and host naming convention for free.
4. A top-1000 SYN scan sends on the order of 1000+ packets to a single host in a second or two — one `SYN` per port. That burst of connection attempts from one source to a thousand ports is exactly the pattern IDS rules and flow analytics are tuned to catch; it looks nothing like normal traffic.

## Chapter 5: Service enumeration

Scanning tells you a port is open. Enumeration asks the service behind it to tell you about itself — users, shares, versions, configuration — and services are astonishingly chatty. On most networks, enumeration, not exploitation, is what wins, because so many services hand out information to anyone who asks. This chapter walks the services you meet most, and builds a small enumeration tool of your own so you understand what the big ones are doing.

### 5.1 The banner is the first sentence

Many services announce themselves the instant you connect — a greeting line with the software and often the exact version. You do not need a heavy tool to read it; a socket will do. Here is a banner grabber, and to prove it works without touching anyone else's machine, the demo stands up two fake local services and reads their greetings.

```python
import socket

def grab_banner(host, port, timeout=2.0):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        s.connect((host, port))
        try:
            return s.recv(1024).decode(errors="replace").strip()
        except socket.timeout:
            return "(no banner within timeout)"

# Against a lab host you would call, e.g.:
# print(grab_banner("10.10.0.30", 25))    # SMTP
# print(grab_banner("10.10.0.30", 22))    # SSH
```

Run against two local stand-in services greeting like a real SMTP and SSH daemon, the output is:

```
127.0.0.1:2525 -> '220 files01.lab.local ESMTP Postfix (Ubuntu)'
127.0.0.1:2222 -> 'SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6'
```

That is real, run output (the full demo that launches the fake services is in Appendix E). Those two lines alone give the hostname, the mail software, the SSH version and the Linux distribution. For a defender, the lesson is the mirror image: your service banners are free intelligence, and trimming them (Section 5.7) costs an attacker time.

### 5.2 SMB: the Windows goldmine (445)

Server Message Block is where Windows enumeration lives. Even before you have credentials, SMB often allows a **null session** or **guest** access that lists shares and sometimes users. The tools of choice on Kali are `smbclient`, `enum4linux-ng`, and `netexec` (the maintained successor to CrackMapExec).

```
kali> smbclient -L //10.10.0.30 -N                 # list shares, null session
kali> netexec smb 10.10.0.0/24                      # sweep SMB across the subnet
kali> netexec smb 10.10.0.30 -u '' -p '' --shares   # anonymous share listing
kali> enum4linux-ng -A 10.10.0.30                   # everything: OS, shares, users, policy
```

**not run.** A `netexec` sweep is one of the most useful first moves in a Windows network; representative output:

```
SMB  10.10.0.10  445  DC01    [*] Windows Server 2022 Build 20348 x64 (name:DC01) (domain:lab.local) (signing:True) (SMBv1:False)
SMB  10.10.0.30  445  FILES01 [*] Windows Server 2022 Build 20348 x64 (name:FILES01) (domain:lab.local) (signing:False)
```

Read the last two fields like an attacker: `signing:False` on `files01` means SMB signing is off, which is the precondition for the NTLM relay attack in Chapter 14. The tool just told you where to go.

### 5.3 LDAP: querying the directory (389)

In a domain, LDAP lets you read Active Directory's database. Anonymous binds are usually disabled on modern DCs, but even then the **RootDSE** is readable and names the directory. With any valid domain credential — even the lowest-privileged user — LDAP will enumerate every user, group, computer and much of the configuration. That is by design, and it is why a single weak password is so dangerous in AD. We spend Chapter 12 here.

```
kali> nmap -p389 --script ldap-rootdse 10.10.0.10
kali> ldapsearch -x -H ldap://10.10.0.10 -b '' -s base    # RootDSE, anonymous
```

**not run.**

### 5.4 SNMP: the forgotten informant (161/UDP)

Simple Network Management Protocol runs on routers, printers, switches and servers, and version 1/2c "authenticates" with a plaintext **community string** that is very often left as the default `public` (read) or `private` (write). With it, SNMP will read out interfaces, routes, running processes, installed software, and on Windows even local users.

```
kali> snmpwalk -v2c -c public 10.10.0.40
kali> onesixtyone 10.10.0.0/24 public          # find hosts answering 'public'
```

**not run.** SNMP is a quiet favourite precisely because people forget it is running.

### 5.5 Other services you will meet

- **NFS (2049):** `showmount -e 10.10.0.40` lists exported shares; misconfigured exports let anyone mount them.
- **DNS (53):** try a zone transfer with `dig axfr lab.local @10.10.0.10` — misconfigured DNS servers hand over the whole zone, which is the entire internal map.
- **SMTP (25):** `VRFY` and `RCPT TO` can confirm whether usernames exist.
- **RDP (3389) / SSH (22):** rarely enumerable beyond version, but prime targets for credential attacks once you have a user list.
- **Web (80/443):** vast topic owned by the companion web book; here, note the server banner and move on.

### 5.6 A small enumeration sweep of your own

Putting Section 5.1 together with the subnet maths from Chapter 3 gives a tiny multi-host port-and-banner sweeper — enough to understand what the big tools automate. It uses only the standard library.

```python
import socket, ipaddress
from concurrent.futures import ThreadPoolExecutor

COMMON = {21:"ftp",22:"ssh",25:"smtp",80:"http",110:"pop3",
          139:"netbios",389:"ldap",443:"https",445:"smb",3389:"rdp"}

def probe(ip, port, timeout=0.5):
    with socket.socket() as s:
        s.settimeout(timeout)
        if s.connect_ex((str(ip), port)) != 0:
            return None
        try:
            s.settimeout(0.5)
            banner = s.recv(128).decode(errors="replace").strip()
        except Exception:
            banner = ""
        return (str(ip), port, COMMON.get(port, "?"), banner)

def sweep(cidr):
    net = ipaddress.ip_network(cidr)
    tasks = [(ip, p) for ip in net.hosts() for p in COMMON]
    with ThreadPoolExecutor(max_workers=200) as ex:
        for r in ex.map(lambda a: probe(*a), tasks):
            if r:
                print(f"{r[0]:15} {r[1]:5} {r[2]:8} {r[3]}")

# sweep("10.10.0.0/24")   # run this against your lab, never anything else
```

This is `nmap` in miniature: a connect scan with banner capture. Running it against your lab is a good way to feel what a thousand short-lived connections look like — and then to open the target's logs and see them from the other side.

### 5.7 Detect and defend

**Detect.** Enumeration looks like unusual access to information services: anonymous or null SMB sessions (Windows Event ID 4624 with an anonymous logon, or SMB tree-connect logs), LDAP queries from unexpected hosts, SNMP reads from a non-management station, and failed `VRFY`/zone-transfer attempts. A sudden read of *all* users over LDAP from a workstation is especially telling.

**Defend.** Turn off what you do not need and lock down what you do. Disable SMBv1 entirely and require SMB signing (this alone kills the relay attack of Chapter 14). Disable anonymous/null SMB and LDAP binds. Replace SNMP v1/v2c with v3 (which has real authentication) or at least change community strings and restrict SNMP to management hosts. Restrict DNS zone transfers to known secondaries. Trim service banners where you can. And log and alert on the information-gathering patterns above, because enumeration is the step between a foothold and real damage — catching it is catching the attacker early.

### Exercises

1. Use the banner grabber in Section 5.1 against `target01`'s SSH and any other text services you set up. Record the versions.
2. Run a `netexec smb` sweep of the lab. Which host has `signing:False`? Note it — you will relay to it in Chapter 14.
3. If you enabled SNMP with the `public` string on `target01`, `snmpwalk` it and find the list of running processes. Then change the community string and confirm the walk fails.
4. Run the Section 5.6 sweeper against your lab subnet, then look at the scan from the target with `tcpdump`. Compare its output to a real `nmap -sT` of the same host.

### Solutions

1. SSH banners reveal the OpenSSH version and often the distribution patch level (as in the run output in 5.1). That version is enough to look up whether the host is missing security updates.
2. In the sample network it is `files01`. On a real engagement, every `signing:False` SMB server is a relay target and belongs on your findings list regardless of whether you exploit it.
3. `snmpwalk -v2c -c public 10.10.0.40` with a readable string returns a long tree including `hrSWRunName` (process names) and interface and route tables. After changing the string, the same command hangs and times out, because the device no longer answers that community — the "authentication", such as it is, is just that string.
4. Your sweeper and `nmap -sT` produce near-identical traffic: a full TCP handshake per port, then a close. That is the point — the big tools are faster and smarter about retries and service matching, but the fundamental footprint is the same, which is why both are equally visible to a watching defender.

## Chapter 6: Machine-in-the-middle on the LAN

A machine-in-the-middle (MITM) attack puts the attacker between two parties so their traffic flows through the attacker's machine. On a switched LAN the classic route in is **ARP spoofing**, which abuses the trust gap from Section 3.3. This chapter explains exactly how it works, down to the bytes, so you understand it and — more importantly — can detect and stop it. It does not hand you a point-and-shoot tool, because the goal is comprehension and defence, not a weapon; the lab exercises use the standard, well-known tools under your own control.

### 6.1 The idea

Two machines on a switch, `ws01` (10.10.0.20) and the gateway (10.10.0.1), talk to each other via the switch, which sends each one only its own frames. The attacker wants to see that traffic. ARP has no authentication, so the attacker sends:

- to `ws01`, an ARP reply saying "10.10.0.1 is at **the attacker's** MAC";
- to the gateway, an ARP reply saying "10.10.0.20 is at **the attacker's** MAC".

Both victims update their ARP caches and start sending the other's traffic to the attacker. If the attacker enables IP forwarding and passes the frames along to the real destination, neither victim notices anything beyond a tiny extra hop — and the attacker reads (and could alter) everything in between. If the attacker does *not* forward, it is a denial of service instead.

### 6.2 The frame, exactly

An ARP-spoofing tool sends a 42-byte frame: a 14-byte Ethernet header and a 28-byte ARP message. Building one from bytes (run output below) shows there is no magic and no secret — just fields anyone can fill in.

```python
import struct
def mac(m): return bytes(int(b,16) for b in m.split(":"))
def ip(i):  return bytes(int(o) for o in i.split("."))

def build_arp(op, src_mac, src_ip, dst_mac, dst_ip):
    eth = mac(dst_mac) + mac(src_mac) + struct.pack("!H", 0x0806)      # ethertype ARP
    arp = struct.pack("!HHBBH", 1, 0x0800, 6, 4, op)                  # hw/proto types, lens, op
    arp += mac(src_mac) + ip(src_ip) + mac(dst_mac) + ip(dst_ip)
    return eth + arp

# op=2 is an ARP *reply*; this one lies that 10.10.0.1 is at the attacker's MAC
frame = build_arp(2, "de:ad:be:ef:00:01", "10.10.0.1",
                     "00:0c:29:11:22:33", "10.10.0.20")
print("frame length:", len(frame), "bytes")
print("hex:", frame.hex())
```

Run output:

```
frame length: 42 bytes
hex: 000c29112233deadbeef000108060001080006040002deadbeef00010a0a0001000c291122330a0a0014
ARP opcode in frame: 2 (1=request, 2=reply)
```

The dangerous field is the ARP *sender* pair near the middle: `deadbeef0001` (the attacker's MAC) paired with `0a0a0001` (10.10.0.1, the gateway's IP). The frame claims the gateway's address belongs to the attacker's card. Nothing in ARP lets `ws01` tell this reply from a true one. That single missing check is the whole vulnerability.

Building the frame is legal and instructive. **Spraying it continuously at machines to redirect their traffic is the attack, and it belongs only in your lab, against your own VMs.** We stop at the structure; the lab exercise uses a maintained tool so you are not running home-grown packet code at other people's machines.

### 6.3 Doing it safely in the lab

In the lab, the standard tools are `ettercap`, `bettercap` and `arpspoof` (from `dsniff`). A typical lab run with `bettercap` between `ws01` and the gateway:

```
kali> sudo sysctl -w net.ipv4.ip_forward=1        # forward, so it's MITM not DoS
kali> sudo bettercap -iface eth0
> set arp.spoof.targets 10.10.0.20
> arp.spoof on
> net.sniff on
```

**not run** (no interface/tool in the writing sandbox). With both victims poisoned and forwarding on, `net.sniff` shows their plaintext traffic passing through. Point it only at lab VMs you own.

### 6.4 What MITM does and does not get you

This is the part beginners overestimate. A machine-in-the-middle position lets you read and modify traffic that is not protected end-to-end. In 2026 most important traffic *is* protected: HTTPS, SSH, modern SMB and LDAPS are encrypted and authenticated, so sitting in the middle gets you ciphertext, not passwords. What MITM still yields:

- **Plaintext protocols** that remain: some internal HTTP, FTP, Telnet, SNMP, legacy database and mail connections.
- **Metadata**: who talks to whom, when, how much — useful for mapping.
- **Downgrade and poisoning opportunities**: not decrypting TLS, but capturing authentication material from protocols that leak it. The most important of these in a Windows network is name-resolution poisoning, below, which feeds the NTLM attacks in Chapter 14.

Trying to break TLS in the middle means presenting a forged certificate, which a correctly configured client rejects with a loud warning. That is a social-engineering and misconfiguration problem, not a cryptographic one, and it is out of scope here.

### 6.5 The cousin that matters more: LLMNR/NBT-NS poisoning

Windows has a bad habit: when DNS fails to resolve a name, clients fall back to broadcast name resolution (LLMNR and NBT-NS) that asks the *whole local segment* "does anyone know where `fileserver` is?" An attacker on the segment simply answers "yes, it's me". The victim then tries to authenticate to the attacker, handing over an NTLMv2 challenge-response that can be cracked offline or relayed. The tool is `responder`:

```
kali> sudo responder -I eth0
```

**not run.** This is a MITM-family attack by *answering a question nobody should broadcast*, and it is one of the most productive moves in real Windows networks. We pick it up properly in Chapter 14, because what you do with the captured hash is a Kerberos/NTLM story.

### 6.6 Detect and defend

**Detect.** ARP spoofing has clear signatures: a MAC address suddenly claiming an IP it did not have, the *same* MAC answering for several IPs (the attacker impersonating gateway and victims at once), and a flood of unsolicited ARP replies. Tools built for this — `arpwatch`, Zeek's ARP analyser, and most managed switches' "dynamic ARP inspection" logs — alert on a changed IP→MAC binding. On a single host you can watch your own ARP table: if the gateway's MAC changes, be suspicious. For LLMNR/NBT-NS poisoning, the tell is a host answering LLMNR/NBT-NS queries that is not a legitimate server, and `responder`-style replies to names that do not exist.

**Defend.** The structural fixes are at the switch and in configuration:

- **Dynamic ARP Inspection (DAI)** with **DHCP snooping** on managed switches drops ARP replies that do not match the switch's trusted DHCP-learned bindings. This kills classic ARP spoofing on the wire.
- **Port security** limits how many MACs a port may use and can shut a port that misbehaves.
- **Static ARP entries** for critical hosts (gateways, DCs) on sensitive machines stop those bindings being overwritten.
- **Disable LLMNR and NBT-NS** by Group Policy so clients stop broadcasting name queries at all — this single change removes `responder`'s best trick across the whole domain.
- **Encrypt everything end-to-end** so that even a successful MITM yields ciphertext: HTTPS internally, LDAPS not LDAP, SMB signing and encryption, SSH not Telnet.

Notice how many of these you already met as enumeration defences. Defence compounds: SMB signing stops relay, encryption neuters sniffing, and disabling LLMNR removes a whole attack class.

### Exercises

1. Run the Section 6.2 code and identify, in the hex, the two bytes that hold the ARP opcode and the four bytes that hold the spoofed sender IP. Change the opcode to a request (1) and re-read the frame.
2. In the lab, with a snapshot taken first, use `bettercap` or `arpspoof` to put Kali between `ws01` and the gateway with forwarding **on**. Confirm `ws01` still has connectivity, then with forwarding **off** observe the denial of service. Roll back the snapshot.
3. On `ws01`, record the gateway's MAC in the ARP table (`arp -a`) before and during the attack. What changed, and how would a monitoring tool catch it?
4. Enable (or simulate) Dynamic ARP Inspection or set a static ARP entry for the gateway on `ws01`, then repeat the attack. What happens?

### Solutions

1. The opcode is the two bytes at offset 20–21 of the frame (`0002` in the reply); the spoofed sender IP `0a0a0001` (10.10.0.1) follows the sender MAC in the ARP body. Setting the opcode to `0001` makes it an ARP *request*; spoofers often use requests too, because many hosts cache the sender of a request as readily as a reply.
2. With forwarding on, `ws01` browses normally while Kali sees the traffic — a true MITM. With forwarding off, `ws01` loses connectivity because its packets to the "gateway" arrive at Kali and go nowhere. This is why a careless spoof is really a DoS.
3. During the attack, the gateway's entry in `ws01`'s `arp -a` shows the **attacker's** MAC instead of the router's. A monitor like `arpwatch` sees the IP→MAC binding change and the attacker's MAC answering for multiple IPs, and alarms on both.
4. With a static ARP entry for the gateway, `ws01` ignores the spoofed replies and keeps the correct binding, so the MITM fails for that host. With DAI on the switch, the spoofed replies are dropped before they reach anyone, and the attacker's port may be shut down — the attack fails network-wide. This is the difference between a host fix and a fabric fix.

## Chapter 7: Pivoting

A network is rarely flat. You land on one machine — a foothold — and the things you actually want are on segments you cannot reach directly, behind firewalls that only let the foothold through. **Pivoting** is using that foothold as a stepping stone to reach what is beyond it. It is the skill that turns a single compromised host into access across a whole network, and it is exactly what segmentation (Chapter 4's defence) is meant to slow down.

### 7.1 Why pivoting exists

Recall the lab layout. Suppose Kali (10.10.0.50) compromises `files01` (10.10.0.30), and there is a second segment — a "server" VLAN on `10.10.1.0/24` — that only `files01` can reach, holding a database at `10.10.1.9`. Kali cannot route to `10.10.1.9` directly; the firewall drops it. But `files01` can. Pivoting means sending Kali's traffic *through* `files01` so that, from the database's point of view, the connection comes from the allowed host.

Build this in the lab by giving `files01` a second NIC on a new `lab-net-2` (10.10.1.0/24) with a target on it, and firewalling so Kali cannot reach `lab-net-2` directly. Now you have a real pivot to practise against.

### 7.2 The mechanism, in miniature

Every pivot is some form of relay: accept a connection here, pass its bytes to there, pass the answers back. A minimal local forwarder makes the plumbing concrete (run output below): it listens on one port and splices each connection to another, copying bytes both ways.

```python
def pipe(a, b):
    while True:
        d = a.recv(4096)
        if not d: break
        b.sendall(d)

def forwarder(listen_port, target_host, target_port):
    s = socket.socket(); s.bind(("127.0.0.1", listen_port)); s.listen(1)
    client, _ = s.accept()
    upstream = socket.socket(); upstream.connect((target_host, target_port))
    threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
    pipe(upstream, client)
```

With an "internal" service on port 9100 and the forwarder on 9000, a client that connects to 9000 reaches the internal service transparently:

```
internal-service saw: hello through the pivot
```

That is real, run output. A forwarder on the foothold does the same across segments: Kali connects to `files01`, and `files01` relays to `10.10.1.9`. Real pivots use hardened, encrypted versions of this, but the idea is exactly the three lines of `pipe`.

### 7.3 SSH tunnels: the everyday pivot

If the foothold runs SSH (or you can SSH into it), you get pivoting for free, encrypted, with no extra tools. Three forms:

**Local forward (`-L`)** — expose one remote service on your own machine:

```
kali> ssh -L 9000:10.10.1.9:5432 user@10.10.0.30
# now localhost:9000 on Kali reaches the database at 10.10.1.9:5432 via files01
```

**Dynamic forward (`-D`)** — a SOCKS proxy that reaches *anything* the foothold can:

```
kali> ssh -D 1080 user@10.10.0.30
# localhost:1080 is now a SOCKS proxy into files01's networks
```

**Remote forward (`-R`)** — bring a service on the foothold's network back to a listener, useful when the foothold cannot accept inbound connections but can dial out.

**not run** (no SSH server in the writing sandbox), but these are the exact commands, and the `-L`/`-D` forms are what you will use most.

### 7.4 proxychains: dragging other tools through the tunnel

A SOCKS proxy is only useful if your tools use it. `proxychains` forces any program's connections through a SOCKS proxy. Point it at the `-D 1080` tunnel and your scanners and clients now operate from the foothold's vantage point:

```
kali> echo "socks5 127.0.0.1 1080" | sudo tee -a /etc/proxychains4.conf
kali> proxychains nmap -sT -Pn -p 5432 10.10.1.9
kali> proxychains netexec smb 10.10.1.0/24
```

**not run.** Two practical notes. Proxychains needs TCP connect scans (`-sT`) and `-Pn`, because a SOCKS proxy cannot carry raw SYN packets or ICMP ping. And it is slow — tunnelled scans crawl — so scan narrowly once you are pivoting.

### 7.5 Purpose-built pivots

Beyond SSH, dedicated tools make multi-hop pivoting manageable:

- **Chisel** — a single Go binary that builds an encrypted TCP/SOCKS tunnel over HTTP, handy when only web ports are allowed outbound.
- **Ligolo-ng** — creates a virtual network interface on the attacker box so the remote network appears as ordinary routes; widely liked because your tools need no proxychains wrapper.
- **Metasploit's `autoroute`/`socks_proxy`** — if your foothold is a Meterpreter session, these add routes through it and expose a SOCKS proxy to the rest of the framework.

These are lab-and-engagement tools; use them against your own segments. The principle is identical to Section 7.2 — relay bytes across a boundary — wrapped in encryption, multiplexing and convenience.

### 7.6 Double pivots

Real networks nest. You pivot through `files01` into `10.10.1.0/24`, compromise `10.10.1.9`, and find *it* can reach a third segment `10.10.2.0/24`. Now you chain: a tunnel through the first foothold, and a second tunnel through the second, so traffic flows Kali → files01 → 10.10.1.9 → 10.10.2.x. Tools like Ligolo-ng and Chisel are popular precisely because they keep multi-hop chains from becoming unmanageable. In the lab, add a third segment and practise the chain once; it cements the mental model that each hop only needs to reach the next.

### 7.7 Detect and defend

**Detect.** A pivot makes a host behave unlike itself. A workstation or file server suddenly initiating many outbound connections to a new subnet, long-lived encrypted sessions to odd ports, SSH where SSH is not normal, or a server that starts port-scanning its neighbours — all are anomalies that flow monitoring and EDR flag. Tunnelling tools over HTTP (Chisel) show as unusually long, high-volume "web" sessions to a single endpoint. Internal east-west scanning from a server is a strong signal, which is why Chapter 4's advice to watch east-west traffic matters here too.

**Defend.** Pivoting lives or dies on reachability, so the defence is **segmentation**:

- Put sensitive systems on their own VLANs/subnets with firewall rules that permit only the specific flows they need, denying the rest by default. A foothold that can only reach three ports on two hosts is a poor pivot.
- Apply **host-based firewalls** so that even within a segment, machines accept only expected connections — this blunts lateral movement between peers.
- Use a **tiered administration** model (Chapter 16) so that compromising a workstation does not hand over credentials that work on servers.
- Monitor and restrict outbound traffic (egress filtering); a foothold that cannot dial out cannot easily build a reverse tunnel.

The theme of Part II closes here: scanning, enumeration, MITM and pivoting are all amplified by flat, permissive, over-sharing networks, and all blunted by segmentation, least privilege, encryption and watching the traffic that crosses internal boundaries.

### Exercises

1. Run the Section 7.2 forwarder locally and confirm a client hitting the listen port reaches the "internal" service. Add a second forwarder in front of the first and convince yourself a two-hop chain still works.
2. In the lab, build `lab-net-2` behind `files01` with a service Kali cannot reach directly. Use `ssh -L` to reach it from Kali, and confirm Kali cannot reach it without the tunnel.
3. Set up `ssh -D 1080` and use `proxychains` to `netexec smb` the hidden segment. Why must you use `-sT -Pn` with nmap through the proxy?
4. From `files01`'s logs or a flow monitor, describe what the pivot looked like to a defender watching that host.

### Solutions

1. The single forwarder relays the client to the internal service (the run output). Chaining a second forwarder in front — client → fwd A → fwd B → service — still works because each stage only cares about copying bytes to the next; this is exactly why multi-hop pivots are possible.
2. Before the tunnel, a direct connection from Kali to the hidden service times out (the firewall drops it). With `ssh -L 9000:<hidden>:<port> user@files01`, `localhost:9000` on Kali reaches it, because the traffic now originates from `files01`, which is allowed.
3. A SOCKS proxy relays established TCP connections; it cannot send raw SYN packets (so `-sS` fails) or ICMP echo (so host discovery fails). `-sT` uses full TCP connects that the proxy can carry, and `-Pn` skips ping so nmap does not discard the host as "down".
4. The defender sees `files01` — a file server — suddenly making outbound connections into a new subnet and possibly scanning it, plus an unusual long-lived SSH session inbound from a workstation. Servers that start acting like scanners are a classic lateral-movement signature.

---

# Part III — The air

> **Read this before Part III.** Every wireless technique in these chapters is shown against **your own access point** — a router you own and control, ideally a dedicated test AP on the isolated lab. Putting a wireless card into monitor mode and capturing frames sweeps up whatever is in the air around you, and capturing or attacking a network you do not own breaks interception and computer-misuse law even if you never connect to it (Section 1.3). "My own AP" is not a suggestion; it is the line that keeps this lawful.

## Chapter 8: How Wi-Fi works

Wireless attacks make no sense until you can picture what is actually flying through the air. This chapter is the 802.11 primer: frames, channels, how a device joins a network, and how the security protocols evolved from the broken (WEP) to the current (WPA3). Chapter 9 then tests WPA2 on your own AP, and the maths there will be obvious because of what you learn here.

### 8.1 The hardware reality

Wi-Fi is radio. An access point (AP) and its clients share a channel — a slice of the 2.4 GHz, 5 GHz or 6 GHz band — and take turns transmitting. Two hardware facts shape everything an attacker can do:

- A normal wireless card only hands your operating system frames addressed to it, already decrypted if it has the key. To see *all* frames in the air, raw, you need the card in **monitor mode**, and not every chipset supports it. Testers buy adapters known to work (common choices use Atheros or Ralink/MediaTek chipsets and support monitor mode and packet injection).
- Radio is a shared broadcast medium. Unlike a switched wire (Chapter 3), there is no switch deciding who hears what — everyone in range hears every frame. Encryption, not the medium, is what keeps traffic private. That is why a weak wireless cipher is catastrophic: the ciphertext is already in everyone's hands.

### 8.2 The three kinds of 802.11 frame

802.11 frames come in three families, and attackers care about each differently:

- **Management frames** set up and tear down the relationship between client and AP: *beacons* (the AP advertising itself), *probe requests/responses* (clients and APs finding each other), *authentication* and *association*, and *deauthentication/disassociation*. Historically these were unprotected, which is the root of deauthentication attacks (Section 8.5).
- **Control frames** coordinate access to the channel (RTS/CTS, ACK). Rarely attacked directly.
- **Data frames** carry the actual payload — your encrypted traffic.

A monitor-mode capture shows all three. Beacons alone map every nearby network: SSID, channel, supported security, and the AP's MAC (its BSSID).

### 8.3 How a client joins

The join sequence is worth knowing because several attacks impersonate steps of it:

1. **Discovery.** The client either listens for beacons or sends probe requests; APs answer. (Probe requests leak the names of networks a device has previously joined — a privacy issue in its own right.)
2. **Authentication.** In modern WPA2/WPA3 this is a near-empty "open system" step; the real authentication comes later.
3. **Association.** The client asks to join; the AP assigns it an association ID.
4. **The key exchange.** For WPA2-Personal this is the **4-way handshake** (Chapter 9); for WPA3 it is the **SAE/Dragonfly** handshake (Chapter 10). This is where the client proves it knows the password and both sides derive session keys.
5. **Data.** Encrypted frames flow.

### 8.4 The security protocols, from broken to current

| Protocol | Year | Status | One-line verdict |
| --- | --- | --- | --- |
| WEP | 1999 | Broken | Trivially cracked in minutes; never acceptable |
| WPA (TKIP) | 2003 | Broken | A stopgap over WEP hardware; also deprecated |
| WPA2 (CCMP/AES) | 2004 | Legacy, mostly OK | Strong cipher, but personal mode is offline-crackable if the passphrase is weak |
| WPA3 (SAE) | 2018 | Current | Resists offline cracking; the target to deploy |

**WEP** used RC4 with a short, reused initialisation vector; its flaws let an attacker recover the key from enough captured traffic. It is dead, and you will only meet it on ancient gear. **WPA** patched WEP hardware with TKIP and is also deprecated. **WPA2** brought AES-CCMP, which is cryptographically sound; its weakness is not the cipher but that in *Personal* (pre-shared key) mode an attacker who captures the handshake can guess passphrases offline, forever, with no further contact (Chapter 9). **WPA3-Personal** replaces the handshake with SAE, which is resistant to that offline guessing — a genuinely important upgrade (Chapter 10).

A second axis is **Personal vs Enterprise**. Personal uses one shared passphrase for everyone. Enterprise (802.1X/EAP) authenticates each user individually against a RADIUS server, so there is no single passphrase to crack and each user can be revoked. Enterprise has its own attack surface (rogue RADIUS, EAP downgrade) that is beyond this book's lab scope, but knowing the distinction matters: the attacks in Chapter 9 are against *Personal* mode.

### 8.5 Deauthentication: the unprotected management frame

For most of Wi-Fi's history, management frames were not authenticated, so anyone could forge a **deauthentication** frame telling a client "the AP is disconnecting you". The client believes it and drops off — then usually reconnects, performing a fresh 4-way handshake. Attackers used this for two things: a nuisance denial of service, and, more importantly, to *force a handshake* they could capture (Chapter 9). The fix is **Management Frame Protection (802.11w)**, which authenticates these frames; it is mandatory in WPA3 and optional in WPA2. On an AP that enforces 802.11w, forged deauths are ignored.

### Detect and defend (wireless, in general)

**Detect.** A wireless intrusion-detection system (WIDS) watches the air for the signatures of these attacks: floods of deauthentication frames, multiple APs advertising the same SSID (a possible evil twin, Chapter 10), and unexpected BSSIDs. Enterprise wireless controllers include WIDS; open tools like Kismet do the same.

**Defend.** The wireless hygiene that defeats most of Part III: run **WPA3**, or WPA2 with a **long random passphrase** and **802.11w** enabled; use **Enterprise (802.1X)** where you can so there is no shared secret; hide nothing in "hidden SSIDs" (they are not a security control); and separate guest and IoT devices onto their own SSIDs/VLANs so a weak device cannot reach anything that matters.

### Exercises

1. In monitor mode on your test adapter, capture beacons near you (your own networks) and list the SSID, BSSID, channel and security of each. Which use WPA2 and which WPA3?
2. Explain why radio being a shared broadcast medium makes encryption the only thing protecting Wi-Fi traffic, and contrast this with a switched wire.
3. Describe the five steps a client takes to join a WPA2 network, and name which step the 4-way handshake is.
4. Why does enabling 802.11w (Management Frame Protection) stop both deauthentication denial-of-service and the handshake-capture trick that depends on it?

### Solutions

1. Your capture should show each nearby network's beacon with its parameters; WPA2 vs WPA3 appears in the robust-security-network information in the beacon (WPA3 advertises SAE). The exercise is about reading the air, not attacking it — list only your own networks.
2. On radio, every device in range physically receives every frame, so there is no equivalent of a switch withholding traffic; the only thing stopping a listener from reading it is that it is encrypted. On a switched wire, the switch itself limits who receives a frame, so even unencrypted traffic is not automatically visible to everyone.
3. Discovery (beacons/probes), authentication (open-system placeholder), association, the 4-way handshake (the key exchange — this is the one that proves knowledge of the passphrase and derives session keys), then encrypted data.
4. Both attacks rely on forging a management frame the client will believe. 802.11w authenticates management frames, so a forged deauth is rejected; the client is not kicked off, so the attacker cannot cause the disconnect-reconnect that yields a fresh handshake.

## Chapter 9: Testing your own WPA2 network

This is the chapter people come to the book for, so here is the discipline up front: **everything here targets an access point you own.** Set up a spare router (or your main one, briefly, with a throwaway passphrase) as a WPA2-Personal network you control, and attack that. The techniques are the same ones used criminally against other people's Wi-Fi, which is exactly why doing them to anyone else's network is a crime. We also do the thing the library insists on: compute the cryptography ourselves, so WPA2's one real weakness is not a magic trick but arithmetic you can run.

### 9.1 What WPA2-Personal actually protects

When a client joins a WPA2-Personal network it runs the **4-way handshake** with the AP. Both sides already share the passphrase; the handshake proves each knows it and derives fresh per-session keys without ever sending the passphrase over the air. The chain of keys:

1. The passphrase and the network name (SSID) are stretched into a 256-bit **Pairwise Master Key (PMK)** using PBKDF2-HMAC-SHA1 with 4096 iterations and the SSID as salt. The PMK is the same for the whole life of the passphrase.
2. During the handshake, the AP and client exchange two random **nonces** (ANonce, SNonce) and their MAC addresses, and combine them with the PMK to derive a per-session **Pairwise Transient Key (PTK)**.
3. Part of the PTK, the **Key Confirmation Key (KCK)**, signs the handshake messages with a **MIC** (message integrity code). The MIC is how each side proves it derived the same keys — that is, knows the passphrase.

The weakness is not in any of this cryptography. It is that **everything needed to check a passphrase guess is in the captured handshake**: the SSID, the two nonces, the two MACs and the real MIC. An attacker can take a guessed passphrase, run the whole chain, compute a MIC, and compare it to the captured one — offline, at billions of guesses per second on a GPU, with no further contact with the network. A weak or common passphrase falls. A long random one does not.

### 9.2 Computing the keys yourself

Here is the entire key chain in Python, run, so you can see there is nothing hidden. First the PMK, checked against the published IEEE 802.11 test vector so you can trust the implementation:

```python
import hashlib
pmk = hashlib.pbkdf2_hmac('sha1', b'password', b'IEEE', 4096, 32)
print(pmk.hex())
# f42c6fc52df0ebef9ebb4b90b38a5f902e83fe1b135a70e23aed762e9710a12e  (matches IEEE vector)
```

That output matches the official test vector exactly (run). Now the full handshake derivation — PMK, then the PTK via the WPA2 key-derivation function, then the MIC — and the crucial demonstration that a *wrong* passphrase produces a *different* MIC:

```python
import hashlib, hmac, binascii

def pmk(passphrase, ssid):
    return hashlib.pbkdf2_hmac('sha1', passphrase.encode(), ssid.encode(), 4096, 32)

def prf512(key, label, B):                      # WPA2 PTK key-derivation function
    out = b''; i = 0
    while len(out) < 64:
        out += hmac.new(key, label + b'\x00' + B + bytes([i]), hashlib.sha1).digest()
        i += 1
    return out[:64]

def ptk(pmk_, ap, cli, anonce, snonce):
    B = min(ap,cli)+max(ap,cli)+min(anonce,snonce)+max(anonce,snonce)
    return prf512(pmk_, b"Pairwise key expansion", B)

ssid, pw = "LabNet", "correcthorse"
ap  = binascii.unhexlify("00112233aabb")
cli = binascii.unhexlify("00c0ca001122")
anonce, snonce = bytes(range(32)), bytes(range(32,64))

P   = pmk(pw, ssid)
T   = ptk(P, ap, cli, anonce, snonce)
kck = T[:16]                                    # Key Confirmation Key
eapol = b"\x01\x03\x00\x75" + b"\x00"*0x75       # stand-in EAPOL frame body
mic = hmac.new(kck, eapol, hashlib.sha1).digest()[:16]
print("MIC            :", mic.hex())

# Now a wrong guess, the same way a cracker tests a candidate:
kck_w = ptk(pmk("wrongpass", ssid), ap, cli, anonce, snonce)[:16]
mic_w = hmac.new(kck_w, eapol, hashlib.sha1).digest()[:16]
print("MIC(wrong pw)  :", mic_w.hex(), " match:", mic_w == mic)
```

Run output:

```
MIC            : 46c61230b5bf2e1ecd797bf87aff8333
MIC(wrong pw)  : 96be8e3c77695423e48cf39893071f35  match: False
```

That `match: False` is the whole attack in one line. A cracker loops over a wordlist, runs exactly this derivation for each candidate, and stops when a computed MIC equals the captured one. The passphrase that matches is the network's. Everything the real tools do is this, made fast.

### 9.3 Capturing the handshake on your own AP

To have a real handshake to crack, you capture the four EAPOL frames as a device joins your AP. The standard tools are the `aircrack-ng` suite and `hcxdumptool`.

```
kali> sudo airmon-ng start wlan0                 # put the card in monitor mode -> wlan0mon
kali> sudo airodump-ng wlan0mon                  # find your AP's BSSID and channel
kali> sudo airodump-ng -c <chan> --bssid <your-AP-BSSID> -w capture wlan0mon
# in another terminal, reconnect one of your own devices (or force it):
kali> sudo aireplay-ng --deauth 1 -a <your-AP-BSSID> -c <your-device> wlan0mon
```

**not run** (the writing sandbox has no wireless hardware). When `airodump-ng` prints `WPA handshake: <BSSID>` in the top corner, you have captured the four-frame handshake into `capture.cap`. Note the ethics: the deauth is aimed at *your own device* on *your own AP*, purely to trigger a reconnect you are entitled to observe.

### 9.4 PMKID: capturing without a client

WPA2 has a second capture path that needs no connected client at all. Many APs include a **PMKID** in the first handshake message, derived from the PMK and the MAC addresses. An attacker can request it directly from the AP and then crack the passphrase from the PMKID alone, offline, the same way. `hcxdumptool` captures it and `hcxpcapngtool` converts it for the cracker:

```
kali> sudo hcxdumptool -i wlan0mon -o pmkid.pcapng --enable_status=1
kali> hcxpcapngtool -o hash.hc22000 pmkid.pcapng
```

**not run.** The defensive takeaway is important: PMKID capture is silent (no deauth, no client needed), so you cannot rely on "noticing someone kicked a device off" to detect capture. The only real defence is a passphrase that survives offline cracking, or WPA3.

### 9.5 Cracking the captured handshake

Both capture paths end as a hash file the cracker chews on. `aircrack-ng` does it on CPU for small wordlists; `hashcat` does it on GPU and is far faster.

```
kali> aircrack-ng -w rockyou.txt -b <your-AP-BSSID> capture.cap
kali> hashcat -m 22000 hash.hc22000 rockyou.txt            # 22000 = WPA-PBKDF2/PMKID
kali> hashcat -m 22000 hash.hc22000 -a 3 '?d?d?d?d?d?d?d?d'  # 8-digit brute force
```

**not run.** Mode `22000` is hashcat's unified WPA mode covering both handshake and PMKID. The only thing that decides success is the passphrase: a dictionary word, a name, a phone number or an 8-digit PIN falls quickly; `correcthorsebatterystaple`-length random passphrases do not fall in any practical time, because each guess costs 4096 PBKDF2 iterations and the keyspace is astronomical.

### 9.6 Why passphrase strength is everything

Put numbers on it. Offline WPA2 cracking on a strong GPU runs on the order of hundreds of thousands to low millions of guesses per second (the 4096 PBKDF2 iterations deliberately slow it). A random 8-character lowercase-plus-digit passphrase is about 36^8 ≈ 2.8 trillion possibilities — crackable in time by a determined attacker. A random 12-character passphrase from the same alphabet is about 36^12 ≈ 4.7 × 10^18 — not crackable in any practical time. Every extra random character multiplies the attacker's work by the alphabet size. This is why "use a long, random passphrase" is not nagging; it is the entire defence for WPA2-Personal.

### Detect and defend

**Detect.** Handshake capture via deauth is visible as a deauthentication burst, which a WIDS or even `airodump-ng` shows. PMKID capture is essentially invisible over the air. So detection is weak by design, which throws the weight onto prevention.

**Defend.**

- **Use a long, random passphrase** (the Section 9.2/9.6 maths is the reason) — 15+ random characters, or a 5–6 word passphrase. This defeats offline cracking of both handshake and PMKID even if captured.
- **Move to WPA3-Personal** (Chapter 10), whose SAE handshake is not offline-crackable, so capture buys the attacker nothing.
- **Enable 802.11w** to stop the deauth that forces handshake capture.
- **Use WPA2/WPA3-Enterprise (802.1X)** where possible, removing the shared passphrase entirely.
- **Segregate the wireless network** so that even a cracked Wi-Fi password lands the attacker on a guest/IoT segment that cannot reach anything important — tying wireless security back to the segmentation theme of Part II.

### Exercises

1. Run the Section 9.2 code. Confirm the PMK matches the IEEE vector, then change one character of the passphrase and watch the MIC change and `match` go `False`. You have just performed, by hand, the test every WPA2 cracker automates.
2. On your own test AP, capture a 4-way handshake by reconnecting your own device. Confirm `airodump-ng` reports the handshake.
3. Set your test AP's passphrase to a word from `rockyou.txt` and crack your own capture with `aircrack-ng`. Then set it to a 16-character random passphrase and confirm the same wordlist fails.
4. Capture a PMKID from your own AP with `hcxdumptool`. Why is this path a bigger problem for defenders than handshake capture, and what single change makes both paths useless?

### Solutions

1. The PMK prints `f42c6f…10a12e`, matching the vector. Changing any character of the passphrase changes the PMK, hence the PTK, KCK and MIC, so the computed MIC no longer equals the captured one — exactly the signal a cracker uses to reject a wrong guess and accept a right one.
2. Success is `airodump-ng` showing `WPA handshake: <your BSSID>` after your device reconnects. If it never appears, you are likely on the wrong channel or not locked to the BSSID — the `-c` and `--bssid` flags matter.
3. The dictionary-word passphrase falls almost instantly because it is in `rockyou.txt`; the 16-character random passphrase is not in any wordlist and the keyspace is far too large to brute force, so the crack fails. This is the whole argument for passphrase length made concrete on your own gear.
4. PMKID capture needs no connected client and sends no deauth, so there is nothing for a defender to notice — it is silent. The single change that defeats both handshake and PMKID cracking is a passphrase strong enough to survive offline guessing (or moving to WPA3, which removes offline guessing altogether).

## Chapter 10: WPA3, rogue access points and evil twins

WPA2's weakness was offline passphrase guessing. WPA3 was designed to close it, and mostly does. But removing one weakness pushes attackers toward others — chiefly tricking a user or device into connecting to an access point the attacker controls. This chapter explains WPA3's SAE handshake and why it resists cracking, then covers rogue APs and evil twins as concepts and, above all, how to detect and defend against them. As with all of Part III, any hands-on work is against your own AP and your own devices.

### 10.1 WPA3-Personal and SAE

WPA3-Personal replaces the 4-way handshake's key setup with **SAE** (Simultaneous Authentication of Equals), based on the Dragonfly key exchange. The crucial change: SAE is a **password-authenticated key exchange**. Instead of letting an eavesdropper capture material they can grind offline, SAE makes each guess require an *interaction* with the AP or client. There is no captured value from which an attacker can test billions of passphrases alone. To test even one guess, the attacker must engage the live network, which is slow, rate-limited and detectable.

Concretely, SAE has each side commit to a value derived from the password using elliptic-curve maths, then exchange and confirm, so both derive the same key only if both know the password — and a passive listener learns nothing usable, while an active guesser gets one online try at a time. This gives WPA3-Personal **forward secrecy** too: capturing today's traffic and learning the password later still does not decrypt it. WPA3 also makes **802.11w** (protected management frames) mandatory, killing the deauth tricks of Chapter 9 on a pure-WPA3 network.

The practical upshot: against WPA3-Personal, the Chapter 9 capture-and-crack workflow simply does not apply. That is a real improvement, and the headline reason to deploy WPA3.

### 10.2 The caveats: Dragonblood and transition mode

WPA3 is not magic, and two honest caveats matter.

First, the **Dragonblood** research (2019) found implementation and side-channel flaws in early SAE deployments — timing and cache leaks that could, with effort, leak information about the password. These were implementation bugs, largely patched by vendors, not a break of SAE's design. The lesson is the usual one: keep firmware updated.

Second, and more important in practice, **WPA3 transition mode**. To support old devices, many networks run WPA3 and WPA2 on the same SSID simultaneously. An attacker can then stand up a rogue AP offering only WPA2 for that SSID and coax clients down to the WPA2 handshake, which *is* crackable (Chapter 9). So a network in transition mode inherits WPA2's crackability for any client that will accept it. A pure WPA3-only SSID does not have this problem. When you can retire the old devices, a WPA3-only network is meaningfully stronger than one in transition mode.

### 10.3 Rogue APs and evil twins

The attacks WPA3 pushes people toward do not break crypto at all — they impersonate a network so a victim connects to the attacker.

- A **rogue AP** is any unauthorised access point on (or near) a network. The classic insider version is an employee plugging a cheap AP into the office wire for convenience, creating an unmanaged door into the internal network.
- An **evil twin** is a rogue AP that *impersonates a legitimate one* — same SSID, often a stronger signal — so devices and people connect to it believing it is the real network. Once connected, the attacker is the client's gateway: a MITM position (Chapter 6) by construction, able to serve fake captive portals, strip or tamper with unprotected traffic, and harvest anything the victim types into a spoofed login page.

Evil twins are effective because devices and people identify networks by name, and a name is trivial to copy. The attack is mostly about the *connection decision*, not the cipher. This is why it survives even as encryption improves — and why the defences are about verifying identity and watching the air, not about stronger passwords.

This book does not walk through building a captive-portal credential harvester. That is a weaponised deception aimed at fooling real people, and it belongs to the social-engineering tradecraft the book deliberately leaves out (Section 1.6). What matters for a defender is understanding the shape of the attack well enough to detect and defeat it, which is the rest of the chapter.

### 10.4 Enterprise Wi-Fi and the evil twin

On WPA2/WPA3-Enterprise (802.1X), the evil-twin problem has a specific, important form. A client authenticates to a RADIUS server through an EAP method, and if the client is misconfigured to *not validate the server's certificate*, an attacker's rogue RADIUS can capture the client's credentials (for example the MSCHAPv2 challenge-response, which is then crackable offline). The defence is entirely on the client: configure devices to validate the RADIUS server certificate and to trust only the specific CA and server name. A correctly configured 802.1X client will refuse the evil twin because its certificate is wrong. Managed device configuration (via MDM/GPO) is what makes this reliable across a fleet.

### Detect and defend

**Detect.** Rogue and evil-twin APs are found by watching the air and the wire:

- A **WIDS** (wireless controller, or Kismet) alerts when a new BSSID advertises a known SSID, when two APs claim the same SSID with different BSSIDs, or when signal characteristics change suddenly — the signatures of an evil twin.
- **Wired-side rogue detection**: scanning switch ports and MAC tables for unexpected APs catches the employee-plugged-in-a-router case. Network access control (802.1X on the wire, Chapter 16) stops an unknown device getting a port at all.
- **Client-side**: unexpected certificate prompts on Enterprise Wi-Fi, or a captive portal where there should not be one, are user-visible tells worth training staff to report.

**Defend.**

- **Deploy WPA3-only** where device support allows, so offline cracking is off the table; where you must run **transition mode**, understand you keep WPA2's crackability and compensate with a strong passphrase.
- **Keep AP and client firmware updated** (the Dragonblood lesson).
- **On Enterprise Wi-Fi, enforce server-certificate validation on every client** via managed configuration — this is the single control that defeats the credential-stealing evil twin.
- **Enable 802.11w** everywhere (mandatory in WPA3) to stop the deauths that drive clients toward rogue APs.
- **Run a WIDS** and do periodic rogue-AP sweeps; **lock down wired ports** with 802.1X/NAC so a rogue AP cannot simply be plugged in.
- **Segregate wireless** from the core network so that even a successful evil twin or cracked PSK lands the attacker somewhere contained.

### Exercises

1. In your own words, explain why capturing a WPA3-Personal SAE exchange does not let an attacker crack the password offline, whereas capturing a WPA2 handshake does.
2. Your network runs WPA3 in transition mode for a few old printers. Describe the attack this enables and two ways to reduce the risk short of removing the printers.
3. Describe how you would detect an evil twin impersonating your office SSID, from both the wireless side and the wired side.
4. On Enterprise Wi-Fi, what single client-side misconfiguration makes credential theft by a rogue RADIUS possible, and what is the fix?

### Solutions

1. WPA2's captured handshake contains everything needed to test passphrase guesses offline (Chapter 9), so an attacker grinds guesses alone at GPU speed. SAE is a password-authenticated key exchange: a passive capture contains no value that lets an attacker test guesses by themselves, so each guess requires a fresh, slow, detectable interaction with the live network — which makes offline cracking infeasible.
2. Transition mode lets an attacker offer a WPA2-only rogue AP for the same SSID and crack any client that accepts the downgrade. Risk reductions short of removing the printers: use a long random passphrase so even a captured WPA2 handshake resists cracking, and put the legacy devices on a separate SSID/VLAN (ideally the old SSID WPA2-only and your real devices on a WPA3-only SSID) so the crackable network reaches nothing important.
3. Wireless side: a WIDS (or Kismet) flags a second BSSID advertising your SSID, duplicate-SSID/different-BSSID, or anomalous signal strength. Wired side: scan switch MAC tables and ports for unauthorised APs and use 802.1X/NAC so an unknown AP cannot get a working port. Staff reports of unexpected captive portals or certificate prompts are a useful third signal.
4. The misconfiguration is a client that does not validate the RADIUS server's certificate, so it will authenticate to any server presenting itself as the network — including the attacker's. The fix is to configure every client (via MDM/GPO) to validate the server certificate and trust only the specific CA and server name.

---

# Part IV — The directory

> The attacks in Part IV run against the `lab.local` domain you built in Chapter 2. They are the techniques behind a large share of real ransomware intrusions, which is exactly why you must only ever run them in your own lab. Snapshot your VMs first; several of these change the domain.

## Chapter 11: Active Directory fundamentals

Active Directory (AD) is the identity and access system that runs most corporate Windows networks. It decides who every user and computer is, what they are allowed to do, and how they prove it. Attackers target it because owning AD means owning the organisation: one path from an ordinary user to "Domain Admin" can mean control of every machine. You cannot attack — or defend — what you do not understand, so this chapter builds the model the rest of Part IV stands on.

### 11.1 Domains, trees and forests

A **domain** is a boundary of administration and replication — a set of users, computers and groups that share a directory database and security policy, named like a DNS domain (`lab.local`). The servers that hold the database and answer authentication requests are **domain controllers (DCs)**. Every DC has a full, replicated copy of the domain database.

Domains combine into **trees** (domains sharing a contiguous namespace) and **forests** (one or more trees under a common schema and configuration). The **forest**, not the domain, is the real security boundary: trusts between domains in a forest are automatic and transitive, so compromising one domain often threatens the forest. In the lab you have a single domain in a single forest, which is plenty to learn on.

### 11.2 Objects: users, computers, groups

Everything in AD is an **object** with attributes. The ones that matter most to an attacker:

- **Users** — people and service accounts. Each has a `sAMAccountName` (the login name), a password (stored as hashes on the DC), and attributes like `servicePrincipalName` that turn out to be attackable.
- **Computers** — every domain-joined machine is an object with its own account (shown with a trailing `$`, like `WS01$`) and its own password that it rotates automatically.
- **Groups** — collections that grant rights. **Domain Admins**, **Enterprise Admins** and **Administrators** are the crown jewels; membership in them is effectively total control. Groups nest, which is how a seemingly minor group can, several hops away, lead to Domain Admins (Chapter 12's whole point).

Objects live in a tree of **Organisational Units (OUs)**, which is also how Group Policy is targeted.

### 11.3 Security identifiers (SIDs) and RIDs

Windows identifies every principal by a **Security Identifier (SID)**, not by name — names can change, SIDs do not. A SID looks like `S-1-5-21-<domain>-<RID>`. The domain part is unique to your domain; the trailing **RID** (relative identifier) names the principal within it. Some RIDs are well-known: RID 500 is the built-in Administrator, 512 is Domain Admins. Attacks like DCSync and golden tickets (Chapter 15) manipulate SIDs directly, so it is worth knowing that access checks ultimately compare SIDs, not names.

### 11.4 How authentication works: NTLM and Kerberos

AD supports two authentication protocols, and both are attacked in this book.

**NTLM** is the older challenge-response scheme. The server sends a challenge; the client proves it knows the password by responding with a value computed from the password's **NT hash** (the MD4 of the password — exactly the hash you will compute in Chapter 13). NTLM's fatal properties for a defender: the response is derived from the hash, so the hash is *password-equivalent* (this is what makes "pass-the-hash" possible), and NTLM can be **relayed** (Chapter 14). Microsoft is actively deprecating NTLM, but it is still widely enabled.

**Kerberos** is the default and the more secure of the two, and understanding it is the key to Part IV. The cast:

- The **Key Distribution Center (KDC)**, which runs on every DC.
- A **ticket**, a blob the KDC issues that proves who you are to a service, encrypted so you cannot forge it.

The flow, simplified:

1. **AS-REQ / AS-REP.** At login, the client proves knowledge of its password to the KDC and receives a **Ticket Granting Ticket (TGT)**, encrypted with the secret of a special account, `krbtgt`.
2. **TGS-REQ / TGS-REP.** To use a service (say the file share on `files01`), the client presents its TGT and asks the KDC for a **service ticket** for that service's SPN. The KDC returns a ticket encrypted with the *service account's* key.
3. **AP-REQ.** The client presents the service ticket to the service, which decrypts it with its own key and is satisfied.

Three attack-relevant facts fall straight out of this. The TGT is encrypted with `krbtgt`'s key, so anyone who steals `krbtgt`'s hash can forge any TGT — a **golden ticket**. A service ticket is encrypted with the service account's key, which for a user service account is derived from its password, so a captured service ticket can be cracked offline to recover that password — **Kerberoasting**. And the AS-REP step, for accounts that do not require pre-authentication, hands out a value an attacker can crack — **AS-REP roasting**. Chapters 13 and 15 are those three facts, weaponised in the lab.

### 11.5 Service Principal Names (SPNs)

A **Service Principal Name** maps a service instance to the account that runs it — for example `MSSQLSvc/files01.lab.local:1433` pointing at `svc_sql`. Kerberos uses the SPN to know which account's key to encrypt a service ticket with. SPNs matter to attackers because any authenticated user can *ask* for a service ticket for any SPN, and if the SPN belongs to a user account (as service accounts often do), the returned ticket is crackable offline — that is Kerberoasting, and it is why you deliberately gave `svc_sql` an SPN in Chapter 2.

### 11.6 LDAP and the directory database

The directory is a database you query with **LDAP**. Users, groups, computers and their attributes are all readable over LDAP, and — crucially — **any authenticated domain user can read almost all of it**. That is by design (applications need to look things up), but it means a single low-privileged credential lets an attacker enumerate the entire domain: every user, every group, every computer, every trust, and the relationships between them. Chapter 12 is this enumeration.

### 11.7 Group Policy

**Group Policy Objects (GPOs)** push configuration and security settings to users and computers across OUs. They are powerful — they can deploy scripts, set local group membership, configure security. That power makes them a target: an attacker who can edit a GPO applied to many machines can run code on all of them. We note GPO abuse in Chapter 15 as a privilege-escalation path.

### Exercises

1. On `dc01`, list the members of Domain Admins and note the SID of the domain and the RID of the Administrator account (`Get-ADUser Administrator`). Why does Windows check access by SID rather than name?
2. Draw the Kerberos AS/TGS/AP flow from memory, labelling which key encrypts the TGT and which encrypts a service ticket.
3. Explain why `krbtgt`'s hash is the most dangerous secret in the domain.
4. Why can any ordinary domain user enumerate nearly the whole directory over LDAP, and why is that a problem even though it is "by design"?

### Solutions

1. Domain Admins should contain `alice` (and the built-in Administrator). The Administrator's RID is 500 and Domain Admins' is 512, appended to the domain SID. Windows uses SIDs because they are immutable and unique; names and group memberships can be renamed or re-created, but a SID always refers to the same principal, so access checks must compare SIDs to be correct.
2. AS-REQ/AS-REP yields a TGT encrypted with the `krbtgt` account's key; TGS-REQ/TGS-REP yields a service ticket encrypted with the target service account's key; AP-REQ presents that service ticket to the service, which decrypts it with its own key. The two different encryption keys are what make golden tickets (krbtgt) and Kerberoasting (service account) possible.
3. The TGT — the token that proves identity to the KDC — is encrypted with `krbtgt`'s key. Anyone with that key can forge a valid TGT for *any* user, including a non-existent Domain Admin, with a long lifetime: a golden ticket. Because `krbtgt`'s password is almost never changed, stealing its hash is near-permanent domain control until it is reset twice.
4. AD is a directory meant to be queried, so read access to most attributes is granted to all authenticated users by default. That means one valid credential — however low-privileged — reveals the entire map: users, groups, computers and the privilege relationships between them, which is precisely the information an attacker needs to find a path to Domain Admins. "By design" does not make it safe; it makes enumeration the default first move.

## Chapter 12: Enumerating Active Directory

With a single valid domain credential — the kind you might get from a cracked WPA2 passphrase that matched a reused password, a poisoned LLMNR hash, or a weak account found by spraying — you can read the directory and find the path from where you are to where you want to be. This chapter is that enumeration, and its centrepiece is the idea that turned AD attacks from an art into a map: treating the domain as a **graph** of who-can-control-whom, and finding the shortest path to Domain Admins.

### 12.1 What you are looking for

Enumeration in AD is not random data-gathering; it is building the graph. You want:

- Every **user** and their attributes (service accounts, accounts that do not need pre-auth, stale accounts, descriptions that contain passwords — it happens).
- Every **group** and its (nested) membership, especially the privileged ones.
- Every **computer** and who is a local admin on it.
- **Sessions**: which users are currently logged on where (a Domain Admin's session on a workstation you can reach is a goldmine).
- **Rights and ACLs**: who has `GenericAll`, `WriteDacl`, `ForceChangePassword` and similar over whom — the non-obvious control relationships.

The last two are what separate modern AD attacks from old ones: the win is rarely a direct exploit, it is a *chain* of legitimate-looking rights that leads, hop by hop, to the top.

### 12.2 Classic enumeration tools

Before the graph, the direct queries. With a credential, the Impacket and netexec tool suites read the directory over LDAP and SMB:

```
kali> netexec ldap 10.10.0.10 -u bob -p 'Summer2026!' --users
kali> netexec ldap 10.10.0.10 -u bob -p 'Summer2026!' --groups
kali> netexec smb  10.10.0.0/24 -u bob -p 'Summer2026!' --loggedon-users
kali> GetADUsers.py -all lab.local/bob:'Summer2026!' -dc-ip 10.10.0.10
kali> ldapsearch -x -H ldap://10.10.0.10 -D 'bob@lab.local' -w 'Summer2026!' \
        -b 'dc=lab,dc=local' '(objectClass=user)' sAMAccountName servicePrincipalName
```

**not run** (no domain in the writing sandbox). The last query is how you find Kerberoastable accounts: users with a `servicePrincipalName` set. In the lab, `svc_sql` shows up here because you gave it an SPN in Chapter 2.

### 12.3 BloodHound: the domain as a graph

**BloodHound** changed AD attacking permanently by modelling the domain as a directed graph: nodes are users, groups, computers and OUs; edges are rights that an attacker can use — `MemberOf`, `AdminTo`, `HasSession`, `GenericAll`, `WriteDacl`, `CanRDP`, and dozens more. Once the graph exists, "how do I get from this user to Domain Admins?" becomes a shortest-path query a computer answers instantly, even when the path is six non-obvious hops through nested groups and borrowed sessions that no human would spot.

Collecting the graph is done by a **collector** that runs the LDAP and SMB queries for you and outputs JSON:

```
kali> bloodhound-python -u bob -p 'Summer2026!' -d lab.local -ns 10.10.0.10 -c All
# or, run on a Windows foothold:
C:\> SharpHound.exe -c All
```

**not run.** You then load the JSON into the BloodHound UI (or BloodHound Community Edition) and run queries like "Shortest Paths to Domain Admins" or "Find Principals with DCSync Rights". The UI draws the path; you read off the hops to execute.

### 12.4 The graph idea, in code you can run

To make the graph concrete rather than magical, here is a shortest-path search over a tiny hand-built AD graph — the same breadth-first search BloodHound runs, minus the thousands of nodes. Each edge is an attacker-usable right.

```python
from collections import deque

edges = {
    "BOB@LAB":      [("MemberOf", "HELPDESK@LAB")],
    "HELPDESK@LAB": [("GenericAll", "WS01$")],      # helpdesk fully controls WS01
    "WS01$":        [("HasSession", "ALICE@LAB")],  # Alice (a DA) is logged on to WS01
    "ALICE@LAB":    [("MemberOf", "DOMAIN ADMINS@LAB")],
}

def shortest_path(start, goal):
    q = deque([(start, [start])]); seen = {start}
    while q:
        node, path = q.popleft()
        if node == goal:
            return path
        for right, nxt in edges.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, path + [f"-[{right}]->", nxt]))
    return None

print(" ".join(shortest_path("BOB@LAB", "DOMAIN ADMINS@LAB")))
```

Run output:

```
BOB@LAB -[MemberOf]-> HELPDESK@LAB -[GenericAll]-> WS01$ -[HasSession]-> ALICE@LAB -[MemberOf]-> DOMAIN ADMINS@LAB
```

Read that path as an attack plan: `bob` is in Helpdesk; Helpdesk has `GenericAll` over `WS01$` (so you can control that computer); a Domain Admin, `alice`, has a live session on `WS01`, so controlling the machine lets you steal her token or credentials; `alice` is in Domain Admins. Four hops from an ordinary user to the top, none of them an "exploit" — every edge is a legitimate right, misconfigured. This is why AD defence is about *removing edges* (excess rights, admin sessions on workstations) as much as patching.

### 12.5 Reading paths like an attacker and a defender

Each BloodHound edge type is a technique and a fix:

| Edge | What it means | Attacker uses it to | Defender removes it by |
| --- | --- | --- | --- |
| `MemberOf` | Group membership | Inherit the group's rights | Trimming group membership; no nesting into privileged groups |
| `AdminTo` | Local admin on a computer | Run code / dump creds there | Least-privilege local admin; LAPS |
| `HasSession` | A user is logged on there | Steal that user's token/creds | Keep admins off workstations (tiering) |
| `GenericAll` / `WriteDacl` | Full/ACL control of an object | Reset passwords, add SPNs, take over | Audit and remove excessive ACLs |
| `ForceChangePassword` | Can reset a user's password | Take over that account | Remove the right where not needed |

A defender runs BloodHound too — on their own domain — and works to cut the shortest paths to Tier 0 (the DCs and Domain Admins) until none is short. "BloodHound says your shortest path to DA is 2 hops" is a finding that motivates real change.

### Detect and defend

**Detect.** Heavy enumeration has signatures: a single account performing large LDAP queries that enumerate all users/groups, SharpHound's characteristic burst of LDAP and SMB session-enumeration traffic across many hosts, and anonymous or unusual LDAP binds. Microsoft Defender for Identity and similar tools specifically flag "reconnaissance using directory services" and mass session enumeration. Honeytoken accounts (a fake "admin" that nothing should ever query) turn enumeration into a high-confidence alert.

**Defend.** You cannot forbid LDAP reads without breaking Windows, so defence is about shrinking the graph and watching for collection:

- **Cut the edges.** Remove excess group memberships and ACLs; this is the single highest-value AD hardening activity. Run BloodHound against your own domain and eliminate short paths to Tier 0.
- **Tiered administration** (Chapter 16): never let Domain Admin credentials land on workstations, which removes the `HasSession` goldmine.
- **Monitor for mass enumeration** with Defender for Identity or equivalent, and plant honeytokens.
- **Least privilege on service accounts** so a cracked service account does not have `GenericAll` over half the domain.

### Exercises

1. With `bob`'s credential, enumerate all users and groups in `lab.local` over LDAP. Find the account with a `servicePrincipalName` — this is your Kerberoasting target for Chapter 13.
2. Run `bloodhound-python` (or SharpHound) against the lab, load the data, and run "Shortest Paths to Domain Admins". How many hops is it, and what are the edges?
3. Run the Section 12.4 code, then add an edge giving `SVC_SQL@LAB` `GenericAll` over `ALICE@LAB` and re-run. Did a shorter path appear? What does that tell you about adding rights to service accounts?
4. For each edge on your lab's shortest path to Domain Admins, name the concrete defensive change that would remove it.

### Solutions

1. The LDAP user enumeration lists every account; filtering for `servicePrincipalName` returns `svc_sql` (SPN `MSSQLSvc/files01.lab.local:1433`). That one attribute is what makes the account Kerberoastable.
2. The exact answer depends on the deliberate weaknesses you configured, but if you set up the Chapter 2 lab you should see a short path through the shared local admin or a privileged group — often 2–4 hops. Reading the edges tells you the attack sequence.
3. Adding `SVC_SQL -[GenericAll]-> ALICE` creates a new one-hop-from-DA route for anyone who can become `svc_sql` (which Kerberoasting may allow). It demonstrates that each right you grant a service account can create a brand-new shortest path to Domain Admins — which is why over-privileged service accounts are so dangerous.
4. Typical answers: `MemberOf` into a privileged group → remove the membership or de-nest the group; `GenericAll`/`WriteDacl` → remove the excessive ACL; `HasSession` of a Domain Admin on a workstation → enforce tiering so DAs never log on to workstations; `AdminTo` via a shared local admin password → deploy LAPS so every machine has a unique one.

## Chapter 13: Attacking Kerberos

Kerberos is the more secure of AD's two authentication protocols, yet it has two well-known weaknesses that follow directly from how it works (Section 11.4), and both let an attacker turn a single ordinary credential into crackable material for privileged accounts, entirely offline. They are **Kerberoasting** and **AS-REP roasting**. This chapter shows both against the lab, and — because the library insists the cryptography be real, not asserted — computes the hash that both ultimately attack.

### 13.1 The hash underneath it all: NTLM

Both attacks end in cracking a hash, and for RC4-based Kerberos that hash is the account's **NT hash**: the MD4 of the password encoded as UTF-16LE. It is worth building once, because the same hash underpins NTLM authentication (Chapter 14), pass-the-hash (Chapter 15) and RC4 Kerberos tickets. Here it is from scratch — a pure-Python MD4 — checked against the standard empty-password value every Windows admin has seen:

```python
import struct
def md4(msg: bytes) -> bytes:
    def lrot(x,n): x&=0xFFFFFFFF; return ((x<<n)|(x>>(32-n)))&0xFFFFFFFF
    A,B,C,D=0x67452301,0xefcdab89,0x98badcfe,0x10325476
    ml=len(msg)*8; msg+=b'\x80'
    while len(msg)%64!=56: msg+=b'\x00'
    msg+=struct.pack('<Q',ml)
    for off in range(0,len(msg),64):
        X=list(struct.unpack('<16I',msg[off:off+64])); a,b,c,d=A,B,C,D
        F=lambda x,y,z:(x&y)|(~x&z); G=lambda x,y,z:(x&y)|(x&z)|(y&z); H=lambda x,y,z:x^y^z
        for i in (0,4,8,12):
            a=lrot(a+F(b,c,d)+X[i],3);   d=lrot(d+F(a,b,c)+X[i+1],7)
            c=lrot(c+F(d,a,b)+X[i+2],11);b=lrot(b+F(c,d,a)+X[i+3],19)
        for i in (0,1,2,3):
            a=lrot(a+G(b,c,d)+X[i]+0x5a827999,3);  d=lrot(d+G(a,b,c)+X[i+4]+0x5a827999,5)
            c=lrot(c+G(d,a,b)+X[i+8]+0x5a827999,9);b=lrot(b+G(c,d,a)+X[i+12]+0x5a827999,13)
        for i in (0,2,1,3):
            a=lrot(a+H(b,c,d)+X[i]+0x6ed9eba1,3);  d=lrot(d+H(a,b,c)+X[i+8]+0x6ed9eba1,9)
            c=lrot(c+H(d,a,b)+X[i+4]+0x6ed9eba1,11);b=lrot(b+H(c,d,a)+X[i+12]+0x6ed9eba1,15)
        A=(A+a)&0xFFFFFFFF;B=(B+b)&0xFFFFFFFF;C=(C+c)&0xFFFFFFFF;D=(D+d)&0xFFFFFFFF
    return struct.pack('<4I',A,B,C,D)

def ntlm(pw): return md4(pw.encode('utf-16-le'))
print("NTLM('')           =", ntlm('').hex())
print("NTLM('Password123')=", ntlm('Password123').hex())
```

Run output:

```
NTLM('')           = 31d6cfe0d16ae931b73c59d7e0c089c0
NTLM('Password123')= 58a478135a93ac3bf058a5ea0e8fdb71
```

The empty-password value `31d6…089c0` is the one you see on accounts with blank passwords, and it is a useful sanity check that the implementation is correct. The key fact for this chapter: for the legacy **RC4-HMAC** Kerberos encryption type (etype 23), **the ticket-encryption key *is* this NT hash**. So cracking an RC4 Kerberos ticket is, under the hood, guessing a password, hashing it with MD4, and testing whether it decrypts the ticket.

### 13.2 Kerberoasting

Recall from Section 11.4 that a service ticket (TGS) is encrypted with the *service account's* key, and from Section 11.5 that **any authenticated user can request a service ticket for any SPN**. Put them together: an attacker with any domain credential asks the KDC for a service ticket for a service account's SPN, receives a ticket encrypted with that account's key, and cracks it offline to recover the service account's password. Service accounts are prime targets because they often have weak, rarely-changed passwords and strong privileges.

The attack against the lab's `svc_sql` (which you gave an SPN in Chapter 2):

```
kali> GetUserSPNs.py lab.local/bob:'Summer2026!' -dc-ip 10.10.0.10 -request
# or with netexec:
kali> netexec ldap 10.10.0.10 -u bob -p 'Summer2026!' --kerberoasting roast.txt
```

**not run** (no domain here). This returns a `$krb5tgs$` hash. You then crack it offline:

```
kali> hashcat -m 13100 roast.txt rockyou.txt
```

**not run.** Hashcat mode **13100** is Kerberoasting (RC4-HMAC TGS). Under the hood, for each candidate password it derives the RC4 key as `NTLM(candidate)` — exactly the function above — and tests whether it decrypts the ticket's encrypted part into the expected structure. In the lab, you can prove the relationship directly:

```python
key = ntlm('Summer2026!')          # svc_sql's password, in your lab
print("svc_sql RC4 Kerberos key =", key.hex())
# -> 41aed72cec76816423703d8e545eea31  (run output)
```

That is the actual key the KDC uses to encrypt `svc_sql`'s service tickets, derived from nothing but the password. Crack the password and you own the service account — and whatever it can reach.

**Why RC4 and not AES.** Modern AD can issue AES-encrypted tickets (etypes 17/18), which use a slower PBKDF2-based key derivation and are much harder to crack. Attackers therefore often *request* RC4 explicitly, and defenders should disable RC4 where possible (Section 13.5). If a ticket comes back as AES (`$krb5tgs$18$`), cracking is far slower — another reason strong service-account passwords matter.

### 13.3 AS-REP roasting

The second Kerberos attack targets accounts configured with **"Do not require Kerberos pre-authentication"** (you set this on `bob` in Chapter 2 to practise). Normally the AS-REQ includes pre-authentication data encrypted with the user's key, proving they know the password before the KDC responds. For an account without pre-auth required, the KDC will return an AS-REP — part of it encrypted with the user's key — to *anyone who asks*, with no proof at all. That encrypted part is crackable offline, exactly like a Kerberoast hash.

```
kali> GetNPUsers.py lab.local/ -usersfile users.txt -dc-ip 10.10.0.10 -no-pass
kali> GetNPUsers.py lab.local/bob -dc-ip 10.10.0.10 -no-pass      # if you know bob is pre-auth-disabled
```

**not run.** This returns a `$krb5asrep$` hash, cracked with:

```
kali> hashcat -m 18200 asrep.txt rockyou.txt       # 18200 = AS-REP roast
```

**not run.** The beauty of AS-REP roasting for an attacker is that it needs **no credential at all** — just a username that has pre-auth disabled. That is why it is often the very first thing tried against a domain where the attacker has a list of usernames but no password yet.

### 13.4 Why these attacks work, in one sentence

Both attacks exploit the same structural fact: Kerberos hands out, to relatively unprivileged requesters, material encrypted with a target account's password-derived key, and that material can be tested against password guesses offline forever. The cryptography is sound; the exposure is architectural. That is why the defences are about *keys and privileges*, not about patching a bug.

### Detect and defend

**Detect.** Kerberoasting shows as a burst of **TGS-REQ** requests, especially requests specifying **RC4** (etype 23) when the domain otherwise uses AES — Windows **Event ID 4769** (a Kerberos service ticket was requested) with encryption type `0x17` is the classic signal. A single account requesting tickets for many SPNs at once is a strong indicator. AS-REP roasting shows as **Event ID 4768** (TGT requested) with pre-authentication not used. Microsoft Defender for Identity flags both.

**Defend.**

- **Strong, long service-account passwords** (25+ characters) so offline cracking fails even if the ticket is captured. Better, use **Group Managed Service Accounts (gMSAs)**, whose 120-character passwords AD manages and rotates automatically — effectively uncrackable.
- **Disable RC4** for Kerberos where possible, forcing AES, which is far slower to crack.
- **Require pre-authentication** on every account — audit for and remove "do not require pre-authentication" (it should essentially never be set).
- **Minimise SPNs on user accounts** and the privileges of the accounts that must have them; a Kerberoastable account that is not privileged is a much smaller prize.
- **Alert on 4769 with RC4 and on 4768 without pre-auth**, and plant a honeytoken SPN account that nothing legitimate ever requests.

### Exercises

1. Run the Section 13.1 code and confirm `NTLM('')` is `31d6…089c0`. Then compute the NT hash of your lab `svc_sql` password and confirm it matches what `secretsdump` or `hashcat` treats as the key.
2. Kerberoast `svc_sql` from `bob`'s credential and crack the ticket with a wordlist that contains the password. Then change `svc_sql`'s password to a 25-character random string and confirm the same wordlist fails.
3. AS-REP roast `bob` (which you set pre-auth-disabled) with `GetNPUsers.py` and `-no-pass`. Why does this attack need no valid credential?
4. On `dc01`, turn on auditing and perform a Kerberoast; find the Event ID 4769 entries with RC4 encryption. How would you distinguish this from normal ticket requests?

### Solutions

1. The empty-password hash prints `31d6cfe0d16ae931b73c59d7e0c089c0`. Your `svc_sql` password hashed with the same `ntlm()` function equals the RC4 Kerberos key for that account, which is exactly what the cracker is guessing against — demonstrating that Kerberoasting an RC4 ticket is password-guessing with MD4.
2. With a wordlist containing the password, hashcat mode 13100 recovers it in moments. After changing to a 25-character random password, the wordlist (and any realistic brute force) fails, because the keyspace is far too large — the whole defence for service accounts in one experiment.
3. AS-REP roasting needs only a username that has pre-authentication disabled, because such an account causes the KDC to return encrypted material to an unauthenticated requester. No password is proven before the KDC responds, so the attacker never needs a credential — just the name.
4. Kerberoasting produces many 4769 events from one account in a short window, frequently with encryption type `0x17` (RC4) even though normal modern traffic uses AES (`0x12`). The combination — one principal, many SPNs, RC4 — is what separates it from the steady trickle of legitimate per-service ticket requests.

## Chapter 14: NTLM, credential theft and relay

Kerberos is the default, but NTLM is still enabled almost everywhere, and it carries two of the most reliable attacks in a Windows network: **relay** and **pass-the-hash** (pass-the-hash is in Chapter 15, with the other lateral-movement techniques). This chapter covers how NTLM authentication works, why it can be relayed, and — because it is the usual *way in* with no credential at all — **password spraying**, with the lockout arithmetic worked out so you spray safely in the lab instead of locking out a domain.

### 14.1 How NTLM authentication works

NTLM is a challenge-response protocol:

1. The client tells the server who it is (**NEGOTIATE**).
2. The server sends a random **challenge** (**CHALLENGE**).
3. The client computes a response from the challenge and its **NT hash** (the MD4 from Chapter 13) and sends it back (**AUTHENTICATE**). The server (or a DC) checks it.

Two consequences drive everything in this chapter. First, the response is computed from the **NT hash**, not the plaintext — so possessing the hash is as good as possessing the password (pass-the-hash). Second, the client will authenticate to **whatever server it connected to**, and NTLM has no binding to the specific service — so if an attacker can get a victim to authenticate to *them*, they can pass that authentication on to a different server (relay).

### 14.2 Capturing NTLM authentication

You met the capture in Chapter 6: **LLMNR/NBT-NS poisoning** with `responder`. When a victim mistypes a share name or a stale reference causes a broadcast name lookup, the attacker answers, the victim tries to authenticate, and `responder` collects the NTLMv2 challenge-response:

```
kali> sudo responder -I eth0
[+] Listening for events...
[SMB] NTLMv2-SSP Client   : 10.10.0.20
[SMB] NTLMv2-SSP Username : LAB\bob
[SMB] NTLMv2-SSP Hash     : bob::LAB:1122...:A1B2...:0101...
```

**not run.** That captured NTLMv2 hash can be cracked offline (`hashcat -m 5600`) if the password is weak — or, far more powerfully, **relayed** without cracking at all.

### 14.3 NTLM relay

Relay is the elegant, dangerous one. Instead of cracking the captured authentication, the attacker **forwards it live** to another server and authenticates *as the victim* there. The classic chain:

1. The attacker poisons name resolution (or coerces authentication — see below) so a victim authenticates to the attacker's machine.
2. The attacker relays that authentication to a *third* server where the victim has access.
3. If the victim is privileged on that server and the server does not require **SMB signing**, the attacker now has that access — often a SYSTEM shell or the ability to dump credentials.

Recall Chapter 5: `netexec` showed `files01` with `signing:False`. That is the relay target, because SMB signing is exactly what stops relay (a signed session cannot be forwarded). The tool is Impacket's `ntlmrelayx`:

```
kali> sudo ntlmrelayx.py -tf targets.txt -smb2support
# with responder's SMB/HTTP servers off so ntlmrelayx can take the connection
```

**not run.** Relay is devastating because it needs **no password and no cracking** — it borrows a live authentication. It is also the engine behind several named attacks that *coerce* a privileged machine (like a domain controller) into authenticating to the attacker, which, relayed to the right place, can escalate straight to domain compromise. This book names that these coercion techniques exist and that the fix is the same set of controls below; it does not provide a step-by-step domain-takeover chain, because a copy-paste path to owning a real company's domain is exactly the operational tradecraft Section 1.6 keeps out. In the lab, relaying a poisoned `bob` authentication to `files01` to list shares or get a shell is enough to see the mechanism and its defences.

### 14.4 Password spraying: the usual way in

Before any of this, the attacker often has no credential at all — just a list of usernames (from enumeration, or guessed from a naming convention like `first.last`). **Password spraying** tries *one* common password against *every* account, then waits and tries the next, staying under the lockout threshold. It is the inverse of brute-forcing one account, and it works because in any large population someone has chosen `Winter2026!`.

The whole art is not locking everyone out, which is loud and harmful. The arithmetic (run):

```python
def plan(users, threshold, window_min, passwords):
    rounds = len(passwords)
    attempts = users * rounds
    total_time_min = rounds * window_min
    return rounds, attempts, total_time_min

users, threshold, window_min = 500, 5, 30
passwords = ["Winter2026!", "Password1", "Company@123", "Autumn2026!"]
rounds, attempts, mins = plan(users, threshold, window_min, passwords)
print(f"accounts={users}, lockout threshold={threshold} per {window_min}min")
print(f"spray 1 password per account per {window_min}min window (margin under {threshold})")
print(f"{rounds} passwords -> {attempts} attempts over ~{mins} min ({mins/60:.1f} h)")
print("expected hits at a 1-in-50 weak-password rate: ~%.0f accounts" % (users*0.02))
```

Run output:

```
accounts=500, lockout threshold=5 per 30min
spray 1 password per account per 30min window (margin under 5)
4 passwords -> 2000 attempts over ~120 min (2.0 h)
expected hits at a 1-in-50 weak-password rate: ~10 accounts
```

The logic every spraying tool implements: never send more than `threshold - 1` attempts to any one account inside the lockout window, so leave margin and send *one* password per account per window, then wait out the window before the next password. With a realistic lockout policy, four careful passwords over a couple of hours can hand an attacker roughly ten valid credentials in a 500-account domain — and one of those ten may be a service account or an admin. The tools:

```
kali> netexec smb 10.10.0.10 -u users.txt -p 'Winter2026!' --continue-on-success
kali> kerbrute passwordspray -d lab.local users.txt 'Winter2026!'
```

**not run.** `kerbrute` sprays via Kerberos pre-auth, which is quieter and faster than SMB. Note the lab discipline: spray only your own domain, and watch the DC's lockout and logon events from the other side as you do.

### 14.5 Detect and defend

**Detect.** Password spraying is a distinctive pattern: many accounts each seeing a *single* failed logon from one source in a short window — **Event ID 4625** (failed logon) across many accounts, or **4771**/**4768** failures for Kerberos spraying. A rise in failures that is broad (many accounts) but shallow (one or two each) is spraying, as opposed to brute force (one account, many failures). NTLM relay and poisoning show as LLMNR/NBT-NS answers from an unexpected host and NTLM authentications arriving at a server from the wrong source. Defender for Identity flags both relay and spraying.

**Defend.**

- **Kill NTLM relay at the root**: require **SMB signing** on all servers (this alone stops SMB relay), enable **LDAP signing and channel binding**, and disable NTLM where you can in favour of Kerberos.
- **Disable LLMNR and NBT-NS** by Group Policy, removing the poisoning that feeds relay (the same fix as Chapter 6).
- **Against spraying**: enforce **strong passwords** and ban the predictable ones (`Season+Year!`, the company name) with a banned-password list; deploy **multi-factor authentication**, which makes a sprayed password far less useful; set a sensible **lockout policy** (but beware making it a self-inflicted DoS); and **alert on broad-shallow failed-logon patterns**.
- **Monitor and rate-limit** authentication from single sources across many accounts.

Notice that SMB signing and disabling LLMNR appear yet again — the same handful of controls defuse enumeration, MITM, poisoning and relay together.

### Exercises

1. Run the Section 14.4 code. Change the lockout threshold to 3 and the window to 60 minutes and recompute how long a safe four-password spray of 500 accounts takes. Why does a stricter lockout policy slow the attacker but not stop them?
2. In the lab, with `responder` running on Kali, trigger an LLMNR lookup from `ws01` (reference a non-existent share like `\\fileserver1\x`). Capture `bob`'s NTLMv2 hash and crack it with a wordlist containing his password.
3. Enable SMB signing on `files01`, then attempt to relay a captured authentication to it with `ntlmrelayx`. What happens, and why?
4. Perform a small password spray against your lab with `netexec`, then open the DC's security log and identify the spray by its Event ID 4625 pattern. How does it differ from a brute-force attempt against one account?

### Solutions

1. With threshold 3 and a 60-minute window, you still send one password per account per window for safety, so four passwords take ~4 hours instead of ~2 — the stricter policy doubles the attacker's time but does not stop them, because a careful sprayer simply waits longer between rounds. Lockout policy limits the *rate*, not the *possibility*; strong passwords and MFA are what actually defeat spraying.
2. `responder` captures a `NTLMv2-SSP` hash for `LAB\bob`; `hashcat -m 5600` with a wordlist containing his password recovers it. If the password is strong, the capture is useless for cracking — which is why relay (no cracking) is the more powerful use of the same capture.
3. With SMB signing required, the relay fails: a signed SMB session cannot be forwarded, because the signature binds the authentication to the specific session the victim established, not the attacker's onward connection. This is why `signing:False` hosts are flagged as relay targets and signing is the primary fix.
4. The spray appears as Event ID 4625 failures spread across *many* accounts, typically one failure each, from a single source, clustered in time. A brute-force attack is the opposite shape: many 4625 failures against *one* account. Broad-and-shallow versus narrow-and-deep is the distinguishing signature.

## Chapter 15: Privilege escalation, lateral movement and domain dominance

This chapter joins the pieces into the shape of a real intrusion: from a foothold and some credentials to control of machines, to more credentials, to — eventually — the domain. It is the most sensitive material in the book, so it keeps the posture Section 1.6 set out: it explains each technique and the trust it abuses, shows it against the lab at the level that teaches the concept, and pairs every one with detection and defence. It does **not** provide a ready-to-run, end-to-end domain-takeover script, because that is the operational playbook of a real attack, and the understanding is what makes you a better tester and defender, not a copy-paste chain.

### 15.1 The loop

Modern AD intrusions run a loop: **gather credentials → move to a new machine → gather more credentials → repeat**, climbing the privilege ladder until a credential works on a domain controller. BloodHound (Chapter 12) is the map of where the loop can go; this chapter is the moves it makes. Each move is the abuse of a legitimate Windows mechanism.

### 15.2 Pass-the-hash and pass-the-ticket

From Chapter 14: the NTLM response is computed from the **NT hash**, not the plaintext. So an attacker who has a user's hash (from `responder`, from dumping a machine's memory or SAM, from a cracked Kerberoast) can authenticate as that user **without knowing the password** — **pass-the-hash**.

```
kali> netexec smb 10.10.0.30 -u alice -H <alice-NT-hash>         # authenticate with the hash
kali> impacket-psexec -hashes :<NT-hash> lab.local/alice@10.10.0.30
```

**not run.** The Kerberos equivalent is **pass-the-ticket**: steal a Kerberos TGT or service ticket from a machine's memory and present it as your own. Both abuse the fact that the secret material (hash or ticket), not the password, is what Windows actually checks. This is why a Domain Admin logging on to an ordinary workstation is so dangerous — their credential material is now in that workstation's memory, one `HasSession` edge away from an attacker who controls it.

### 15.3 Credential dumping

The fuel for the loop is credentials pulled from machines the attacker controls (locally, as administrator):

- **SAM/LSA**: local account hashes and secrets from a workstation or server.
- **LSASS memory**: logged-on users' hashes and sometimes tickets — the classic `mimikatz` target.
- **DPAPI, credential vaults, browser stores**: saved secrets.
- **The `ntds.dit` database** on a DC: *every* domain hash at once (Section 15.6).

```
kali> impacket-secretsdump lab.local/alice@10.10.0.30 -hashes :<hash>
```

**not run.** Tooling such as `mimikatz` and `secretsdump` performs these dumps. This book treats them at the level of "what they retrieve and how a defender detects them", not as a tutorial in evading the endpoint protection that watches for them — again, the Section 1.6 line between understanding and evasion tradecraft.

### 15.4 ACL abuse

Chapter 12's graph edges like `GenericAll`, `WriteDacl` and `ForceChangePassword` are privilege-escalation primitives. If `bob` has `ForceChangePassword` over `alice`, he can reset her password and log in as her. If a group `bob` controls has `GenericAll` over a computer or another user, he can take it over. These are not exploits of a bug; they are misconfigured permissions, and they are the most common real-world escalation path because organisations accumulate excessive ACLs over years. The fix is the audit-and-remove work of Chapter 12's defence section. In the lab, exercise the `GenericAll`/`ForceChangePassword` right you granted `bob` in Chapter 2 and watch a low-privileged user take over a higher one through nothing but permissions.

### 15.5 Delegation and GPO abuse

Two more legitimate mechanisms that become escalation paths when misconfigured:

- **Kerberos delegation** lets a service act on behalf of users. **Unconstrained** delegation on a server means that server caches the TGTs of everyone who connects — compromise it and you harvest those TGTs. **Constrained** and **resource-based constrained** delegation have their own well-documented abuse paths. The defence is to avoid unconstrained delegation entirely and tightly scope the constrained kinds.
- **GPO abuse**: an attacker who can edit a Group Policy Object applied to many machines can push a scheduled task or script to all of them. The defence is to restrict who can edit GPOs and to audit GPO changes.

Each is named here so you recognise it in BloodHound output and in your own domain; each has a defensive control that belongs in Chapter 16's hardening.

### 15.6 Domain dominance: the top of the ladder

Once an attacker reaches the right privilege, a few techniques give durable control of the whole domain. Understanding them is essential for defenders, so here is what each *is* and why it is so serious — stated as mechanism and consequence, not as a runnable recipe:

- **DCSync**: an account with directory-replication rights can ask a DC to replicate account data, including password hashes — up to and including `krbtgt` and every user. It abuses a legitimate replication protocol, so it can look like normal DC-to-DC traffic. Defence: restrict replication rights to actual DCs and alert on replication requests from anything else.
- **Golden ticket**: with `krbtgt`'s hash (Section 11.4), an attacker forges TGTs for any identity, including fictional Domain Admins, with long lifetimes — near-total, persistent control until `krbtgt` is reset *twice*. Defence: protect DCs absolutely, reset `krbtgt` periodically and after any suspected compromise, and watch for tickets with anomalous lifetimes.
- **Silver ticket**: with a single service account's key, forge service tickets for that one service — narrower than golden, but stealthier because the DC is never contacted. Defence: strong service-account keys (gMSA), and encourage AES over RC4.
- **DCShadow** and other persistence tricks register rogue changes or backdoors in the directory. Defence: tight control of who holds directory-level rights and monitoring of directory changes.

The common thread: at the top, the attacks stop looking like attacks and start looking like Active Directory doing its job — replication, ticket issuance, policy. That is why detection at this level depends on knowing what *normal* looks like (which DCs replicate, which accounts have these rights) and alerting on anything outside it, and why the real defence is making sure an attacker never reaches this rung at all.

### 15.7 Persistence (named, not armed)

Real attackers, having won, stay. They add themselves to privileged groups, create hidden accounts, set `AdminSDHolder` or ACL backdoors, plant golden tickets, or register delegation. A tester may demonstrate that persistence is possible in the lab and must document it, but this book does not provide persistence or anti-removal tooling — the goal is to show the defender what to hunt for (unexpected privileged-group changes, new accounts, ACL modifications on protected objects, anomalous tickets), not to equip someone to keep a hold they should not have.

### Detect and defend

**Detect.** Lateral movement and escalation leave tracks across endpoints and the directory: remote execution (`psexec`-style service creation — Event ID 7045, 4697), LSASS access by unusual processes (a core EDR detection), logons of privileged accounts on unusual hosts (4624/4672 where a DA appears on a workstation), ACL and privileged-group changes (4728/4732/4756, 5136), and the domain-dominance signals in 15.6 (replication from non-DCs, abnormal ticket lifetimes). The pattern that matters is a *sequence*: enumeration, then a new admin logon, then credential access, then movement — which is why correlating across hosts (SIEM, Defender for Identity, EDR) catches what any single event might not.

**Defend.** The whole of Part IV points at the same hardening, gathered in Chapter 16:

- **Tiered administration** so Domain Admin credentials never touch workstations (kills pass-the-hash of DA creds and the `HasSession` edge).
- **LAPS** so every machine's local admin password is unique (kills lateral movement via shared local admin).
- **Credential Guard** and modern Windows protections so LSASS does not yield hashes.
- **Least privilege on ACLs and delegation** (kills ACL-abuse and delegation paths).
- **Protect `krbtgt` and the DCs absolutely**, reset `krbtgt` on a schedule, and restrict replication rights (blunts golden ticket and DCSync).
- **EDR plus directory monitoring** to catch the sequence even when each step is subtle.

### Exercises

1. In the lab, use the `ForceChangePassword` or `GenericAll` right you gave `bob` in Chapter 2 to take over a higher-privileged account, following the edge BloodHound shows. Document the exact right abused — that is a finding.
2. Dump the local SAM of `ws01` (as a local admin, in the lab) and use a recovered local admin hash to authenticate to `files01` by pass-the-hash. Then deploy LAPS and show the same hash no longer works anywhere else. What changed?
3. Explain, without running it, why an attacker with `krbtgt`'s hash has near-total and near-permanent control of the domain, and why `krbtgt` must be reset twice to evict them.
4. For each domain-dominance technique in 15.6, state the one legitimate mechanism it abuses and the single detection signal a defender would watch for.

### Solutions

1. Following the edge, `bob` resets the target's password (ForceChangePassword) or otherwise takes control (GenericAll) and authenticates as the higher-privileged user. The finding is not "bob is bad" but "bob's group holds an excessive right over a privileged object" — remove the right and the edge disappears.
2. Before LAPS, the shared local admin hash recovered from `ws01` authenticates to `files01` too (pass-the-hash across machines with the same local admin password). After LAPS, each machine has a unique, rotated local admin password, so the hash from `ws01` is useless on `files01` — lateral movement via shared local admin is cut. What changed is uniqueness: the attack depended on password reuse across machines.
3. `krbtgt`'s key encrypts every TGT, so its hash lets an attacker forge a valid TGT for any identity (a golden ticket) with a chosen lifetime — effectively authenticating as anyone, including Domain Admins, at will. It must be reset twice because AD keeps the current and previous `krbtgt` password to allow tickets to validate during rotation; one reset leaves the old key (the one the attacker holds) still valid, so two resets are needed to fully invalidate forged tickets.
4. DCSync abuses directory replication; watch for replication requests from non-DC accounts. Golden ticket abuses TGT issuance via `krbtgt`; watch for tickets with anomalous (very long) lifetimes and krbtgt usage anomalies. Silver ticket abuses a service account's key to forge service tickets; watch for service access with no corresponding TGS request at the DC. DCShadow abuses directory change replication; watch for unexpected registration of a rogue "DC" and out-of-band directory changes.

---

# Part V — Defend and report

## Chapter 16: Detecting and stopping it all

Every attack chapter ended with its own detection and defence. This chapter gathers them into a coherent defensive program, because the point of learning to attack is to build networks that do not fall. The striking thing, once the attacks are laid side by side, is how few controls defeat so many of them. A handful of changes — segmentation, SMB signing, disabling LLMNR, strong secrets, tiered administration — defuse most of the book. This chapter is that handful, organised so a defender can act on it.

### 16.1 The logging foundation

You cannot detect what you do not record. Before any clever detection, get the telemetry:

- **Enable meaningful Windows auditing.** Turn on logon auditing (4624/4625/4672), Kerberos auditing (4768/4769/4771), account-management auditing (4720/4728/4732/4756), and object-access where needed (4662/5136 for directory changes). The defaults are not enough.
- **Deploy Sysmon** on endpoints and servers for process creation (with command lines), network connections, and especially **LSASS access** (Sysmon Event ID 10) — the single most valuable endpoint signal for credential theft.
- **Centralise logs** into a SIEM so you can correlate across hosts. Lateral movement is a *sequence across machines*; a single host's logs rarely tell the story.
- **Keep enough history.** Intrusions are often found weeks later; 90+ days of security logs is a reasonable floor.

### 16.2 The network controls

From Parts II and III:

| Control | Defeats | Chapter |
| --- | --- | --- |
| Network segmentation (VLANs, default-deny firewalling) | Scanning reach, pivoting, lateral movement | 4, 7, 15 |
| Dynamic ARP Inspection + DHCP snooping | ARP spoofing / LAN MITM | 6 |
| Disable LLMNR and NBT-NS (GPO) | Name-resolution poisoning → NTLM capture/relay | 6, 14 |
| Require SMB signing; LDAP signing + channel binding | NTLM relay | 5, 14 |
| Disable SMBv1; encrypt internal traffic (LDAPS, SMB encryption) | Enumeration, sniffing, downgrade | 5, 6 |
| 802.1X / NAC on wired ports | Rogue devices and APs | 10 |
| Egress filtering and east-west monitoring | Reverse tunnels, pivot detection | 7 |
| IDS/IPS positioned to see east-west traffic | Scanning, lateral movement | 4, 7 |

### 16.3 The wireless controls

From Part III:

- **WPA3-only** where device support allows; otherwise WPA2 with a **long random passphrase** and **802.11w** enabled, and understand transition mode's residual WPA2 crackability.
- **Enterprise (802.1X)** with **enforced server-certificate validation** on clients, removing the shared passphrase and defeating the credential-stealing evil twin.
- **WIDS** and periodic rogue-AP sweeps (wireless and wired side).
- **Segregate wireless** (guest/IoT/corporate SSIDs on separate VLANs) so a cracked or spoofed wireless network reaches nothing important.

### 16.4 The identity controls

From Part IV, the ones that matter most:

- **Tiered administration (the "red forest" idea).** Classify assets into Tier 0 (DCs, identity systems), Tier 1 (servers), Tier 2 (workstations). An admin account for one tier may never log on to a lower tier. This single model removes the `HasSession` goldmine — Domain Admin credentials stop landing on workstations — and breaks the credential-theft loop of Chapter 15.
- **LAPS** (Local Administrator Password Solution): a unique, rotated local admin password per machine, killing lateral movement via shared local admin.
- **Strong service-account secrets, ideally gMSAs**, defeating Kerberoasting; **require Kerberos pre-authentication** everywhere, defeating AS-REP roasting; **disable RC4** for Kerberos.
- **Credential Guard** and modern Windows protections so LSASS does not surrender hashes to `mimikatz`-style dumping.
- **Least privilege on ACLs and delegation.** Run **BloodHound against your own domain** and systematically cut the shortest paths to Tier 0. Remove unconstrained delegation. This is the highest-leverage AD hardening there is.
- **Protect and monitor `krbtgt`**: reset it on a schedule (twice), and restrict directory-replication rights so DCSync from a non-DC stands out.
- **Multi-factor authentication** on anything that will take it, so a sprayed or cracked password is not enough by itself.
- **Strong password policy with a banned-password list**, defeating spraying's reliance on predictable choices.

### 16.5 Detection, organised by attacker stage

Map detections to where the attacker is, so a SIEM can tell a story:

- **Reconnaissance**: port-scan patterns (flow/IDS), mass LDAP/SMB enumeration, SharpHound-style bursts, honeytoken touches.
- **Credential access**: `responder`-style poisoning answers, NTLMv2 captures to the wrong host, Kerberoast/AS-REP request bursts (4769 RC4, 4768 no-preauth), LSASS access (Sysmon 10), broad-shallow failed logons (spraying, 4625).
- **Lateral movement**: remote service creation (7045/4697), privileged logons on unusual hosts (4624/4672), pass-the-hash indicators.
- **Escalation / dominance**: privileged-group and ACL changes (4728/4732/5136), replication from non-DCs (DCSync), anomalous ticket lifetimes (golden ticket).

**Honeytokens tie it together.** A fake privileged account that nothing legitimate ever touches, a fake SPN, a decoy share — any interaction with them is a near-zero-false-positive alarm, and they catch attackers at exactly the enumeration and credential stages where real detection is hardest.

### 16.6 The deployment order

If you are defending a real domain and do not know where to start, this order gives the most risk reduction soonest:

1. Turn on the logging in 16.1 — you are blind without it.
2. Disable LLMNR/NBT-NS and require SMB signing — cheap, and kills poisoning and relay.
3. Deploy LAPS — kills shared-local-admin lateral movement.
4. Enforce tiered administration for Tier 0 — stops DA credentials reaching workstations.
5. Fix service accounts (gMSA, pre-auth, disable RC4) — kills roasting.
6. Run BloodHound on yourself and cut the top three shortest paths to Domain Admins.
7. Segment the network and add MFA.

Each step removes a whole class of attack from this book. Defence, unlike offence, compounds: by step 4 most of Part IV no longer works.

### Exercises

1. Take any three attacks from this book and, for each, name the single control from this chapter that most cheaply defeats it. Note how often the same few controls recur.
2. On the lab, enable the auditing in 16.1 and Sysmon, then re-run a Kerberoast and a password spray. Which events fire, and could you distinguish the two from the logs alone?
3. Deploy LAPS in the lab (or simulate unique local admin passwords) and re-test the Chapter 15 lateral-movement exercise. Confirm it fails.
4. Run BloodHound against your own lab domain and carry out the "cut the shortest path to Domain Admins" exercise. How many edges did you have to remove before the shortest path grew meaningfully longer?

### Solutions

1. Examples: NTLM relay → require SMB signing; Kerberoasting → gMSA/strong service passwords; lateral movement via shared local admin → LAPS; name poisoning → disable LLMNR; pivoting/scanning → segmentation. The recurrence of SMB signing, LLMNR, LAPS, tiering and segmentation across many attacks is the chapter's main lesson.
2. Kerberoasting fires 4769 events (RC4 encryption, many SPNs from one account); spraying fires 4625 (or Kerberos 4771) across many accounts with one failure each. Yes — the shapes differ clearly: Kerberoast is ticket *requests* concentrated on one requester; spraying is logon *failures* spread across many targets.
3. With unique per-machine local admin passwords, the hash recovered from one machine no longer authenticates to another, so the pass-the-hash lateral move fails. The attack depended entirely on password reuse that LAPS eliminates.
4. The answer depends on your lab's configuration, but the experience is the point: usually a small number of specific edges (an over-privileged group membership, an excessive ACL, a DA session on a workstation) account for the short path, and removing just those lengthens it dramatically. That is why targeted edge-cutting beats broad, unfocused hardening.

## Chapter 17: The engagement report

The report is the product. A client does not pay for you to break in; they pay for a document that tells them what is wrong, how bad it is, and what to do about it. A brilliant compromise written up badly is worthless, and a modest set of findings written up well can transform an organisation's security. This chapter is how to write the thing that makes the work matter — and, in the lab, how to practise writing it so the habit is there when it counts.

### 17.1 Who reads it, and what they need

A good report serves two very different readers in one document:

- **Executives** need the **executive summary**: in plain language, how exposed is the organisation, what are the biggest risks, and what should happen now. No jargon, no packet captures — the business impact and the priorities. One page.
- **Technical staff** need the **detailed findings**: enough to understand, reproduce, verify the fix and retest each issue. Commands, evidence, affected systems, references.

Write for both deliberately. The executive who only reads the summary must come away with the right priorities; the engineer who jumps to a finding must be able to act on it without reading the rest.

### 17.2 The structure

A standard penetration-test report:

1. **Executive summary** — posture, headline risks, key recommendations, in business language.
2. **Scope and methodology** — what was tested, when, how, and what was explicitly out of scope. This is where the authorisation and rules of engagement from Chapter 1 are referenced, anchoring the whole document in the permission that made it lawful.
3. **Findings**, each with: a clear title, a **risk rating**, affected assets, a description, the **evidence/reproduction**, the **impact**, and the **remediation**.
4. **The attack narrative** (optional but powerful) — the story of how you went from nothing to domain admin, as a chain. This is what makes executives understand that individually "medium" findings combined into a catastrophe.
5. **Strategic recommendations** — the systemic fixes (tiering, segmentation, logging) beyond the individual findings.
6. **Appendices** — full tool output, methodology detail, retest results.

### 17.3 Writing a finding

Each finding is a small, self-contained argument. A good one for this book's territory:

> **Finding: SMB signing not required on file servers (High)**
> **Affected:** files01.lab.local (10.10.0.30), and 4 other servers (Appendix B).
> **Description:** SMB signing is not required on these servers, allowing NTLM authentication captured elsewhere on the network to be relayed to them.
> **Reproduction:** Using a poisoned LLMNR response to capture a privileged user's NTLM authentication, the authentication was relayed to files01 with `ntlmrelayx`, yielding administrative access without knowing any password. [evidence: screenshots, timestamps]
> **Impact:** An attacker on the internal network can gain administrative access to these servers without credentials, enabling data theft and lateral movement toward domain compromise.
> **Remediation:** Require SMB signing via Group Policy on all servers; additionally disable LLMNR/NBT-NS to remove the capture vector. [reference: Microsoft docs]

Notice it names the asset, proves the claim with evidence, explains *business* impact (not just "signing is off"), and gives an actionable fix with a reference. Vague findings ("SMB is insecure") are useless; this is specific, reproducible and fixable.

### 17.4 Risk ratings

Clients triage by severity, so rate consistently. Most teams use a scheme based on **likelihood × impact**, or a standard like **CVSS**. Whatever you use, apply it the same way every time and explain it, so a "High" means the same thing across findings. Crucially, rate the **chain**, not just the parts: three "medium" findings that together give domain admin should be surfaced as a high-severity attack path in the narrative, even if each link is individually medium. This is exactly what BloodHound's path view teaches — the whole is worse than the sum.

### 17.5 Remediation that gets done

A remediation is only good if it can be acted on. Make each one specific (the exact setting, not "harden it"), prioritised (what to do first — mirror Chapter 16's deployment order), and realistic (acknowledge where a fix is hard and suggest a compensating control). Where many findings share a root cause — say, a dozen findings that all stem from flat networking or missing logging — say so in the strategic recommendations, because fixing the root is worth more than fixing a dozen symptoms.

### 17.6 The retest

Good engagements end with a **retest**: after the client fixes the findings, you verify the fixes work and update each finding's status (fixed, partially fixed, not fixed, risk accepted). The retest is what turns a report from a list of complaints into a closed loop, and it is where the client gets real assurance. Offer it, and record the outcomes clearly.

### 17.7 Practising the report in the lab

You can — and should — practise reporting on your own lab work. After each part of this book, write up what you found as if `lab.local` were a client: the SMB-signing finding, the Kerberoastable service account, the shared local admin password, the short BloodHound path to Domain Admins. Rate them, chain them into a narrative ("from an unprivileged foothold to Domain Admin in four steps"), and write the remediations. Doing this turns a pile of commands into the professional artefact that actually protects an organisation — and it is the habit that separates someone who can run tools from someone who can do the job.

### Exercises

1. Write a one-page executive summary for a fictional engagement against `lab.local`, assuming you reached Domain Admin. No jargon; business impact and top three priorities only.
2. Write a full finding (title, rating, affected, description, reproduction, impact, remediation) for the Kerberoastable `svc_sql` account, modelled on Section 17.3.
3. Write the attack narrative that chains your lab findings from unprivileged foothold to Domain Admin. Then explain why the chain's severity is higher than any single finding's.
4. For three of your lab findings, write remediations specific enough that an administrator could implement each without asking you a follow-up question.

### Solutions

1. A strong summary states the bottom line first ("an attacker starting with no credentials on the internal network was able to gain complete control of the Windows domain within the test window"), names the few root causes in business terms (missing network segmentation and logging, weak service-account passwords, reused local admin passwords), and gives three prioritised actions, avoiding all technical jargon. The test is whether a non-technical director would know what to worry about and what to fund.
2. A good finding rates it High, names `svc_sql` and the affected SPN service, describes that any domain user can request and offline-crack its ticket, reproduces it with the `GetUserSPNs`/`hashcat` steps and evidence, explains the impact (compromise of the SQL service account and whatever it can reach, a step toward domain compromise), and remediates with "convert to a gMSA or set a 25+ character random password; disable RC4 for Kerberos", with a reference.
3. The narrative walks the reader: poisoned LLMNR → captured NTLM → relayed to an unsigned file server → local admin → dumped a shared local admin hash → pass-the-hash to a server where a Domain Admin had a session → stole that token → Domain Admin. Its severity exceeds any single link because the business impact is total domain compromise, which no individual "medium" finding conveys; the chain is the real risk, and rating only the parts would understate it.
4. Specific remediations name the exact control: "Enable the Group Policy setting *Microsoft network server: Digitally sign communications (always)* on all servers"; "Deploy LAPS via the official GPO template so each machine has a unique local administrator password"; "Set the domain lockout policy to 10 attempts per 15 minutes and deploy a banned-password list via Azure AD Password Protection". Each is actionable with no further questions — the mark of a remediation that will actually be done.

---

# Appendices

## Appendix A: Lab build quick reference

A condensed checklist for the Chapter 2 lab, for when you rebuild it.

**Network:** one isolated host-only/internal network `lab-net` = `10.10.0.0/24`. No route to the internet at rest; attach a temporary NAT adapter only to patch or download, then remove it.

**Hosts:**

| Host | OS | Address | Role |
| --- | --- | --- | --- |
| dc01 | Windows Server 2022/2025 Eval | 10.10.0.10 | Domain controller, DNS, `lab.local` |
| ws01 | Windows 10/11 Enterprise Eval | 10.10.0.20 | Domain-joined workstation |
| files01 | Windows Server Eval | 10.10.0.30 | Member server, file shares |
| target01 | Metasploitable / Ubuntu | 10.10.0.40 | Vulnerable Linux services |
| kali | Kali Linux | 10.10.0.50 | Attacker |

**Promote the DC:**

```
PS> Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
PS> Install-ADDSForest -DomainName "lab.local" -InstallDns -Force
```

**Deliberate weaknesses to seed (each closed in Ch. 16):**

- `svc_sql` with SPN `MSSQLSvc/files01.lab.local:1433` → Kerberoasting (Ch. 13).
- A user with `-DoesNotRequirePreAuth $true` → AS-REP roasting (Ch. 13).
- Shared local admin password on `ws01` and `files01` → lateral movement (Ch. 15); fix with LAPS (Ch. 16).
- SMB signing not required on `files01` → NTLM relay (Ch. 14).
- `bob` granted an excessive ACL (e.g. `GenericAll`) over a higher-privileged object → ACL abuse (Ch. 15).
- LLMNR/NBT-NS left enabled → poisoning (Ch. 6, 14).

**Golden rule:** snapshot every VM in a clean "baseline" state, and roll back after destructive exercises.

## Appendix B: Tool reference

What each tool is for and where it comes from. Install the offensive tools from Kali's repositories or the official project; they are legitimate security software, to be used only within authorised scope.

**Discovery and enumeration**

- **Nmap** (nmap.org) — host discovery, port scanning, version/OS detection, and the NSE scripting engine.
- **netexec** (the maintained successor to CrackMapExec) — swiss-army enumeration and auth testing across SMB/LDAP/WinRM/MSSQL.
- **enum4linux-ng** — SMB/Windows enumeration wrapper.
- **ldapsearch** (OpenLDAP) — raw LDAP queries.
- **snmpwalk / onesixtyone** — SNMP enumeration and community-string discovery.

**Traffic and MITM**

- **tcpdump / Wireshark / tshark** — packet capture and analysis.
- **bettercap / ettercap / arpspoof (dsniff)** — LAN MITM frameworks for lab use.
- **Responder** — LLMNR/NBT-NS/mDNS poisoner and credential capturer.

**Wireless** (use only against your own AP)

- **aircrack-ng suite** (airmon-ng, airodump-ng, aireplay-ng, aircrack-ng) — monitor mode, capture, deauth, crack.
- **hcxdumptool / hcxtools** — PMKID capture and conversion.
- **Kismet** — wireless detection and WIDS.

**Cracking**

- **hashcat** (GPU) and **John the Ripper** — offline password/hash cracking. Modes used here: 22000 (WPA), 13100 (Kerberoast), 18200 (AS-REP), 5600 (NTLMv2).

**Active Directory**

- **Impacket** (GetUserSPNs, GetNPUsers, secretsdump, ntlmrelayx, psexec, wmiexec) — the Python Swiss army knife for Windows protocols.
- **BloodHound / SharpHound / bloodhound-python** — AD attack-path graphing.
- **kerbrute** — fast Kerberos pre-auth username enumeration and spraying.
- **mimikatz** — Windows credential extraction (used in the lab to understand credential theft and its detection).

**Pivoting**

- **chisel, ligolo-ng, proxychains**, and Metasploit's routing — tunnelling and pivoting.

**Platforms for legal practice:** Hack The Box, TryHackMe, VulnHub, PortSwigger Web Security Academy, and bug-bounty programs on HackerOne/Bugcrowd/Intigriti (within each program's published scope).

## Appendix C: Glossary

- **Active Directory (AD):** Microsoft's directory service managing identities and access across a Windows network.
- **ARP (Address Resolution Protocol):** maps IP addresses to MAC addresses on a local segment; unauthenticated, hence spoofable.
- **AS-REP roasting:** cracking the AS-REP of an account that does not require Kerberos pre-authentication, needing no credential.
- **BloodHound:** a tool that models AD as a graph of attack paths.
- **BSSID:** the MAC address identifying a specific wireless access point.
- **CCMP:** the AES-based cipher used by WPA2.
- **DCSync:** abusing directory-replication rights to pull password hashes from a DC.
- **Deauthentication attack:** forging 802.11 deauth frames to disconnect a client, often to force a handshake.
- **Domain controller (DC):** a server holding the AD database and answering authentication.
- **Evil twin:** a rogue access point impersonating a legitimate SSID to lure clients.
- **gMSA (Group Managed Service Account):** an AD account whose long password AD manages and rotates automatically.
- **Golden ticket:** a forged Kerberos TGT made with the `krbtgt` key, granting arbitrary identity.
- **Handshake (4-way):** the WPA2 key-exchange that proves knowledge of the passphrase and derives session keys.
- **Kerberoasting:** requesting a service ticket for an SPN and cracking it offline to recover the service account's password.
- **Kerberos:** AD's default authentication protocol, based on tickets issued by the KDC.
- **KDC (Key Distribution Center):** the Kerberos service on a DC that issues tickets.
- **LAPS:** Local Administrator Password Solution; unique, rotated local admin passwords per machine.
- **Lateral movement:** moving from one compromised host to another using stolen credentials.
- **LLMNR / NBT-NS:** legacy Windows name-resolution protocols that broadcast queries and can be poisoned.
- **MAC address:** a 48-bit hardware address identifying a network interface on a segment.
- **MIC (Message Integrity Code):** the value in the WPA2 handshake proving each side derived the same keys.
- **MITM (machine-in-the-middle):** an attacker positioned to read/alter traffic between two parties.
- **Monitor mode:** a wireless card mode that captures all 802.11 frames in the air, not just those addressed to it.
- **NTLM:** a legacy challenge-response authentication protocol; its response derives from the NT hash.
- **NT hash:** MD4 of the UTF-16LE password; password-equivalent for NTLM and RC4 Kerberos.
- **PMK / PMKID / PTK / KCK:** the WPA2 key hierarchy (master key, its identifier, the per-session transient key, and the key that signs the handshake).
- **Pass-the-hash / pass-the-ticket:** authenticating with a stolen NT hash or Kerberos ticket instead of a password.
- **Pivoting:** using a compromised host as a relay to reach networks beyond it.
- **RID:** the relative identifier at the end of a SID, naming a principal within a domain.
- **SAE (Simultaneous Authentication of Equals):** WPA3's password-authenticated key exchange, resistant to offline cracking.
- **SID (Security Identifier):** the immutable identifier Windows uses for a principal in access checks.
- **SMB signing:** cryptographic signing of SMB sessions; prevents NTLM relay.
- **SPN (Service Principal Name):** maps a service instance to its account; the basis of Kerberoasting.
- **TGT / TGS:** the ticket-granting ticket (proves identity to the KDC) and the service ticket (proves access to a service).
- **WIDS:** wireless intrusion-detection system.
- **WPA2 / WPA3:** current and newer Wi-Fi security; WPA3's SAE removes WPA2's offline-cracking weakness.

## Appendix D: References and further reading

Primary documentation and standards

- IEEE 802.11 standard (Wi-Fi), including the 4-way handshake and SAE.
- Microsoft Active Directory, Kerberos (RFC 4120) and NTLM documentation; the SMB protocol specification.
- RFC 1320 (MD4), RFC 2898 (PBKDF2), RFC 4120 (Kerberos V5).
- MITRE ATT&CK (attack.mitre.org) — the standard taxonomy mapping every technique in this book to a T-number, invaluable for detection engineering.

Law and ethics

- Computer Fraud and Abuse Act (US, 18 U.S.C. § 1030); Computer Misuse Act 1990 (UK); EU Directive 2013/40/EU.
- Published penetration-testing policies of the major cloud providers.
- Bug-bounty platform policies (HackerOne, Bugcrowd, Intigriti).

Tools and techniques (official project documentation)

- Nmap reference guide; Aircrack-ng and hcxtools documentation; hashcat wiki (hash modes).
- Impacket, BloodHound/SharpHound, Responder, netexec, kerbrute project documentation.
- Microsoft guidance: securing privileged access / tiered administration, LAPS, Credential Guard, gMSAs, disabling LLMNR, requiring SMB signing.

Learning platforms

- Hack The Box, TryHackMe, VulnHub, PortSwigger Web Security Academy.
- The companion volumes in this library on general penetration-testing methodology, web application hacking, and capture-the-flag practice.

Research worth reading

- The Dragonblood analysis of WPA3/SAE implementations (Vanhoef & Ronen, 2019).
- The KRACK key-reinstallation attacks on WPA2 (Vanhoef & Piessens, 2017).
- BloodHound's original "six degrees of Domain Admin" presentation.

## Appendix E: How the examples were tested

All runnable examples were executed on 23 December 2026 in a Linux sandbox running Python 3.13.18, with the `cryptography`/`hashlib` standard facilities. The sandbox is a plain machine with none of the offensive tooling installed, which is why the split below is as it is. Hashes, keys and derived values in the text are the exact outputs of that run; several are checked against published test vectors so you can reproduce them.

**Run and checked against published vectors:**

- WPA2 PMK via PBKDF2-HMAC-SHA1 (4096 iterations), checked against the IEEE 802.11 test vector `password`/`IEEE` → `f42c6f…10a12e` (Chapter 9).
- MD4 / NTLM hash, pure-Python MD4 checked against RFC 1320 (`md4('')` and `md4('abc')`) and the standard empty-password NT hash `31d6…089c0` (Chapters 13, 14).

**Run (self-consistent demonstrations):**

- Subnet arithmetic with Python's `ipaddress` (Chapter 3).
- TCP banner grabbing against two local stand-in services greeting as SMTP and SSH (Chapter 5). The demonstration launches the fake services on localhost and reads their banners; nothing external was contacted.
- A multi-host port-and-banner sweeper (shown, intended to be run against your own lab).
- Byte-level ARP frame construction, 42 bytes, with the opcode decoded back out (Chapter 6).
- A local TCP port-forwarder demonstrating the pivot mechanism, splicing a client to a local "internal" service (Chapter 7).
- The full WPA2 key chain: PMK → PTK (PRF-512) → KCK → MIC, including the demonstration that a wrong passphrase yields a non-matching MIC (Chapter 9).
- A breadth-first shortest-path search over a small hand-built AD graph, reproducing BloodHound's path idea (Chapter 12).
- The RC4-HMAC Kerberos key shown to equal the account's NT hash (Chapter 13).
- Password-spray lockout arithmetic (Chapter 14).

**Not run (written to match official documentation and real tool behaviour as of December 2026, and marked *not run* in the text):**

- Everything driving a security tool against a live host, domain or access point: `nmap`, `tcpdump`, `netexec`, `enum4linux-ng`, `ldapsearch`, `snmpwalk`, `bettercap`/`responder`, the `aircrack-ng` suite, `hcxdumptool`, `hashcat`, `aircrack-ng`, Impacket (`GetUserSPNs`, `GetNPUsers`, `secretsdump`, `ntlmrelayx`, `psexec`), `bloodhound-python`/`SharpHound`, `kerbrute`, `mimikatz`, `chisel`/`ligolo-ng`/`proxychains`.
- Everything needing a running Windows domain, a wireless card in monitor mode, or multiple networked machines.

Tool output shown for the *not run* items is representative of the shape and fields real tools produce; exact values will differ on your lab. The computed outputs for the *run* items are exact and reproducible.

> **A closing word.** You now hold techniques that can take a network apart. The whole book has pointed at one discipline: use them only where you are authorised, in your own lab or with written permission, and spend as much effort on the detection and defence beside each attack as on the attack itself. The best people in this field are the ones who can break in *and* make sure no one else can. Go be one of those.
