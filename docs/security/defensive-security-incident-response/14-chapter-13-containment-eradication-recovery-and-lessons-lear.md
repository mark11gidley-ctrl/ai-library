# Chapter 13. Containment, Eradication, Recovery and Lessons Learned


Once you understand an incident well enough, you act: stop the damage spreading, remove the attacker completely, restore normal operation safely, and learn from what happened. Acting too early tips off the attacker and leaves parts of their access in place; acting too late lets them do more harm. This chapter covers how to make that call and how to carry out each phase, with playbooks for the two incident types that cause the most damage, ransomware and business email compromise.

## 13.1 When to contain

The central tension is **containment versus observation**. Containing immediately limits harm, but a sophisticated attacker who notices will change tools, accelerate their plans (for example, start encrypting) or hide deeper. Observing for a while lets you find all their footholds, so that when you act you remove everything at once.

Contain immediately when:

- data is actively being stolen or destroyed, or ransomware is spreading,
- safety or critical services are at risk,
- the attacker has (or is about to get) domain or cloud administrator access,
- legal or regulatory duties require it.

Consider a short period of observation, with tight monitoring and a containment plan ready, when the activity is limited, you lack scope, and premature action would just make the attacker switch to footholds you have not found. This is a business and risk decision for the incident commander and business owner, not for the analyst alone. Record the decision and the reasons.

## 13.2 Containment options

| Option | Effect | Trade-off |
| --- | --- | --- |
| EDR network isolation | Host can talk only to the EDR console | Fast and reversible; keeps the machine running for memory collection |
| Host firewall quarantine | Similar, without EDR | Needs admin access; existing allow rules may still apply |
| Switch port or VLAN change | Moves the host to a quarantine network | Works on devices without agents; may need network team |
| Disable account, reset password, revoke sessions | Stops credential use | Tokens already issued may live on unless revoked; attacker may have other accounts |
| Block indicators | Firewall, proxy, DNS and email blocks on attacker infrastructure | Easy; attackers change infrastructure |
| Shut down or disconnect a service | Stops all access | Business impact; loses volatile evidence if machines are powered off |
| Segment or cut network links | Isolates whole sites or zones | Drastic but sometimes right for spreading ransomware |

Prefer containment that **keeps the system running** so you can still collect memory and live data (Chapter 14). Never simply power off a compromised machine unless spreading damage forces you to; you lose memory contents, which may hold the only copy of the attacker's tools and keys.

**Linux host quarantine.** When EDR is unavailable, a temporary nftables table can isolate a Linux server while keeping responders' access. It uses a higher priority than the normal ruleset, so it applies first, and it can be removed with one command:

```text
#!/usr/sbin/nft -f
# quarantine.nft: isolate a compromised Linux host but keep responders' access.
# Allows only the EDR/management server and the forensic workstation; drops and logs the rest.
# Load with: nft -f quarantine.nft   (remove with: nft delete table inet quarantine)

define RESPONDERS = { 10.0.30.50, 10.0.30.51 }     # forensic workstation, jump host
define EDR_SERVER = 10.0.20.15

table inet quarantine {
    chain input {
        type filter hook input priority -10; policy drop;
        iif "lo" accept
        ip saddr $RESPONDERS tcp dport 22 accept
        ip saddr $EDR_SERVER accept
        ct state established,related ip saddr { $RESPONDERS, $EDR_SERVER } accept
        log prefix "quarantine-in: " level warn
    }
    chain output {
        type filter hook output priority -10; policy drop;
        oif "lo" accept
        ip daddr $RESPONDERS ct state established,related accept
        ip daddr $EDR_SERVER accept
        log prefix "quarantine-out: " level warn
    }
}
```

```text
$ sudo nft -c -f quarantine.nft && echo "nft -c: OK"
nft -c: OK
```

**User and Windows host containment.** This PowerShell script performs the usual first steps for a compromised user and workstation: disable the account, reset the password twice, revoke cloud sessions and tokens, and isolate the workstation with Windows Firewall while keeping the EDR server reachable. It was checked with the PowerShell parser but not run, because the test machine was Linux:

