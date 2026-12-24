# Chapter 5. Logging and Telemetry


You cannot detect what you do not record, and you cannot investigate what you did not keep. Logging is the foundation of every later part of this book: detection rules run on logs, threat hunts search logs, and incident responders rebuild timelines from logs. This chapter covers what to collect, how to collect it reliably, and how to keep it useful.

## 5.1 What good telemetry looks like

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

## 5.2 Time: get it right first

An investigation lines up events from many systems. If clocks disagree by even a few minutes, the timeline becomes wrong or impossible to build. Every system must synchronise time with internal NTP servers, which in turn use reliable external sources:

```text
# /etc/chrony/chrony.conf (excerpt): every host syncs to two internal time servers
server ntp1.corp.example iburst
server ntp2.corp.example iburst
makestep 1.0 3
rtcsync
```

`chronyd -p -f file` prints a parsed configuration as a quick check. Store and display timestamps in **UTC** with an explicit offset (`2026-12-22T14:11:30+00:00`), and convert to local time only when presenting to people. Windows domain members take time from domain controllers automatically; make sure the domain controller holding the PDC emulator role syncs to a reliable source.

## 5.3 Windows logging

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

## 5.4 Sysmon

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

## 5.5 Linux logging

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

## 5.6 Normalising logs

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

## 5.7 Worked example: reading SSH authentication logs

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

## 5.8 Retention, storage and protection

Keep logs long enough to investigate. Attackers often go unnoticed for weeks; reports on intrusions regularly find median dwell times of one to several weeks, with a long tail of months. A common pattern is:

| Tier | Period | Storage | Use |
| --- | --- | --- | --- |
| Hot | 30 to 90 days | SIEM, fully indexed | Detection, triage, most investigations |
| Warm | 90 days to 1 year | Cheaper searchable storage | Hunting, longer investigations |
| Cold | 1 year or more | Compressed object storage, possibly immutable | Legal, regulatory and late-discovered incidents |

Check regulatory requirements too: PCI DSS requires at least a year of audit logs with three months immediately available, and many sector rules and national laws set their own periods.

Protect logs from tampering. Send them off the host quickly, restrict who can delete them in the SIEM, keep cold copies on immutable storage, and alert on attempts to stop logging (Windows event 1102 and 104, auditd configuration changes, a host going silent).

Estimate volume before you buy. A rough rule: a Windows workstation with Sysmon and a sensible configuration produces tens of megabytes of events a day; a busy domain controller or firewall produces gigabytes. Multiply by host count and retention, and remember that most SIEMs charge by volume ingested.

## 5.9 Watching the watchers

The most common logging failure is silence: an agent crashes, a certificate expires or someone changes a firewall rule, and a source stops sending without anyone noticing. Build a **log source health** check into your SIEM: for each important source, alert if it has sent nothing for longer than normal (an hour for a domain controller, a day for a quiet server). Review the list of sources against your asset inventory each quarter to find systems that were never onboarded.

## Key points

- Prioritise identity, endpoint process, cloud audit, DNS, proxy and email logs.
- Synchronise every clock and store timestamps in UTC with an offset.
- Turn on Windows advanced auditing with command lines, PowerShell script block logging and Sysmon.
- Forward logs off the host immediately, encrypted and buffered to disk.
- Normalise events to a common schema so searches and rules work across sources.
- Keep logs long enough to catch slow intrusions, protect them from tampering and alert when a source goes silent.

## Exercises

1. **(E)** Which Windows event ID records a new process, and what must you enable to see its command line?
2. **(E)** What logon type in event 4624 indicates an RDP session, and why is that interesting on a domain controller?
3. **(M)** Extend `auth_to_json.py` to parse `Invalid user <name> from <ip> port <port>` lines and `Disconnected from authenticating user <name> <ip> port <port> [preauth]` lines, with suitable `event.action` values. Test it with sample lines.
4. **(M)** Your SIEM ingests 2,000 workstations at 40 MB a day each, 20 servers at 500 MB a day each and 2 domain controllers at 3 GB a day each. Calculate daily ingest and the storage needed for 90 days hot. If compression in cold storage is 10 to 1, how much cold storage does one year need?
5. **(M)** Write a jq command that lists, for each source IP, the number of distinct user names it tried. Explain how the result separates password spraying (one password, many users) from brute force (many passwords, one user).
6. **(H)** Design the logging plan for a 300-person company with Microsoft 365, 200 Windows laptops, 15 Linux servers in AWS and a VPN. List each source, what you collect, how it reaches the SIEM, retention, and which ATT&CK tactics it helps detect.
