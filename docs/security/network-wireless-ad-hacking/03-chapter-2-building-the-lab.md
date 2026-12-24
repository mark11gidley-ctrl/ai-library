# Chapter 2: Building the lab


You cannot learn to attack networks by reading. You learn by doing it to machines you are allowed to break. This chapter builds that place: a self-contained lab on your own computer, with an attacker machine, some Linux targets, and a small Windows Active Directory domain. Everything in Parts II and IV runs here. Build it once and you will use it for years.

## 2.1 Why a lab, and what "isolated" means

Two reasons to build a lab rather than practise on the internet. The obvious one is legality: the lab is yours, so it is in scope. The subtler one is that a lab lets you see both sides. You can run an attack and immediately open the target's logs to see what it looked like to a defender. That feedback loop is what turns commands you copied into understanding you own.

Isolation is the safety rule that makes a lab a lab. Your vulnerable machines must not be reachable from the internet, and ideally cannot reach *out* to the internet except when you deliberately allow it (to download updates or tools). A deliberately broken Windows domain on a network that can talk to the world is not a lab; it is a liability that will be found and abused. We will use a **host-only** or **internal** virtual network for the lab, which the hypervisor keeps walled off from your real network.

## 2.2 The hypervisor

A hypervisor runs virtual machines (VMs): whole computers in software. Any of the common ones works.

- **VirtualBox** (free, cross-platform) is the easiest start and is used for the examples here.
- **VMware Workstation / Fusion** (now free for personal use) is slightly slicker and widely used in training.
- **Proxmox VE** (free) is a bare-metal hypervisor for a spare physical machine, and is the nicest option if you have one.
- On Apple Silicon Macs, UTM or VMware Fusion run ARM VMs; note that some tools and Windows evaluation images assume x86-64, so an x86 host or Proxmox box is the smoothest path for the AD work.

You need RAM more than anything. A domain controller, one Windows client and a Kali box want roughly 2 GB, 2 GB and 2–4 GB respectively, so 16 GB of host RAM is comfortable and 8 GB is the tight minimum if you run machines one or two at a time.

## 2.3 The virtual network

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

## 2.4 The attacker machine

Download **Kali Linux** (kali.org) as a prebuilt VirtualBox/VMware image, or Parrot OS if you prefer. These ship with the offensive tooling already installed: `nmap`, `aircrack-ng`, `hashcat`, `responder`, the Impacket suite, `bloodhound`, `netexec` and hundreds more. Using a prebuilt image saves you a day of dependency wrangling.

A few first-run housekeeping steps on Kali:

```
kali> sudo apt update && sudo apt full-upgrade -y
kali> ip addr                      # confirm you are on 10.10.0.50 on lab-net
kali> nmap --version               # confirm tooling is present
```

**not run** here — the sandbox this book was written in is not Kali — but these are the exact commands you will run, and `nmap --version` should report version 7.9x as of late 2026.

## 2.5 The Windows domain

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

## 2.6 The vulnerable Linux target

For the network chapters you want a Linux host running old, talkative services. Two easy routes:

- **Metasploitable 2/3** — a purpose-built vulnerable Linux VM. Put it on `lab-net` as `target01`.
- A plain Ubuntu server where you deliberately install and misconfigure services (an open Samba share, an old `vsftpd`, SNMP with the `public` community string). Building it yourself teaches more.

Whatever you use, it lives only on `lab-net`.

## 2.7 Snapshots: your undo button

The single most useful lab habit is **snapshots**. Before an attack that changes a machine — dropping a payload, poisoning a cache, cracking and changing a password — take a snapshot of the target. When you are done, roll back. You get a clean machine in seconds and you can repeat the attack as many times as you like. Snapshot every VM in its clean, freshly-configured state and label it "baseline", so you can always return there.

## 2.8 A word on practice platforms

When you want targets beyond your own lab, use platforms built and licensed for it: **Hack The Box**, **TryHackMe**, **PortSwigger Web Security Academy** (for the web side, covered in the companion book), and **VulnHub** images you run in your own lab. Their terms are your authorisation, and like a bug-bounty policy they have limits — you attack the provided targets, not the platform's own infrastructure or other users. They are excellent for breadth once the fundamentals in this book are solid.

## Exercises

1. Build the lab network and stand up at least `kali` and one Linux target on an isolated `lab-net`. Confirm from Kali that you can reach the target and that you *cannot* reach your real home router.
2. Take a "baseline" snapshot of every VM in its clean state.
3. Promote `dc01` to a domain controller for `lab.local` and join `ws01` to it. Log into `ws01` as the domain user `bob`.
4. Explain why the lab's resting state should have no route to the internet, and describe the safe way to let a VM download updates.

## Solutions

1. From Kali, `ping 10.10.0.40` (the target) should succeed; `ping` of your real router's address (often 192.168.x.1) should fail or be unreachable, proving isolation. If you can reach the home router, your VMs are bridged to the real LAN — fix the adapter to host-only/internal before going further.
2. There is nothing to show here except the discipline of doing it. The first time an attack bricks a VM, the baseline snapshot turns an afternoon of rebuilding into a ten-second rollback.
3. Success looks like `ws01` showing "lab.local" as its domain and `bob` being able to log in with domain credentials. If the join fails, the usual causes are `ws01` not using `dc01` as its DNS server, or a time skew between them (Kerberos is fussy about clocks — see Chapter 11).
4. A deliberately vulnerable network exposed to the internet will be found by automated scanners within minutes and can be used to attack others, making you both a victim and, potentially, a source of harm. The safe pattern is to attach a temporary NAT adapter, patch or download, then detach it, returning the lab to its isolated resting state.