```powershell
# Invoke-Containment.ps1: first containment steps for a compromised user and workstation.
# Run from an admin workstation with the ActiveDirectory and Microsoft.Graph modules. Not run here.
param(
    [Parameter(Mandatory)] [string] $SamAccountName,
    [Parameter(Mandatory)] [string] $UserPrincipalName,
    [Parameter(Mandatory)] [string] $ComputerName,
    [Parameter(Mandatory)] [string] $IncidentId
)

# 1. Disable the on-premises account and record why
Disable-ADAccount -Identity $SamAccountName
Set-ADUser -Identity $SamAccountName -Description "Disabled $(Get-Date -Format s) for $IncidentId"

# 2. Reset the password twice so any captured hash or cached credential is useless
foreach ($i in 1..2) {
    $pw = ConvertTo-SecureString ([guid]::NewGuid().ToString() + 'aA1!') -AsPlainText -Force
    Set-ADAccountPassword -Identity $SamAccountName -Reset -NewPassword $pw
}

# 3. Revoke cloud sessions and refresh tokens (Microsoft Entra ID)
Connect-MgGraph -Scopes 'User.RevokeSessions.All' -NoWelcome
Revoke-MgUserSignInSession -UserId $UserPrincipalName | Out-Null

# 4. Network-isolate the workstation with Windows Firewall, keeping the EDR server reachable
Invoke-Command -ComputerName $ComputerName -ScriptBlock {
    param($Edr)
    New-NetFirewallRule -DisplayName 'IR-allow-EDR-out' -Direction Outbound -RemoteAddress $Edr -Action Allow | Out-Null
    New-NetFirewallRule -DisplayName 'IR-allow-EDR-in'  -Direction Inbound  -RemoteAddress $Edr -Action Allow | Out-Null
    Set-NetFirewallProfile -All -DefaultInboundAction Block -DefaultOutboundAction Block -Enabled True
} -ArgumentList '10.0.20.15'

Write-Output "$(Get-Date -Format s) $IncidentId contained user $SamAccountName and host $ComputerName"
```

Two cautions. First, setting the default firewall action to block does not remove existing *allow* rules on the host (for example a rule allowing RDP from the management network), so check enabled rules or prefer EDR isolation. Second, revoking refresh tokens in Entra ID does not instantly kill every access token already issued; they can stay valid until they expire (often up to an hour), unless the application supports continuous access evaluation. Plan for that window.

**Contain the whole attack, not just one machine.** If the attacker has domain admin rights, isolating one laptop achieves little. Scope (Chapter 12) tells you which accounts, hosts and cloud identities to contain together, ideally in one coordinated action so the attacker cannot use one foothold to restore another.

## 13.3 Eradication

Eradication removes everything the attacker left: malware, web shells, backdoor accounts, scheduled tasks, services, registry run keys, SSH keys, cloud users and keys, mailbox rules, OAuth app grants and any configuration changes.

**Rebuild or clean?** For anything an attacker controlled with administrator rights, rebuilding from known-good media is far safer than cleaning, because you can never be sure you found every change. Clean only low-value systems with well-understood, limited infections, and verify afterwards.

**Reset credentials in the right order.** Credentials the attacker may have seen must be reset, after their persistence is removed (otherwise they simply capture the new ones):

1. Accounts with known compromise, and their sessions and tokens.
2. Privileged accounts: domain admins, cloud administrators, service accounts with high rights.
3. Service and application secrets they could have read (database passwords, API keys, certificates).
4. If domain controllers were compromised: the **KRBTGT** account, twice with replication time in between (Chapter 3), plus all privileged accounts, because forged Kerberos tickets otherwise stay valid.
5. In the worst cases, every user password.

**Close the way in.** Patch the exploited vulnerability, fix the misconfiguration, remove the exposed service or enforce MFA where it was missing. Without this the attacker can simply return.

## 13.4 Recovery

Recovery returns systems to normal operation, carefully, because attackers frequently try to come back.

- **Restore from clean backups.** Find the last backup from before the first malicious activity (the timeline from Chapter 12 tells you when that was) and confirm it does not contain the attacker's changes.
- **Verify integrity** of restored files and systems before reconnecting them.
- **Restore in priority order**: identity and core infrastructure first, then the services the business needs most.
- **Monitor closely** for weeks after recovery, with detections for every indicator from the incident.
- **Bring systems back gradually**, watching each stage, rather than reconnecting everything at once.

**Worked example: verifying a restored web application.** During an incident involving a web shell, the team restores a web application from backup and wants to know whether the restored copy differs from the release that was deployed. When each release is built, the pipeline records a SHA-256 manifest of its files. This script creates such manifests and checks a directory against one:

```python
#!/usr/bin/env python3
"""verify_restore.py: compare a restored directory with a known-good SHA-256 manifest.

Create a manifest while the system is known to be good (for example after each release):
    python3 verify_restore.py manifest /srv/app > app.manifest
Check a restored or suspect copy against it:
    python3 verify_restore.py check /srv/app app.manifest
"""
import hashlib
import os
import sys


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def walk(root):
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            full = os.path.join(dirpath, name)
            yield os.path.relpath(full, root), sha256(full)


def main():
    mode, root = sys.argv[1], sys.argv[2]
    if mode == "manifest":
        for rel, digest in sorted(walk(root)):
            print(f"{digest}  {rel}")
        return
    expected = {}
    with open(sys.argv[3]) as f:
        for line in f:
            digest, rel = line.rstrip("\n").split("  ", 1)
            expected[rel] = digest
    actual = dict(walk(root))
    changed = sorted(r for r in expected.keys() & actual.keys() if expected[r] != actual[r])
    missing = sorted(expected.keys() - actual.keys())
    added = sorted(actual.keys() - expected.keys())
    for label, items in (("CHANGED", changed), ("MISSING", missing), ("NEW", added)):
        for rel in items:
            print(f"{label:<8}{rel}")
    ok = not (changed or missing or added)
    print(f"\n{len(actual)} files checked: " + ("matches manifest" if ok else
          f"{len(changed)} changed, {len(missing)} missing, {len(added)} new"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
```

