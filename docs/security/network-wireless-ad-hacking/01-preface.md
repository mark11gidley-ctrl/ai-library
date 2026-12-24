# Preface


This book teaches you to attack networks the way a professional penetration tester does: on purpose, with permission, to find the holes before a criminal does. It covers three layers that sit under almost every real intrusion. The **wired network** that moves packets between machines. The **wireless network** that lets those machines join without a cable. And **Active Directory**, the identity system that decides who is allowed to do what across a Windows estate. An attacker who understands all three can often walk from a single foothold to complete control of an organisation. A defender who understands all three can stop them.

Everything in this book is built to be practised safely and legally, on equipment you own, inside a lab you build in Chapter 2. Every attack is paired with the question that matters more than the attack: how do you see it happening, and how do you shut it down?

## A warning you must read before anything else

Scanning, intercepting, cracking or logging into a network, a wireless access point or a computer you do not own, without clear written permission, is a crime in most of the world. In the United States it falls under the Computer Fraud and Abuse Act; in the United Kingdom, the Computer Misuse Act 1990; in the EU, national laws implementing the Directive on attacks against information systems (2013/40/EU). Capturing other people's wireless traffic can additionally break wiretapping and privacy law. People go to prison for things that this book will teach you to do in an afternoon.

The difference between a penetration tester and a criminal is not skill. It is **authorisation**. Chapter 1 is about nothing else, and it is the most important chapter in the book. The hands-on work in every later chapter targets one of exactly three things: a lab you built on your own hardware, your own home Wi-Fi, or a practice platform whose owners have published rules that permit it. There is no fourth option. If you ever find yourself reaching for "it's just a quick scan of the coffee-shop network", close the laptop.

## Who this book is for

It is written for the person who can use a computer confidently, has met the command line, and wants to understand offensive security properly rather than by copying commands they do not understand. You do not need prior security experience. You should be comfortable installing software, editing text files, and reading a short Python script. If you have read the companion volume on Git, the command line and developer tools in this library, you have everything you need.

Three readers in particular will get the most from it. The aspiring penetration tester or red teamer who wants a grounded first path through network, wireless and AD attacks. The defender, blue-teamer or system administrator who keeps getting told these attacks exist and wants to see them from the other side so the defences finally make sense. And the curious engineer who wants to know how the identity and network plumbing they rely on every day can actually be broken.

## Where it sits in the series

This is one of several security books in this library. Companion volumes cover general penetration-testing methodology, web application hacking, and capture-the-flag practice. To avoid repeating them, this book stays in its lane. It does not teach broad methodology, web vulnerabilities such as SQL injection and cross-site scripting, binary exploitation, or how to compete in a CTF. Where one of those topics touches our path, the text names it and points you to the right companion rather than re-explaining it. What this book owns is the network, the air around it, and the directory that governs it.

## How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Groundwork | 1 to 3 | Work legally and safely, build a full home lab with a Windows domain, and read a network the way an attacker does |
| II. The wired network | 4 to 7 | Discover hosts, enumerate services, understand machine-in-the-middle attacks, and pivot through a foothold |
| III. The air | 8 to 10 | Understand 802.11, test your own Wi-Fi's WPA2 and WPA3, and recognise rogue access points |
| IV. The directory | 11 to 15 | Enumerate Active Directory, attack Kerberos and NTLM, and trace privilege-escalation paths in your lab domain |
| V. Defend and report | 16 to 17 | Detect every attack in the book and write the report that makes the work worth something |

Read Part I in order; everything later assumes you have a working lab. After that the parts are fairly independent, though the Active Directory chapters build on each other and should be read in sequence. Chapter 16 gathers the defensive material into one place, but you will have met most of it already, because every attack chapter ends with detection and defence for the attack it just showed.

## Conventions

- `$ command` is typed at a Linux shell (on your Kali attacker box unless stated). Do not type the `$`.
- `PS>` is a Windows PowerShell prompt; `C:\>` is the old Windows command prompt.
- `kali>` is used when it matters that a command runs on the attacker machine specifically.
- Lines with no prompt are output.
- Placeholders look `<like-this>` and you replace them, brackets and all.
- A box marked **Lab only** means the technique is shown against lab machines you built and must never be pointed anywhere else.
- A box marked **Detect** or **Defend** is the blue-team side of the attack just described.

## How the examples were tested

This book was written and its runnable examples executed on 23 December 2026, in a Linux sandbox running Python 3.13. The sandbox is deliberately a plain machine, not a hacking distribution: it has no `nmap`, no `aircrack-ng`, no `hashcat`, no Impacket and no Windows domain. That shaped an honest split, which the library insists on and which Appendix E records in full.

The examples that compute something from a password, a key or a protocol — the WPA2 pairwise master key, the NTLM hash, the Kerberos RC4 key, the password-spray lockout arithmetic, the attack-path graph — are **run**. Their outputs in the text are real, and several are checked against published test vectors so you can verify them yourself. The examples that drive a security tool against a live host or domain — `nmap`, `aircrack-ng`, `hashcat`, `responder`, `ntlmrelayx`, BloodHound, and everything that needs a running Windows domain or a wireless card in monitor mode — are **not run** here. They are written to match the official documentation and the tools' real behaviour as of December 2026, and they are the exact commands you will run in the lab from Chapter 2. Every such block is marked **not run**. Nothing in this book was executed against any network, host or access point that the author did not own.

A short note on realism: screen output from tools like `nmap` and `hashcat` changes slightly between versions and wildly between targets. Treat the tool outputs shown as representative of shape and fields, not as something your machine will reproduce byte for byte. The computed outputs are a different matter — those are exact.

---

# Part I — Groundwork
