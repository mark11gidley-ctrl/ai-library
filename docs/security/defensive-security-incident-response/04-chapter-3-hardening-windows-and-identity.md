# Chapter 3. Hardening Windows and Identity


In most organisations, the real perimeter is identity. Attackers who steal one password, token or session can often walk in through the front door, and in a Windows network the prize is Active Directory, which controls every account and computer. This chapter hardens Windows endpoints and then the identity systems behind them: Active Directory, Microsoft Entra ID and the authentication methods people use every day.

Windows Group Policy, registry settings and PowerShell cmdlets in this chapter could not be run on the Linux test machine. Each PowerShell script was checked with the PowerShell 7.7 parser for syntax, and every setting follows Microsoft documentation, but test them on a pilot group of machines before rolling out. The Python review script was run, and its output is shown.

## 3.1 Start from a baseline

As with Linux, do not design your own standard. Use the **Microsoft Security Baselines**, published with the free Security Compliance Toolkit, or the **CIS Benchmarks** for Windows. Both come as Group Policy objects you can import, compare with Policy Analyzer and deploy through Group Policy or Microsoft Intune. Then add the settings below, which go beyond many default baselines and target the techniques attackers use most.

## 3.2 Remove local administrator rights

The single most effective Windows control is making sure normal users are not local administrators. Without admin rights, most malware cannot install drivers, disable security tools, dump credentials from memory or persist in system locations. When someone needs to install software, use a software portal or an elevation tool that grants admin rights for one approved action.

Every Windows machine also has a built-in local Administrator account. If all machines share its password, one compromised laptop gives the attacker every laptop. **Windows LAPS** (Local Administrator Password Solution), built into Windows 10 and 11 and Windows Server 2019 and later since the April 2023 updates, gives each machine a unique, random local admin password, rotates it on a schedule and stores it in Active Directory (encrypted) or Entra ID, readable only by authorised staff. Turn it on everywhere.

## 3.3 Protect credentials in memory

Windows keeps credential material in the memory of the **Local Security Authority Subsystem Service** (`lsass.exe`). Tools such as Mimikatz read it to steal password hashes and Kerberos tickets, then reuse them to move to other machines. Three layers protect it:

| Control | What it does | How to enable |
| --- | --- | --- |
| LSA protection (RunAsPPL) | Runs LSASS as a protected process, so ordinary code, even running as admin, cannot open its memory | Registry `HKLM\SYSTEM\CurrentControlSet\Control\Lsa`, DWORD `RunAsPPL` = 1, or the Group Policy setting; on by default on many new Windows 11 installations |
| Credential Guard | Moves secrets into an isolated, virtualisation-protected process that the normal kernel cannot read | Group Policy *Turn On Virtualization Based Security*; on by default on qualifying Windows 11 Enterprise and Education devices since version 22H2 |
| ASR rule: block credential stealing from LSASS | Microsoft Defender blocks untrusted processes from reading LSASS | Rule ID `9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2` |

Add privileged accounts to the **Protected Users** group in Active Directory. Its members cannot use NTLM, weak Kerberos encryption or cached credentials, which removes several credential-theft paths. Test first: some older services break.

## 3.4 Attack surface reduction and application control

Microsoft Defender's **attack surface reduction (ASR) rules** block behaviours that legitimate software rarely needs but attackers often use. Good first rules to enable:

| Rule | ID |
| --- | --- |
| Block credential stealing from LSASS | `9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2` |
| Block all Office applications from creating child processes | `d4f940ab-401b-4efc-aadc-ad5f3c50688a` |
| Block executable content from email client and webmail | `be9ba2d9-53ea-4cdc-84e5-9b1eeee46550` |
| Block abuse of exploited vulnerable signed drivers | `56a863a9-875e-4185-98a7-b882c64b5ce5` |

Turn each on in **audit mode** first, watch the events for a few weeks to find legitimate software that would break, add exclusions, then switch to block mode:

```powershell
# Audit mode first (action AuditMode), later Enabled (block). Not run here.
Add-MpPreference -AttackSurfaceReductionRules_Ids d4f940ab-401b-4efc-aadc-ad5f3c50688a `
                 -AttackSurfaceReductionRules_Actions AuditMode
