# Chapter 5: Service enumeration


Scanning tells you a port is open. Enumeration asks the service behind it to tell you about itself — users, shares, versions, configuration — and services are astonishingly chatty. On most networks, enumeration, not exploitation, is what wins, because so many services hand out information to anyone who asks. This chapter walks the services you meet most, and builds a small enumeration tool of your own so you understand what the big ones are doing.

## 5.1 The banner is the first sentence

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

## 5.2 SMB: the Windows goldmine (445)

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

## 5.3 LDAP: querying the directory (389)

In a domain, LDAP lets you read Active Directory's database. Anonymous binds are usually disabled on modern DCs, but even then the **RootDSE** is readable and names the directory. With any valid domain credential — even the lowest-privileged user — LDAP will enumerate every user, group, computer and much of the configuration. That is by design, and it is why a single weak password is so dangerous in AD. We spend Chapter 12 here.

```
kali> nmap -p389 --script ldap-rootdse 10.10.0.10
kali> ldapsearch -x -H ldap://10.10.0.10 -b '' -s base    # RootDSE, anonymous
```

**not run.**

## 5.4 SNMP: the forgotten informant (161/UDP)

Simple Network Management Protocol runs on routers, printers, switches and servers, and version 1/2c "authenticates" with a plaintext **community string** that is very often left as the default `public` (read) or `private` (write). With it, SNMP will read out interfaces, routes, running processes, installed software, and on Windows even local users.

```
kali> snmpwalk -v2c -c public 10.10.0.40
kali> onesixtyone 10.10.0.0/24 public          # find hosts answering 'public'
```

**not run.** SNMP is a quiet favourite precisely because people forget it is running.

## 5.5 Other services you will meet

- **NFS (2049):** `showmount -e 10.10.0.40` lists exported shares; misconfigured exports let anyone mount them.
- **DNS (53):** try a zone transfer with `dig axfr lab.local @10.10.0.10` — misconfigured DNS servers hand over the whole zone, which is the entire internal map.
- **SMTP (25):** `VRFY` and `RCPT TO` can confirm whether usernames exist.
- **RDP (3389) / SSH (22):** rarely enumerable beyond version, but prime targets for credential attacks once you have a user list.
- **Web (80/443):** vast topic owned by the companion web book; here, note the server banner and move on.

## 5.6 A small enumeration sweep of your own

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

## 5.7 Detect and defend

**Detect.** Enumeration looks like unusual access to information services: anonymous or null SMB sessions (Windows Event ID 4624 with an anonymous logon, or SMB tree-connect logs), LDAP queries from unexpected hosts, SNMP reads from a non-management station, and failed `VRFY`/zone-transfer attempts. A sudden read of *all* users over LDAP from a workstation is especially telling.

**Defend.** Turn off what you do not need and lock down what you do. Disable SMBv1 entirely and require SMB signing (this alone kills the relay attack of Chapter 14). Disable anonymous/null SMB and LDAP binds. Replace SNMP v1/v2c with v3 (which has real authentication) or at least change community strings and restrict SNMP to management hosts. Restrict DNS zone transfers to known secondaries. Trim service banners where you can. And log and alert on the information-gathering patterns above, because enumeration is the step between a foothold and real damage — catching it is catching the attacker early.

## Exercises

1. Use the banner grabber in Section 5.1 against `target01`'s SSH and any other text services you set up. Record the versions.
2. Run a `netexec smb` sweep of the lab. Which host has `signing:False`? Note it — you will relay to it in Chapter 14.
3. If you enabled SNMP with the `public` string on `target01`, `snmpwalk` it and find the list of running processes. Then change the community string and confirm the walk fails.
4. Run the Section 5.6 sweeper against your lab subnet, then look at the scan from the target with `tcpdump`. Compare its output to a real `nmap -sT` of the same host.

## Solutions

1. SSH banners reveal the OpenSSH version and often the distribution patch level (as in the run output in 5.1). That version is enough to look up whether the host is missing security updates.
2. In the sample network it is `files01`. On a real engagement, every `signing:False` SMB server is a relay target and belongs on your findings list regardless of whether you exploit it.
3. `snmpwalk -v2c -c public 10.10.0.40` with a readable string returns a long tree including `hrSWRunName` (process names) and interface and route tables. After changing the string, the same command hangs and times out, because the device no longer answers that community — the "authentication", such as it is, is just that string.
4. Your sweeper and `nmap -sT` produce near-identical traffic: a full TCP handshake per port, then a close. That is the point — the big tools are faster and smarter about retries and service matching, but the fundamental footprint is the same, which is why both are equally visible to a watching defender.
