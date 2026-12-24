# Chapter 4: Discovery and scanning


An attacker who lands on a network knows almost nothing: an address, a subnet, maybe a gateway. The first job is to turn that into a map — which hosts are alive, and which doors are open on each. This is reconnaissance, and done badly it is also the loudest thing you will do, so this chapter is as much about *how to be seen less* (and how a defender spots you anyway) as about the scans themselves.

## 4.1 Passive before active

Before you send a single probe, listen. A machine on a network overhears broadcast and multicast traffic that gives away neighbours for free: ARP announcements, DHCP requests, Windows browser and name-resolution chatter, mDNS. Passive discovery sends nothing, so it cannot be detected by looking for scans, and on a busy network it quietly reveals much of the host list.

```
kali> sudo tcpdump -i eth0 -n 'arp or port 67 or udp port 5353'
```

**not run** (no `tcpdump` in the writing sandbox). On the lab you will watch ARP "who-has" and DHCP requests roll past and learn live addresses without probing. For a defender this is the uncomfortable half: pure listening leaves no trace in the places you usually look.

## 4.2 Host discovery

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

## 4.3 Port scanning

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

## 4.4 Service and version detection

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

## 4.5 The Nmap Scripting Engine

Nmap ships with hundreds of **NSE** scripts that do focused enumeration. A few you will reach for constantly:

```
kali> nmap -p 445 --script smb-os-discovery,smb2-security-mode 10.10.0.10
kali> nmap -p 389 --script ldap-rootdse 10.10.0.10
kali> nmap -p 53 --script dns-srv-enum --script-args dns-srv-enum.domain=lab.local 10.10.0.10
```

**not run.** `smb-os-discovery` names the OS and domain over SMB; `ldap-rootdse` dumps the directory's root attributes (naming contexts, the DC's own name); `dns-srv-enum` asks DNS where the domain's services live. These turn a port list into an org chart.

## 4.6 Scan loudly or quietly, and the trade

Nmap's `-T0` to `-T5` set timing from paranoid-slow to insane-fast. Slower scans spread probes out to stay under rate-based detection; faster scans finish before anyone looks but light up every counter. There is no "stealthy" scan against a competent defender — there is only slower. The honest framing, and the one this book keeps, is that scanning is inherently detectable and the question is whether anyone is watching, not whether you can be invisible. We do not teach evasion of a specific IDS, because that is tradecraft for staying hidden on networks you should not be on; we teach what the scan is and how the defender catches it.

## Detect and defend

**Detect.** A port scan is one source touching many ports or many hosts in a short window — a shape that stands out sharply in flow logs and that every IDS/IPS (Snort, Suricata, Zeek) and modern firewall flags. On Windows, Event ID 5156 (Windows Filtering Platform allowed a connection) in bulk from one source is a tell. ARP-based discovery is quieter but shows as one MAC asking "who-has" for the whole subnet, which Zeek and arpwatch catch.

**Defend.** You cannot stop reconnaissance entirely on a flat network, so you shrink what it finds and make it loud. Segment the network with VLANs and firewalls so a foothold sees only its own segment (Chapter 7 shows why this matters so much). Put an IDS where it can see east-west traffic, not just the perimeter. Disable unused services so there is less to find. And deploy a few honeypot hosts or ports — nothing legitimate ever connects to them, so a single probe is a high-confidence alarm.

## Exercises

1. From Kali, run `nmap -sn` across your lab subnet and list the live hosts. Identify each by its role from Section 2.3.
2. SYN-scan `dc01` and `target01`. Which open ports let you tell the domain controller from the Linux target at a glance?
3. Run `smb-os-discovery` against `files01` and record the OS and domain it reports.
4. Watch one of your own scans with `tcpdump` on the target while it runs. How many packets does a top-1000 SYN scan send, roughly, and why is that easy to flag?

## Solutions

1. You should see five hosts (`dc01`, `ws01`, `files01`, `target01`, `kali`). If a Windows host is missing, its firewall may be dropping the discovery probe — on a local segment nmap's ARP discovery still finds it, so a missing Windows host usually means it is powered off or on the wrong network.
2. The DC shows the Kerberos/LDAP/global-catalog cluster (88, 389, 445, 3268); the Linux target shows a different mix (often 22 for SSH, 139/445 if Samba is installed, plus whatever vulnerable services you set up). The 88+3268 pair is the unambiguous DC signature.
3. Expect something like "Windows Server 2022 Standard", domain `LAB`, and the FQDN `files01.lab.local`. This one script often hands you the domain name and host naming convention for free.
4. A top-1000 SYN scan sends on the order of 1000+ packets to a single host in a second or two — one `SYN` per port. That burst of connection attempts from one source to a thousand ports is exactly the pattern IDS rules and flow analytics are tuned to catch; it looks nothing like normal traffic.