```

**Application control** goes further: only approved programs may run at all. **App Control for Business** (formerly Windows Defender Application Control, WDAC) is the modern option and **AppLocker** the older one. Allowlisting is the strongest endpoint control there is, but it needs careful rollout. Start with servers and kiosks, which run few programs, before general desktops.

## 3.5 Network protocol hardening

Several old Windows protocols let an attacker on the local network capture or relay credentials. Turn them off or lock them down:

- **LLMNR and NetBIOS name service.** When DNS fails, Windows asks the local network who owns a name, and any machine can answer. Attackers answer every request and collect password hashes. Disable LLMNR with the Group Policy *Turn off multicast name resolution* and NetBIOS over TCP/IP in DHCP options or adapter settings.
- **SMB.** Remove SMBv1 completely. Require SMB signing, which stops relay attacks; Windows 11 version 24H2 and Windows Server 2025 require it by default. Block SMB (TCP 445) between workstations with the host firewall; laptops rarely need to share files with each other.
- **NTLM.** Kerberos is far stronger. Audit NTLM use (Group Policy *Network security: Restrict NTLM: Audit NTLM authentication in this domain*), move the systems that still need it to Kerberos, and restrict NTLM step by step. Microsoft has announced that NTLM is deprecated.
- **WPAD and IPv6 router advertisements** can be abused in similar ways. If you do not use WPAD, disable automatic proxy discovery; if you do not use IPv6 internally, either manage it properly or block rogue router advertisements on switches.

## 3.6 PowerShell

PowerShell is a powerful admin tool and so a favourite of attackers. Do not try to block it; administrators need it. Instead make it visible and limit what untrusted users can do with it:

- Turn on **script block logging** (event ID 4104 in `Microsoft-Windows-PowerShell/Operational`), which records the code PowerShell actually runs, even after an attacker's obfuscation is decoded. Chapter 5 covers collecting it.
- Turn on **module logging** and, for servers, **transcription** to a protected share.
- Remove **PowerShell 2.0**, which has no logging and lets attackers dodge everything above: `Disable-WindowsOptionalFeature -Online -FeatureName MicrosoftWindowsPowerShellV2Root`.
- With application control enforced, PowerShell runs untrusted scripts in **Constrained Language Mode**, which blocks most offensive techniques.

## 3.7 Disk encryption and updates

Turn on **BitLocker** with TPM protection on every laptop, and store recovery keys in Active Directory or Entra ID. Manage updates with Windows Update for Business, Intune or WSUS, and track compliance. Chapter 9 covers prioritising patches.

## 3.8 Checking an endpoint

This read-only script reports the settings from this chapter on one machine. It was checked for syntax with the PowerShell parser but not run, because the test machine was Linux. Run it from an elevated session on a test machine:

```powershell
# Test-EndpointBaseline.ps1: report key hardening settings on a Windows 10/11 host.
# Run in an elevated PowerShell session. Read-only: it changes nothing.
#Requires -RunAsAdministrator

function Get-RegValue($Path, $Name) {
    (Get-ItemProperty -Path $Path -Name $Name -ErrorAction SilentlyContinue).$Name
}

$results = [System.Collections.Generic.List[object]]::new()
function Add-Check($Name, $Pass, $Detail) {
    $results.Add([pscustomobject]@{ Check = $Name; Result = if ($Pass) { 'PASS' } else { 'FAIL' }; Detail = $Detail })
}

# 1. Local Administrators should hold only the built-in account and an admin group
$admins = Get-LocalGroupMember -SID 'S-1-5-32-544' | Select-Object -ExpandProperty Name
Add-Check 'Local Administrators membership' ($admins.Count -le 2) ($admins -join ', ')

# 2. LSA protection (RunAsPPL) stops untrusted code reading LSASS memory
$ppl = Get-RegValue 'HKLM:\SYSTEM\CurrentControlSet\Control\Lsa' 'RunAsPPL'
Add-Check 'LSA protection (RunAsPPL)' ($ppl -in 1, 2) "RunAsPPL=$ppl"

# 3. Credential Guard running (Win32_DeviceGuard reports 1 in SecurityServicesRunning)
$dg = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard
Add-Check 'Credential Guard running' ($dg.SecurityServicesRunning -contains 1) "Services=$($dg.SecurityServicesRunning -join ',')"

# 4. LLMNR disabled by policy
$llmnr = Get-RegValue 'HKLM:\SOFTWARE\Policies\Microsoft\Windows NT\DNSClient' 'EnableMulticast'
Add-Check 'LLMNR disabled' ($llmnr -eq 0) "EnableMulticast=$llmnr"

# 5. SMBv1 server disabled
$smb = Get-SmbServerConfiguration
Add-Check 'SMBv1 server disabled' (-not $smb.EnableSMB1Protocol) "EnableSMB1Protocol=$($smb.EnableSMB1Protocol)"
Add-Check 'SMB server signing required' ($smb.RequireSecuritySignature) "RequireSecuritySignature=$($smb.RequireSecuritySignature)"