The manifest recorded for the release:

```text
b9bc08836f248af99b92de0ed66f8d15b92cf449f27f8c397ee4a6dd005b49de  config/app.ini
024f86572adb7edffa9f7357d030a30fe2f0527b7d1a405e370523b2615499ec  index.php
2708d73bf31c36cdfa1aa466551ed101017280fa546caba4473cfef6e92a93b5  static/site.css
60108bbafe2654656c1a575e04b23948df3e8f3fb08b5af8b9a57bec9b414b0d  upload.php
```

Checking the restored copy:

```text
$ python3 verify_restore.py check restored app.manifest
CHANGED upload.php
MISSING static/site.css
NEW     static/.cache.php

4 files checked: 1 changed, 1 missing, 1 new
```

The backup was taken after the attacker had already modified `upload.php` (appending an `eval` web shell) and planted a hidden file, `static/.cache.php`; it is also missing a stylesheet. This backup is not clean. The team restores from an earlier one, or better, redeploys the release from the build system and restores only the data, not the code. The same check, run regularly on production, is a simple file integrity monitor for web applications (Chapter 2).

## 13.5 Playbook: ransomware

Ransomware is usually the last step of an intrusion that began days or weeks earlier, so treat it as a full compromise, not a malware cleanup.

**Immediate actions (first hours):**

1. Declare a SEV1 incident; engage the incident commander, executives, legal counsel and your insurer (who may require their approved response firm).
2. Contain spread: isolate affected hosts with EDR; if encryption is spreading fast, disconnect affected network segments or the site from the rest of the network and the internet. Disable accounts known to be used by the attacker.
3. **Protect backups**: confirm offline and immutable copies are intact and disconnect backup systems from the compromised network.
4. Preserve evidence: keep affected machines running if possible, collect memory from a sample of them (Chapter 14), save the ransom note and a sample of encrypted files, export relevant logs.
5. Do not delete anything, wipe machines or contact the attackers yet.

**Investigation:** establish initial access (often a VPN or edge-device vulnerability, stolen credentials or phishing), what accounts were used, which data was stolen before encryption (most groups now exfiltrate data and threaten to publish it, so-called *double extortion*), and which systems are affected.

**Decisions:** whether to pay is a business and legal decision taken with executives, counsel, insurers and often law enforcement. Payment does not guarantee working decryption or deletion of stolen data, may fund further crime, and in some cases may be illegal where the group is under sanctions. Check whether a free decryptor exists (the No More Ransom project collects them). Report to law enforcement and, where required, regulators (Chapter 12).

**Recovery:** rebuild identity infrastructure first if domain controllers were compromised (in a clean, isolated environment), reset all credentials including KRBTGT twice, restore from clean backups, harden what let the attacker in, and monitor intensively.

## 13.6 Playbook: business email compromise

In business email compromise (BEC), an attacker gains access to a mailbox (usually by phishing the password or session) and uses it to redirect payments, request gift cards or steal information. Losses come from fraud rather than malware.

1. **Contain the account**: reset the password, revoke sessions and tokens, require MFA re-registration, and check MFA methods for any the attacker added.
2. **Remove persistence**: inbox rules (attackers create rules that hide replies from the victim, often moving messages containing words like "invoice" or "payment" to an obscure folder), mail forwarding to external addresses, delegated mailbox access and malicious OAuth application consents.
3. **Investigate**: sign-in logs (locations, IP addresses, user agents, legacy protocols), mailbox audit logs (which messages the attacker read, sent or deleted) and messages sent to customers or suppliers.
4. **Stop the money**: contact your bank immediately to recall any fraudulent transfers (speed matters: recovery chances drop sharply after a day or two) and warn customers and suppliers who received messages from the compromised account.
5. **Notify**: if the attacker could read personal data in the mailbox, assess notification duties with legal counsel.
6. **Prevent**: phishing-resistant MFA, blocking external forwarding by default, alerts on new inbox rules, and a payment process that verifies bank detail changes by phone using a known number.

## 13.7 Lessons learned

The post-incident review is where an organisation actually gets better. Hold it within two weeks while memories are fresh, for every SEV1 and SEV2 incident and a sample of smaller ones.

Run it **blameless**: the aim is to find why the system (technology, process, training) allowed the incident, not who to punish. People who fear blame hide information, and the next incident goes worse. Ask:

