# Chapter 16: Detecting and stopping it all


Every attack chapter ended with its own detection and defence. This chapter gathers them into a coherent defensive program, because the point of learning to attack is to build networks that do not fall. The striking thing, once the attacks are laid side by side, is how few controls defeat so many of them. A handful of changes — segmentation, SMB signing, disabling LLMNR, strong secrets, tiered administration — defuse most of the book. This chapter is that handful, organised so a defender can act on it.

## 16.1 The logging foundation

You cannot detect what you do not record. Before any clever detection, get the telemetry:

- **Enable meaningful Windows auditing.** Turn on logon auditing (4624/4625/4672), Kerberos auditing (4768/4769/4771), account-management auditing (4720/4728/4732/4756), and object-access where needed (4662/5136 for directory changes). The defaults are not enough.
- **Deploy Sysmon** on endpoints and servers for process creation (with command lines), network connections, and especially **LSASS access** (Sysmon Event ID 10) — the single most valuable endpoint signal for credential theft.
- **Centralise logs** into a SIEM so you can correlate across hosts. Lateral movement is a *sequence across machines*; a single host's logs rarely tell the story.
- **Keep enough history.** Intrusions are often found weeks later; 90+ days of security logs is a reasonable floor.

## 16.2 The network controls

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

## 16.3 The wireless controls

From Part III:

- **WPA3-only** where device support allows; otherwise WPA2 with a **long random passphrase** and **802.11w** enabled, and understand transition mode's residual WPA2 crackability.
- **Enterprise (802.1X)** with **enforced server-certificate validation** on clients, removing the shared passphrase and defeating the credential-stealing evil twin.
- **WIDS** and periodic rogue-AP sweeps (wireless and wired side).
- **Segregate wireless** (guest/IoT/corporate SSIDs on separate VLANs) so a cracked or spoofed wireless network reaches nothing important.

## 16.4 The identity controls

From Part IV, the ones that matter most:

- **Tiered administration (the "red forest" idea).** Classify assets into Tier 0 (DCs, identity systems), Tier 1 (servers), Tier 2 (workstations). An admin account for one tier may never log on to a lower tier. This single model removes the `HasSession` goldmine — Domain Admin credentials stop landing on workstations — and breaks the credential-theft loop of Chapter 15.
- **LAPS** (Local Administrator Password Solution): a unique, rotated local admin password per machine, killing lateral movement via shared local admin.
- **Strong service-account secrets, ideally gMSAs**, defeating Kerberoasting; **require Kerberos pre-authentication** everywhere, defeating AS-REP roasting; **disable RC4** for Kerberos.
- **Credential Guard** and modern Windows protections so LSASS does not surrender hashes to `mimikatz`-style dumping.
- **Least privilege on ACLs and delegation.** Run **BloodHound against your own domain** and systematically cut the shortest paths to Tier 0. Remove unconstrained delegation. This is the highest-leverage AD hardening there is.
- **Protect and monitor `krbtgt`**: reset it on a schedule (twice), and restrict directory-replication rights so DCSync from a non-DC stands out.
- **Multi-factor authentication** on anything that will take it, so a sprayed or cracked password is not enough by itself.
- **Strong password policy with a banned-password list**, defeating spraying's reliance on predictable choices.

## 16.5 Detection, organised by attacker stage

Map detections to where the attacker is, so a SIEM can tell a story:

- **Reconnaissance**: port-scan patterns (flow/IDS), mass LDAP/SMB enumeration, SharpHound-style bursts, honeytoken touches.
- **Credential access**: `responder`-style poisoning answers, NTLMv2 captures to the wrong host, Kerberoast/AS-REP request bursts (4769 RC4, 4768 no-preauth), LSASS access (Sysmon 10), broad-shallow failed logons (spraying, 4625).
- **Lateral movement**: remote service creation (7045/4697), privileged logons on unusual hosts (4624/4672), pass-the-hash indicators.
- **Escalation / dominance**: privileged-group and ACL changes (4728/4732/5136), replication from non-DCs (DCSync), anomalous ticket lifetimes (golden ticket).

**Honeytokens tie it together.** A fake privileged account that nothing legitimate ever touches, a fake SPN, a decoy share — any interaction with them is a near-zero-false-positive alarm, and they catch attackers at exactly the enumeration and credential stages where real detection is hardest.

## 16.6 The deployment order

If you are defending a real domain and do not know where to start, this order gives the most risk reduction soonest:

1. Turn on the logging in 16.1 — you are blind without it.
2. Disable LLMNR/NBT-NS and require SMB signing — cheap, and kills poisoning and relay.
3. Deploy LAPS — kills shared-local-admin lateral movement.
4. Enforce tiered administration for Tier 0 — stops DA credentials reaching workstations.
5. Fix service accounts (gMSA, pre-auth, disable RC4) — kills roasting.
6. Run BloodHound on yourself and cut the top three shortest paths to Domain Admins.
7. Segment the network and add MFA.

Each step removes a whole class of attack from this book. Defence, unlike offence, compounds: by step 4 most of Part IV no longer works.

## Exercises

1. Take any three attacks from this book and, for each, name the single control from this chapter that most cheaply defeats it. Note how often the same few controls recur.
2. On the lab, enable the auditing in 16.1 and Sysmon, then re-run a Kerberoast and a password spray. Which events fire, and could you distinguish the two from the logs alone?
3. Deploy LAPS in the lab (or simulate unique local admin passwords) and re-test the Chapter 15 lateral-movement exercise. Confirm it fails.
4. Run BloodHound against your own lab domain and carry out the "cut the shortest path to Domain Admins" exercise. How many edges did you have to remove before the shortest path grew meaningfully longer?

## Solutions

1. Examples: NTLM relay → require SMB signing; Kerberoasting → gMSA/strong service passwords; lateral movement via shared local admin → LAPS; name poisoning → disable LLMNR; pivoting/scanning → segmentation. The recurrence of SMB signing, LLMNR, LAPS, tiering and segmentation across many attacks is the chapter's main lesson.
2. Kerberoasting fires 4769 events (RC4 encryption, many SPNs from one account); spraying fires 4625 (or Kerberos 4771) across many accounts with one failure each. Yes — the shapes differ clearly: Kerberoast is ticket *requests* concentrated on one requester; spraying is logon *failures* spread across many targets.
3. With unique per-machine local admin passwords, the hash recovered from one machine no longer authenticates to another, so the pass-the-hash lateral move fails. The attack depended entirely on password reuse that LAPS eliminates.
4. The answer depends on your lab's configuration, but the experience is the point: usually a small number of specific edges (an over-privileged group membership, an excessive ACL, a DA session on a workstation) account for the short path, and removing just those lengthens it dramatically. That is why targeted edge-cutting beats broad, unfocused hardening.
