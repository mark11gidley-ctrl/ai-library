# Chapter 15. Building a Home Blue-Team Lab


Defensive skills grow fastest when you can break things safely: run an attack technique, see what your logs recorded, write a detection, and run the technique again to prove the detection works. A home lab gives you that loop. This chapter shows how to plan one on ordinary hardware, which free tools to use, how to keep it isolated, how to generate realistic activity, and a ladder of projects that exercise everything in this book. Two worked examples, both run for this book, show the purple-team loop and how to verify that your lab is really isolated.

## 15.1 Ground rules

- **Only your own systems.** Run attack simulations only against machines you own or are explicitly authorised to test. Your lab is the place for that; your employer's network, your neighbour's Wi-Fi and the internet are not.
- **Isolate the lab** from your home network and the internet, except when you deliberately allow updates.
- **No real data.** Use made-up users, made-up documents and test credentials you use nowhere else.
- **Live malware needs extra care.** This book's exercises do not need real malware. If you later analyse samples, use a dedicated, isolated environment with no shared folders, clipboard or network path to anything you care about, and follow the guidance of the platform that provides the samples.
- **Licences.** Microsoft offers time-limited evaluation versions of Windows Server and Windows Enterprise for testing; use those rather than unlicensed copies.

## 15.2 Hardware and hypervisor

Memory is the constraint that matters most. A rough guide:

| Budget | What it runs comfortably |
| --- | --- |
| 16 GB RAM laptop | A small SIEM (Wazuh) plus one Windows and one Linux VM, run a few at a time |
| 32 GB RAM | The full lab below: a domain controller, a Windows workstation, a Linux server, an attacker VM and a SIEM |
| 64 GB RAM or a second-hand server | Security Onion with network monitoring alongside everything else |

Use an SSD with at least 250 GB free; SIEMs and Windows VMs are disk-hungry. A refurbished small-form-factor PC or an old workstation makes an excellent always-on lab host.

**Hypervisors.** VirtualBox (free, runs everywhere), VMware Workstation Pro (free of charge since 2024), Hyper-V (built into Windows Pro and Enterprise), KVM with virt-manager on Linux, or Proxmox VE on a dedicated machine. Pick the one you know; all of them support isolated virtual networks and snapshots, which are the two features you need.

A cloud lab avoids hardware costs but adds risk: lab machines on the internet get attacked within minutes, and forgotten instances run up bills. If you use the cloud, restrict inbound access to your own IP address, set a budget alert, and shut everything down when you finish.

## 15.3 Network design

A good starter lab has four zones, each an isolated virtual network ("host-only" or "internal" in most hypervisors):

| Zone | Machines | Purpose |
| --- | --- | --- |
| Management | SIEM (Wazuh or Security Onion) | Receives logs from every other zone; the only place you log in to analyse |
| Corporate | Windows Server domain controller, Windows 11 workstation | Active Directory, Sysmon, the Windows logging from Chapters 3 and 5 |
| Servers | Ubuntu server with a web application | Linux hardening (Chapter 2), auditd, web logs |
| Attacker | Kali Linux or another testing distribution | Runs simulations against the other zones; never reaches your home network |

Route between zones through a small firewall VM (pfSense or OPNsense, both free) so you can practise segmentation (Chapter 4) and collect firewall logs. Give the lab no route to your home network. When machines need updates, enable a NAT connection for that VM only, update, then disable it again. Take a **snapshot** of every VM once it is built and configured, so you can return to a clean state after each experiment.

## 15.4 Choosing a SIEM

| Tool | Strengths | Notes |
| --- | --- | --- |
| Wazuh | Free and open source; agents for Windows, Linux and macOS; file integrity monitoring, vulnerability detection, ready-made rules | The easiest start. Its quickstart suggests about 4 vCPUs and 8 GB of RAM for a small all-in-one install |
| Security Onion | Free platform combining network monitoring (Suricata, Zeek, full packet capture) with log management and case tools | Closest to a real SOC, but the most demanding; check its documentation for current hardware minimums |
| Elastic Stack | Elasticsearch, Kibana and Elastic Agent, with a free tier that includes detection rules | Very flexible; more assembly required |
| Splunk Free | The query language used in many SOCs (Chapter 6 converted Sigma rules to it) | Limited to 500 MB of data per day and lacks some features of paid editions |

Any of these works for this book's exercises. If you want one recommendation, start with Wazuh, and add Security Onion when you have the memory for network monitoring.

## 15.5 Telemetry

A lab teaches you most when its logging resembles a well-run organisation's:

- **Windows:** Sysmon with a maintained community configuration (for example SwiftOnSecurity's sysmon-config or Olaf Hartong's sysmon-modular), the audit policy and PowerShell logging from Chapter 5, and the Wazuh or Elastic agent to ship the logs.
- **Linux:** auditd with rules like Chapter 2's, authentication and web server logs, and the agent.
- **Network:** Suricata and Zeek on a mirrored port or the firewall VM, as in Chapter 7 (Security Onion includes both).
- **Firewall:** logs from pfSense or OPNsense sent to the SIEM by syslog.

Then check the time on every machine (Chapter 5): a lab with clocks that disagree produces timelines that make no sense.

## 15.6 Generating activity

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

## 15.7 Worked example: the purple-team loop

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

## 15.8 Worked example: proving the lab is isolated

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

## 15.9 A ladder of lab projects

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

## 15.10 Keeping the lab safe and useful

- Snapshot before every experiment and revert afterwards.
- Keep lab credentials unique and lab VMs patched; an old, vulnerable VM that accidentally gets a network path is a liability.
- Power off what you are not using; besides saving memory, an off machine cannot be attacked.
- Keep a lab notebook: what you built, what you ran, what you saw and what you changed. It becomes your portfolio when you apply for defensive roles (Chapter 16).

## Key points

- A home lab lets you run the simulate, detect, fix and retest loop that builds real defensive skill.
- Memory is the main constraint; 32 GB runs a complete small lab.
- Isolate the lab from your home network and the internet, and prove the isolation with a test rather than trusting the configuration.
- Wazuh is the easiest SIEM to start with; Security Onion adds network monitoring at a higher hardware cost.
- Use Atomic Red Team, Caldera, public datasets and normal activity to give your detections something to find, and something to ignore.
- Investigate every gap: the reason a technique was missed often reveals a blind spot that matters in production too.

## Exercises

1. **(E)** Why must a lab contain normal user activity as well as attack simulations?
2. **(E)** List three ways a supposedly isolated lab VM might still reach your home network.
3. **(M)** Add a seventh simulation to `purple_check.sh` for T1070.006 (timestomping): create a file in `/etc/cron.d`, set its modification time back a year with `touch -d`, and remove it. Which audit key should record it, and does the result tell you about the timestamp change?
4. **(M)** Extend `lab_isolation_check.py` to test UDP reachability for the SIEM's syslog port. Why is a UDP test less conclusive than a TCP one?
5. **(M)** Design the lab for a 16 GB laptop: which VMs would you build, how much memory would each get, and which chapters' exercises could you still do?
6. **(H)** Close the T1027 gap from Section 15.7 in your own lab, using one of the three options described, and prove it with the script. Then measure the cost: how many extra events per hour does your choice generate on an idle server?