# 6. PowerShell script block logging
$sbl = Get-RegValue 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging' 'EnableScriptBlockLogging'
Add-Check 'PowerShell script block logging' ($sbl -eq 1) "EnableScriptBlockLogging=$sbl"

# 7. Attack surface reduction: LSASS credential theft rule in block mode (action 1)
$mp = Get-MpPreference
$lsassRule = '9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2'
$idx = [array]::IndexOf(@($mp.AttackSurfaceReductionRules_Ids), $lsassRule)
$action = if ($idx -ge 0) { @($mp.AttackSurfaceReductionRules_Actions)[$idx] } else { 'not set' }
Add-Check 'ASR: block credential theft from LSASS' ($action -eq 1) "Action=$action"

# 8. BitLocker on the system drive
$bl = Get-BitLockerVolume -MountPoint $env:SystemDrive
Add-Check 'BitLocker on system drive' ($bl.ProtectionStatus -eq 'On') "ProtectionStatus=$($bl.ProtectionStatus)"

$results | Format-Table -AutoSize
if ($results.Result -contains 'FAIL') { exit 1 }
```

At scale you would not run a script on each machine. Intune compliance policies, Defender for Endpoint's security recommendations and Group Policy reporting do the same job across the fleet. Small scripts like this are still useful for spot checks and incident triage.

## 3.9 Active Directory: protect the crown jewels

Active Directory (AD) holds the keys to every Windows system. Most serious intrusions in Windows networks end with the attacker becoming a **Domain Admin**, at which point they own everything. Defending AD comes down to a few ideas.

**Tier your administration.** Separate admin accounts by what they control. The systems that control identity (domain controllers, AD itself, the PKI, Entra Connect, the backup system for domain controllers) are **Tier 0**, called the *control plane* in Microsoft's Enterprise Access Model. Tier 0 accounts must only ever log on to Tier 0 systems. If a Domain Admin signs in to an ordinary workstation, their credentials are left on that machine for an attacker to steal. Microsoft's model formalises this as control, management and data/workload planes, with a matching *user access* path; the principle is the same.

**Use separate admin accounts.** Each administrator has a normal account for email and browsing and a separate admin account (for example `adm.jsmith`) used only for admin work, ideally from a **privileged access workstation** (PAW), a locked-down machine used for nothing else.

**Keep privileged groups tiny.** Domain Admins, Enterprise Admins and Schema Admins should be nearly empty. Use just-in-time elevation where possible, so accounts hold privilege for hours, not years.

**Fix service accounts.** Service accounts often have old, never-changing passwords and too many rights. Any account with a **service principal name** (SPN) can be targeted by *Kerberoasting*: any domain user can request a ticket encrypted with that account's password hash and crack it offline. Use **group managed service accounts** (gMSAs), whose 120-character passwords Windows rotates automatically, and make sure any remaining service account has a long random password and only the rights it needs.

**Turn on Kerberos pre-authentication everywhere.** Accounts with "Do not require Kerberos preauthentication" set can be attacked offline (*AS-REP roasting*). There is almost never a reason for it.

**Reset the KRBTGT account password** periodically and after any suspected domain compromise. KRBTGT signs every Kerberos ticket; an attacker who has its hash can forge tickets for any account (a *golden ticket*). Reset it twice, with time for replication in between, because AD keeps the previous password valid.

**Audit with defender tools.** PingCastle produces a free AD health and risk report. BloodHound, also used by attackers, maps the paths from ordinary users to Domain Admin through group memberships, sessions and permissions; defenders use it to find and cut those paths first.

## 3.10 Worked example: reviewing AD accounts

Exporting account data and reviewing it offline is a quick way to find risky accounts. This PowerShell exports the fields we need (checked with the parser, not run here):

```powershell
# Export-ADUsers.ps1: export account data for offline review (needs the ActiveDirectory module).
Import-Module ActiveDirectory
$props = 'LastLogonDate','PasswordNeverExpires','PasswordLastSet','adminCount',
         'servicePrincipalName','DoesNotRequirePreAuth','MemberOf'