- What happened, in timeline form?
- How was it detected, and how could we have detected it sooner?
- What went well in the response, and what slowed us down?
- Which controls failed or were missing, and why?
- What will we change, who owns each action, and by when?

The output is a short report and a list of **actions with owners and dates** that is tracked to completion. Common actions are new detections, hardening, closing logging gaps, updated playbooks, training and investment cases. Share a sanitised version widely; other teams learn from it too.

## 13.8 Measuring response

Track a few metrics across incidents to see whether you are improving. Dwell time and the times to detect, contain and recover come straight from the incident register if responders record the key timestamps. This script calculates them:

```python
#!/usr/bin/env python3
"""ir_metrics.py: dwell time, time to detect, contain and recover from an incident register."""
import csv
import statistics
import sys
from datetime import datetime


def hours(a, b):
    return (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 3600


def fmt(h):
    return f"{h:6.1f} h" if h < 48 else f"{h / 24:6.1f} d"


def main(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"{'incident':<14}{'sev':<6}{'detect':>9}{'contain':>9}{'recover':>9}  detected by")
    detect, contain, recover = [], [], []
    for r in rows:
        d = hours(r["first_malicious"], r["detected"])
        c = hours(r["detected"], r["contained"])
        v = hours(r["contained"], r["recovered"])
        detect.append(d)
        contain.append(c)
        recover.append(v)
        print(f"{r['id']:<14}{r['severity']:<6}{fmt(d):>9}{fmt(c):>9}{fmt(v):>9}  {r['detected_by']}")
    print(f"\n{'median':<20}{fmt(statistics.median(detect)):>9}{fmt(statistics.median(contain)):>9}"
          f"{fmt(statistics.median(recover)):>9}")
    print(f"{'mean':<20}{fmt(statistics.mean(detect)):>9}{fmt(statistics.mean(contain)):>9}"
          f"{fmt(statistics.mean(recover)):>9}")


if __name__ == "__main__":
    main(sys.argv[1])
```

For a year's register of six incidents:

```text
$ python3 ir_metrics.py incidents.csv
incident      sev      detect  contain  recover  detected by
IR-2026-0102  SEV3      0.5 h    0.4 h    1.9 h  user report
IR-2026-0117  SEV3      0.0 h    0.1 h   20.5 h  EDR alert
IR-2026-0125  SEV2     14.4 d    1.5 h   43.0 h  customer
IR-2026-0131  SEV2      2.5 d    1.5 h    2.3 d  threat hunt
IR-2026-0140  SEV1      1.8 h    1.5 h    2.6 d  SIEM correlation
IR-2026-0147  SEV1      0.5 h    0.4 h    7.0 h  SIEM alert

median                  1.1 h    1.0 h   31.8 h
mean                    2.8 d    0.9 h   31.6 h
```

Read the numbers with care. The median time to detect is about an hour, but the mean is almost three days, pulled up by two incidents: a BEC found by a customer after two weeks and a web shell found by a threat hunt after two and a half days. Those two are the story: neither was caught by an automated detection. Detections for new inbox rules and for web server processes spawning shells would be the most valuable actions. Report medians alongside means, and always look at the outliers.

## Key points

- Decide deliberately between immediate containment and brief observation; contain immediately when data, safety or administrator access is at risk.
- Prefer containment that keeps systems running for evidence collection, and contain the whole attack in one coordinated action.
- Rebuild rather than clean systems an attacker controlled; reset credentials after removing persistence, including KRBTGT twice after domain compromise.
- Restore from backups that predate the intrusion, verify integrity before reconnecting, and monitor closely afterwards.
- Treat ransomware as a full compromise with likely data theft; protect backups first.
- For BEC, remove inbox rules, forwarding and OAuth grants, and call the bank immediately.
- Run blameless reviews with owned, dated actions, and track dwell time and response times, looking hard at outliers.

## Exercises

1. **(E)** Why is powering off a compromised machine usually the wrong first move?
2. **(E)** Why must you remove an attacker's persistence before resetting the passwords they stole?
3. **(M)** Modify `quarantine.nft` so the quarantined host can still reach the internal DNS resolver (10.0.20.53) for name resolution, and explain the risk this adds.
4. **(M)** Extend `verify_restore.py` with an `--ignore` option that takes glob patterns (for example `cache/*` or `*.log`) for files that legitimately change, and test it.
5. **(M)** Add three more incidents to `incidents.csv` and a `root_cause` column, and extend `ir_metrics.py` to print the median time to detect grouped by `detected_by`. What does the grouping tell you about your detection sources?
6. **(H)** Run a tabletop exercise (alone or with colleagues) for the ransomware playbook in Section 13.5, using a scenario where the backup server was also encrypted. Record every decision point, who would make it and what information they would need.
