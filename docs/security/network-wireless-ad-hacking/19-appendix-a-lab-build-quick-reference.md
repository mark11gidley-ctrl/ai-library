# Appendix A: Lab build quick reference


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