Get-ADUser -Filter * -Properties $props |
    Select-Object SamAccountName, Enabled,
        @{n='LastLogonDate';   e={ if ($_.LastLogonDate)   { $_.LastLogonDate.ToString('s') } }},
        @{n='PasswordLastSet'; e={ if ($_.PasswordLastSet) { $_.PasswordLastSet.ToString('s') } }},
        PasswordNeverExpires, adminCount, DoesNotRequirePreAuth,
        @{n='SPNs';   e={ $_.servicePrincipalName -join ';' }},
        @{n='Groups'; e={ ($_.MemberOf | ForEach-Object { ($_ -split ',')[0] -replace '^CN=' }) -join ';' }} |
    Export-Csv -Path .\ad_users.csv -NoTypeInformation -Encoding UTF8
```

The Python script below reads the export and flags stale accounts, roastable accounts and weak practice around privileged accounts. It runs anywhere, so the review can happen away from the domain:

```python
#!/usr/bin/env python3
"""ad_account_review.py: flag risky Active Directory accounts from a CSV export.

Usage: python3 ad_account_review.py ad_users.csv [--as-of 2026-12-23]
"""
import argparse
import csv
from datetime import datetime, timedelta

PRIVILEGED_GROUPS = {"Domain Admins", "Enterprise Admins", "Schema Admins",
                     "Administrators", "Account Operators", "Backup Operators",
                     "Server Operators", "Print Operators"}
STALE_DAYS = 90
OLD_PASSWORD_DAYS = 365


def parse_time(value):
    return datetime.fromisoformat(value) if value else None


