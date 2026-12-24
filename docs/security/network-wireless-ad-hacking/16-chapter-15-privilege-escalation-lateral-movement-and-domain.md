# Chapter 15: Privilege escalation, lateral movement and domain dominance


This chapter joins the pieces into the shape of a real intrusion: from a foothold and some credentials to control of machines, to more credentials, to — eventually — the domain. It is the most sensitive material in the book, so it keeps the posture Section 1.6 set out: it explains each technique and the trust it abuses, shows it against the lab at the level that teaches the concept, and pairs every one with detection and defence. It does **not** provide a ready-to-run, end-to-end domain-takeover script, because that is the operational playbook of a real attack, and the understanding is what makes you a better tester and defender, not a copy-paste chain.

## 15.1 The loop

Modern AD intrusions run a loop: **gather credentials → move to a new machine → gather more credentials → repeat**, climbing the privilege ladder until a credential works on a domain controller. BloodHound (Chapter 12) is the map of where the loop can go; this chapter is the moves it makes. Each move is the abuse of a legitimate Windows mechanism.

## 15.2 Pass-the-hash and pass-the-ticket

From Chapter 14: the NTLM response is computed from the **NT hash**, not the plaintext. So an attacker who has a user's hash (from `responder`, from dumping a machine's memory or SAM, from a cracked Kerberoast) can authenticate as that user **without knowing the password** — **pass-the-hash**.

```
kali> netexec smb 10.10.0.30 -u alice -H <alice-NT-hash>         # authenticate with the hash
kali> impacket-psexec -hashes :<NT-hash> lab.local/alice@10.10.0.30
```

**not run.** The Kerberos equivalent is **pass-the-ticket**: steal a Kerberos TGT or service ticket from a machine's memory and present it as your own. Both abuse the fact that the secret material (hash or ticket), not the password, is what Windows actually checks. This is why a Domain Admin logging on to an ordinary workstation is so dangerous — their credential material is now in that workstation's memory, one `HasSession` edge away from an attacker who controls it.

## 15.3 Credential dumping

The fuel for the loop is credentials pulled from machines the attacker controls (locally, as administrator):

- **SAM/LSA**: local account hashes and secrets from a workstation or server.
- **LSASS memory**: logged-on users' hashes and sometimes tickets — the classic `mimikatz` target.
- **DPAPI, credential vaults, browser stores**: saved secrets.
- **The `ntds.dit` database** on a DC: *every* domain hash at once (Section 15.6).

```
kali> impacket-secretsdump lab.local/alice@10.10.0.30 -hashes :<hash>
```

**not run.** Tooling such as `mimikatz` and `secretsdump` performs these dumps. This book treats them at the level of "what they retrieve and how a defender detects them", not as a tutorial in evading the endpoint protection that watches for them — again, the Section 1.6 line between understanding and evasion tradecraft.

## 15.4 ACL abuse

Chapter 12's graph edges like `GenericAll`, `WriteDacl` and `ForceChangePassword` are privilege-escalation primitives. If `bob` has `ForceChangePassword` over `alice`, he can reset her password and log in as her. If a group `bob` controls has `GenericAll` over a computer or another user, he can take it over. These are not exploits of a bug; they are misconfigured permissions, and they are the most common real-world escalation path because organisations accumulate excessive ACLs over years. The fix is the audit-and-remove work of Chapter 12's defence section. In the lab, exercise the `GenericAll`/`ForceChangePassword` right you granted `bob` in Chapter 2 and watch a low-privileged user take over a higher one through nothing but permissions.

## 15.5 Delegation and GPO abuse

Two more legitimate mechanisms that become escalation paths when misconfigured:

- **Kerberos delegation** lets a service act on behalf of users. **Unconstrained** delegation on a server means that server caches the TGTs of everyone who connects — compromise it and you harvest those TGTs. **Constrained** and **resource-based constrained** delegation have their own well-documented abuse paths. The defence is to avoid unconstrained delegation entirely and tightly scope the constrained kinds.
- **GPO abuse**: an attacker who can edit a Group Policy Object applied to many machines can push a scheduled task or script to all of them. The defence is to restrict who can edit GPOs and to audit GPO changes.

Each is named here so you recognise it in BloodHound output and in your own domain; each has a defensive control that belongs in Chapter 16's hardening.

## 15.6 Domain dominance: the top of the ladder

Once an attacker reaches the right privilege, a few techniques give durable control of the whole domain. Understanding them is essential for defenders, so here is what each *is* and why it is so serious — stated as mechanism and consequence, not as a runnable recipe:

