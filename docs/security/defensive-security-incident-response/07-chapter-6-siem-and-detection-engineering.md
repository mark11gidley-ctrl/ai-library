# Chapter 6. SIEM and Detection Engineering


Logs on their own detect nothing. Something has to read them and decide which events deserve a human's attention. This chapter covers the platform that does that, the security information and event management system (SIEM), and the craft of writing, testing and maintaining the rules it runs, known as **detection engineering**. You will write rules in Sigma, the vendor-neutral detection format, convert them for two SIEMs, and test them like code.

## 6.1 What a SIEM does

A SIEM collects events from many sources and gives analysts one place to search, correlate and respond. Whatever the product (Splunk, Microsoft Sentinel, Elastic Security, Google SecOps, Wazuh, OpenSearch and others), it does the same jobs:

1. **Ingest** events from agents, syslog, cloud APIs and files.
2. **Parse and normalise** them into fields (Chapter 5).
3. **Enrich** them with context: asset owner and criticality, user department, threat intelligence, geolocation.
4. **Store and index** them for fast search over the retention period.
5. **Detect**: run rules on a schedule or in real time and raise alerts.
6. **Support response**: group alerts into cases, show related events and trigger automated actions.

Many teams add **SOAR** (security orchestration, automation and response) to automate repetitive steps: enrich an alert with reputation data, look up the user's manager, disable an account or isolate a host after a human approves. Modern SIEMs include much of this.

The SIEM is only as good as what goes in and what rules it runs. A common failure is an expensive SIEM full of data with a handful of vendor default rules nobody tuned. The rest of this chapter is about avoiding that.

## 6.2 Types of detection

| Type | How it works | Example | Strength | Weakness |
| --- | --- | --- | --- | --- |
| Signature or indicator | Match a known-bad value | Connection to a known malicious IP | Simple, precise | Attackers change indicators easily |
| Behavioural | Match a pattern of activity | Word starting PowerShell | Lasts longer, catches new tools | Needs tuning for local quirks |
| Threshold and correlation | Count or sequence events | 10 failed logins then a success | Finds multi-step attacks | Choosing thresholds is hard |
| Anomaly | Compare against a baseline | A user downloading 50 times their normal volume | Finds the unknown | Noisy; needs good baselines |

Recall the Pyramid of Pain from Chapter 1. Indicator matching has its place, especially for fresh threat intelligence, but most of your engineering effort should go into behavioural and correlation rules, which attackers cannot dodge by changing a file hash.

## 6.3 The detection engineering lifecycle

Treat detections like software. Each one moves through a lifecycle:

1. **Requirement.** What threat are we trying to catch, and why? Sources: a threat model, a recent incident, threat intelligence, an ATT&CK coverage gap, a red team finding.
2. **Research.** How does the technique work, which logs show it, and what does normal activity look like in our environment?
3. **Write** the rule, with a clear description, references, ATT&CK tags, known false positives and a severity.
4. **Test** against events that should fire and events that should not, and ideally against a live simulation of the technique in a lab (Chapter 15).
5. **Deploy**, often in a silent or "monitor" mode first to measure volume.
6. **Tune** using analyst feedback: add filters for proven benign cases, adjust thresholds.
7. **Review and retire.** Rules that never fire, always fire or no longer match the environment are reviewed regularly.

Write a short **response guide** with every rule: what the alert means, how to triage it, which other logs to check and what to do if it is real. An alert without guidance wastes the analyst's first ten minutes.

## 6.4 Detection as code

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

## 6.5 Sigma: one rule, many SIEMs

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

## 6.6 More rules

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

## 6.7 Correlation rules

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

## 6.8 Worked example: unit-testing detections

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

## 6.9 Measuring alert quality

Alert fatigue is one of the biggest risks in a SOC: analysts flooded with false positives start to skim and miss the real attack. Track for each rule:

- **Volume**: alerts per day or week.
- **Precision**: the share of alerts that were true positives or useful (sometimes called fidelity).
- **Time to triage**: how long an analyst spends on an average alert.
- **Outcome**: true positive, benign true positive (real activity, but authorised), false positive.

A rule that fires 200 times a week with 1% precision costs far more than it gives. Tune it with filters for proven benign patterns, raise its threshold, combine it with other signals, or demote it to a low-severity signal used only for hunting and correlation. Many teams use a **risk-based** approach: low-fidelity rules add risk points to a user or host, and only an entity whose score crosses a threshold generates an alert.

## 6.10 Coverage: are we watching the right things?

Map each rule to the ATT&CK techniques it covers (the `tags` in each Sigma rule do this) and plot coverage on an ATT&CK Navigator layer. The result shows gaps at a glance. Two cautions apply:

- Coverage is not binary. One rule for "PowerShell" does not cover every way to abuse PowerShell. Rate coverage per technique as none, partial or good, based on testing.
- Not every technique matters equally. Prioritise techniques that threat intelligence shows are used against organisations like yours, and techniques that sit on many attack paths, such as credential dumping, remote services and scheduled tasks.

## 6.11 Triage: what happens when an alert fires

A consistent triage process makes analysts faster and decisions defensible. For each alert:

1. **Understand** the rule: read its description and response guide.
2. **Scope** the entities: which user, host, IP and process? Are they critical? Who owns them?
3. **Gather context**: what happened on that host or account in the hour before and after? Use the related-events view or pivot searches.
4. **Decide**: false positive (tune the rule), benign true positive (document), or suspicious (escalate to an incident, Chapter 12).
5. **Record** what you checked and why you decided as you did. The next analyst, and the detection engineer tuning the rule, depend on it.

## Key points

- A SIEM ingests, normalises, enriches, stores, detects and supports response; its value depends on data quality and rule quality.
- Prefer behavioural and correlation detections over indicators, which attackers change easily.
- Treat detections as code: version control, peer review, tests in CI and automated deployment.
- Write rules in Sigma and convert them with processing pipelines, so they work across SIEMs.
- Every rule needs positive and negative tests, a response guide and known false positives.
- Measure volume and precision per rule, tune continuously and map coverage to ATT&CK.

## Exercises

1. **(E)** In a Sigma detection, what is the difference between a selection written as a map and one written as a list?
2. **(E)** Why does the encoded PowerShell rule check `OriginalFileName` as well as `Image`?
3. **(M)** Plain Sigma cannot express "outside working hours". Explain where that logic usually lives instead. Then write a Sigma rule for Windows Security event 4720 (user account created) by any account other than the provisioning service account `svc_idm` (the creator is in the `SubjectUserName` field). Add two positive and two negative tests to `tests.yml` and run them.
4. **(M)** Write a Sigma rule for Windows Security event 1102 (audit log cleared) and convert it for Splunk and Lucene. What severity would you give it, and why?
5. **(M)** Change `bruteforce_detect.py` to detect **password spraying**: one source address failing against 10 or more *different* user names within 10 minutes. Test it by adding suitable events to `events.jsonl`.
6. **(H)** Choose five ATT&CK techniques relevant to your organisation (or a lab). For each, write or adapt a Sigma rule from the SigmaHQ repository, write at least one positive and one negative test, and record which log source and configuration it needs. Present the result as a coverage table.