def review(row, as_of):
    findings = []
    if row["Enabled"] != "True":
        return findings                      # disabled accounts: review separately
    groups = set(filter(None, row["Groups"].split(";")))
    privileged = bool(groups & PRIVILEGED_GROUPS) or row["adminCount"] == "1"
    last_logon = parse_time(row["LastLogonDate"])
    pwd_set = parse_time(row["PasswordLastSet"])

    if last_logon is None or as_of - last_logon > timedelta(days=STALE_DAYS):
        findings.append(("MEDIUM", f"stale: no logon in {STALE_DAYS}+ days"))
    if row["DoesNotRequirePreAuth"] == "True":
        findings.append(("HIGH", "Kerberos pre-auth disabled (AS-REP roastable)"))
    if row["SPNs"]:
        level = "HIGH" if privileged else "MEDIUM"
        findings.append((level, "has SPN (Kerberoastable)" + (" and is privileged" if privileged else "")))
    if privileged and row["PasswordNeverExpires"] == "True":
        findings.append(("HIGH", "privileged account with non-expiring password"))
    if privileged and pwd_set and as_of - pwd_set > timedelta(days=OLD_PASSWORD_DAYS):
        findings.append(("HIGH", f"privileged password older than {OLD_PASSWORD_DAYS} days"))
    if privileged and not row["SamAccountName"].startswith(("adm.", "Administrator")):
        findings.append(("MEDIUM", "privileged but not a dedicated admin account"))
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_file")
    ap.add_argument("--as-of", default=datetime.now().strftime("%Y-%m-%d"))
    args = ap.parse_args()
    as_of = datetime.fromisoformat(args.as_of)

    order = {"HIGH": 0, "MEDIUM": 1}
    rows = []
    with open(args.csv_file, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            for level, text in review(row, as_of):
                rows.append((order[level], row["SamAccountName"], level, text))
    for _, user, level, text in sorted(rows):
        print(f"{level:<7}{user:<15}{text}")
    print(f"\n{len(rows)} finding(s)")


if __name__ == "__main__":
    main()
```

We ran it against a small sample export of eight accounts:

```text
$ python3 ad_account_review.py ad_users.csv --as-of 2026-12-23
HIGH   Administrator  privileged account with non-expiring password
HIGH   Administrator  privileged password older than 365 days
HIGH   svc_backup     privileged account with non-expiring password
HIGH   svc_backup     privileged password older than 365 days
HIGH   svc_sql        has SPN (Kerberoastable) and is privileged
HIGH   svc_sql        privileged account with non-expiring password
HIGH   svc_sql        privileged password older than 365 days
HIGH   test.user      Kerberos pre-auth disabled (AS-REP roastable)
MEDIUM b.lee          stale: no logon in 90+ days
MEDIUM svc_backup     privileged but not a dedicated admin account
MEDIUM svc_sql        privileged but not a dedicated admin account
MEDIUM test.user      stale: no logon in 90+ days

12 finding(s)
```

Reading the results like an analyst:

- `svc_sql` is the worst finding: a Domain Admin with an SPN and a password from 2018. Any domain user could request its ticket and crack the password offline, and the result would be full domain control. Fix it first: replace it with a gMSA, or remove it from Domain Admins and give it a long random password.
- `svc_backup` is in Backup Operators, which can read every file on a domain controller, including the AD database. Treat it as Tier 0.
- `test.user` is a forgotten test account with pre-authentication disabled. Disable it today.
- The built-in `Administrator` account's 2019 password should be rotated and the account kept for emergencies only.

Two caveats. `LastLogonDate` comes from the `lastLogonTimestamp` attribute, which replicates only about every 9 to 14 days, so treat "stale" as approximate. And `adminCount = 1` stays set after someone leaves an admin group, so it can flag former admins; that is still worth reviewing.

## 3.11 Authentication: passwords and MFA

**Passwords.** NIST SP 800-63B (Revision 4, 2025) reflects what decades of research show: length beats complexity. Require long passwords (at least 15 characters where a password is the only factor), check new passwords against lists of breached and common passwords, do not force periodic changes without evidence of compromise, and do not impose composition rules such as "one symbol". Encourage a password manager. In AD, use fine-grained password policies to require longer passwords for admin accounts, and Microsoft Entra Password Protection to block common and banned passwords.

**MFA.** Multi-factor authentication stops most attacks that use stolen passwords, but not all MFA is equal:

| Method | Phishing resistant? | Notes |
| --- | --- | --- |
| SMS or voice codes | No | Vulnerable to SIM swapping and phishing; better than nothing |
| Authenticator app codes (TOTP) | No | A phishing site can relay the code in real time |
| Push approval | No | Vulnerable to *MFA fatigue* (repeated prompts until the user taps Approve); require number matching |
| FIDO2 security keys and passkeys | Yes | The key checks the website's identity, so a fake site gets nothing usable |
| Windows Hello for Business, smart cards | Yes | Bound to the device and the real sign-in service |

Use phishing-resistant methods for administrators first, then everyone. Attackers have moved to **adversary-in-the-middle** phishing kits that proxy the real sign-in page and steal the session cookie after MFA succeeds; only phishing-resistant methods stop those.

## 3.12 Cloud identity: Microsoft Entra ID

Most organisations now run a hybrid of on-premises AD and a cloud identity provider such as **Microsoft Entra ID** (formerly Azure AD), Okta or Google. The same principles apply, with cloud-specific controls:

- **Conditional Access** policies decide each sign-in based on user, device, location, application and risk. Core policies: require MFA for all users; require phishing-resistant MFA for admins; block legacy authentication protocols, which cannot do MFA; require a compliant device for sensitive applications.
- **Privileged Identity Management** (PIM) makes admin roles *eligible* rather than permanent. Administrators activate a role for a few hours, with MFA and a reason, and every activation is logged.
- **Break-glass accounts.** Keep two emergency Global Administrator accounts that are excluded from Conditional Access, have long random passwords and FIDO2 keys stored in a safe, and raise an alert whenever they sign in.
- **Entra Connect** synchronises on-premises AD to Entra ID. The server running it is Tier 0: whoever controls it can control both directories.
- **Application consent.** Attackers trick users into granting a malicious app access to their mailbox. Restrict user consent to verified publishers and low-risk permissions, and review existing app grants.

## Key points

- Remove local admin rights and use Windows LAPS for unique local admin passwords.
- Protect LSASS with LSA protection, Credential Guard and the ASR rule, and put admins in Protected Users.
- Roll out ASR rules and application control in audit mode first, then enforce.
- Disable LLMNR, NetBIOS name service and SMBv1, require SMB signing and reduce NTLM.
- Tier your administration: Tier 0 credentials never touch lower-tier machines. Use separate admin accounts and PAWs.
- Fix service accounts (gMSAs, no privileged SPNs) and turn on Kerberos pre-authentication everywhere.
- Long passwords checked against breach lists, plus phishing-resistant MFA, stop most identity attacks.

## Exercises

1. **(E)** Why is a shared local Administrator password across all laptops dangerous, and what built-in feature fixes it?
2. **(E)** Put these MFA methods in order from weakest to strongest against phishing: push approval with number matching, SMS code, FIDO2 security key, authenticator app code.
3. **(M)** A Domain Admin regularly logs on to their everyday laptop to fix printer problems. Explain the risk using the tier model, and propose a better arrangement.
4. **(M)** Extend `ad_account_review.py` to flag enabled accounts whose `PasswordLastSet` is empty, which can mean the account was created with no password ever set. Add a sample row and show the output.
5. **(M)** Write the steps to roll out the ASR rule "Block all Office applications from creating child processes" to 2,000 workstations with minimal disruption.
6. **(H)** Design a Conditional Access policy set for a 500-person company that uses Entra ID, with at least five policies. For each, give users, conditions, controls and the attack it stops.