- **DCSync**: an account with directory-replication rights can ask a DC to replicate account data, including password hashes — up to and including `krbtgt` and every user. It abuses a legitimate replication protocol, so it can look like normal DC-to-DC traffic. Defence: restrict replication rights to actual DCs and alert on replication requests from anything else.
- **Golden ticket**: with `krbtgt`'s hash (Section 11.4), an attacker forges TGTs for any identity, including fictional Domain Admins, with long lifetimes — near-total, persistent control until `krbtgt` is reset *twice*. Defence: protect DCs absolutely, reset `krbtgt` periodically and after any suspected compromise, and watch for tickets with anomalous lifetimes.
- **Silver ticket**: with a single service account's key, forge service tickets for that one service — narrower than golden, but stealthier because the DC is never contacted. Defence: strong service-account keys (gMSA), and encourage AES over RC4.
- **DCShadow** and other persistence tricks register rogue changes or backdoors in the directory. Defence: tight control of who holds directory-level rights and monitoring of directory changes.

The common thread: at the top, the attacks stop looking like attacks and start looking like Active Directory doing its job — replication, ticket issuance, policy. That is why detection at this level depends on knowing what *normal* looks like (which DCs replicate, which accounts have these rights) and alerting on anything outside it, and why the real defence is making sure an attacker never reaches this rung at all.

## 15.7 Persistence (named, not armed)

Real attackers, having won, stay. They add themselves to privileged groups, create hidden accounts, set `AdminSDHolder` or ACL backdoors, plant golden tickets, or register delegation. A tester may demonstrate that persistence is possible in the lab and must document it, but this book does not provide persistence or anti-removal tooling — the goal is to show the defender what to hunt for (unexpected privileged-group changes, new accounts, ACL modifications on protected objects, anomalous tickets), not to equip someone to keep a hold they should not have.

## Detect and defend

**Detect.** Lateral movement and escalation leave tracks across endpoints and the directory: remote execution (`psexec`-style service creation — Event ID 7045, 4697), LSASS access by unusual processes (a core EDR detection), logons of privileged accounts on unusual hosts (4624/4672 where a DA appears on a workstation), ACL and privileged-group changes (4728/4732/4756, 5136), and the domain-dominance signals in 15.6 (replication from non-DCs, abnormal ticket lifetimes). The pattern that matters is a *sequence*: enumeration, then a new admin logon, then credential access, then movement — which is why correlating across hosts (SIEM, Defender for Identity, EDR) catches what any single event might not.

**Defend.** The whole of Part IV points at the same hardening, gathered in Chapter 16:

- **Tiered administration** so Domain Admin credentials never touch workstations (kills pass-the-hash of DA creds and the `HasSession` edge).
- **LAPS** so every machine's local admin password is unique (kills lateral movement via shared local admin).
- **Credential Guard** and modern Windows protections so LSASS does not yield hashes.
- **Least privilege on ACLs and delegation** (kills ACL-abuse and delegation paths).
- **Protect `krbtgt` and the DCs absolutely**, reset `krbtgt` on a schedule, and restrict replication rights (blunts golden ticket and DCSync).
- **EDR plus directory monitoring** to catch the sequence even when each step is subtle.

## Exercises

1. In the lab, use the `ForceChangePassword` or `GenericAll` right you gave `bob` in Chapter 2 to take over a higher-privileged account, following the edge BloodHound shows. Document the exact right abused — that is a finding.
2. Dump the local SAM of `ws01` (as a local admin, in the lab) and use a recovered local admin hash to authenticate to `files01` by pass-the-hash. Then deploy LAPS and show the same hash no longer works anywhere else. What changed?
3. Explain, without running it, why an attacker with `krbtgt`'s hash has near-total and near-permanent control of the domain, and why `krbtgt` must be reset twice to evict them.
4. For each domain-dominance technique in 15.6, state the one legitimate mechanism it abuses and the single detection signal a defender would watch for.

## Solutions

1. Following the edge, `bob` resets the target's password (ForceChangePassword) or otherwise takes control (GenericAll) and authenticates as the higher-privileged user. The finding is not "bob is bad" but "bob's group holds an excessive right over a privileged object" — remove the right and the edge disappears.
2. Before LAPS, the shared local admin hash recovered from `ws01` authenticates to `files01` too (pass-the-hash across machines with the same local admin password). After LAPS, each machine has a unique, rotated local admin password, so the hash from `ws01` is useless on `files01` — lateral movement via shared local admin is cut. What changed is uniqueness: the attack depended on password reuse across machines.
3. `krbtgt`'s key encrypts every TGT, so its hash lets an attacker forge a valid TGT for any identity (a golden ticket) with a chosen lifetime — effectively authenticating as anyone, including Domain Admins, at will. It must be reset twice because AD keeps the current and previous `krbtgt` password to allow tickets to validate during rotation; one reset leaves the old key (the one the attacker holds) still valid, so two resets are needed to fully invalidate forged tickets.
4. DCSync abuses directory replication; watch for replication requests from non-DC accounts. Golden ticket abuses TGT issuance via `krbtgt`; watch for tickets with anomalous (very long) lifetimes and krbtgt usage anomalies. Silver ticket abuses a service account's key to forge service tickets; watch for service access with no corresponding TGS request at the DC. DCShadow abuses directory change replication; watch for unexpected registration of a rogue "DC" and out-of-band directory changes.

---

# Part V — Defend and report
