# Chapter 7. Network Security Monitoring


Endpoints can be blinded: attackers disable agents, and some devices (printers, cameras, appliances) cannot run one at all. The network sees everything that talks. **Network security monitoring** (NSM) records and analyses traffic so you can spot intrusions and investigate them later. This chapter covers sensor placement, the two leading open-source tools, Zeek and Suricata, and analytics for two behaviours that host logs often miss: command-and-control beaconing and DNS tunnelling.

Every rule, command and script output in this chapter is real. The traffic is a synthetic capture (`lab.pcap`, about 2,000 packets) generated with Scapy to contain normal browsing and DNS, a benign management agent, a malware-style beacon, a PowerShell download and a DNS tunnel; Suricata 7.0.3 analysed it on the test machine.

## 7.1 Three kinds of network data

| Data | What it holds | Cost | Typical retention | Answers |
| --- | --- | --- | --- | --- |
| Full packet capture (PCAP) | Every byte | Very high storage | Hours to days | Exactly what was sent |
| Protocol metadata (Zeek, Suricata EVE) | Connections, DNS queries, HTTP requests, TLS details, file hashes | Moderate | Weeks to months | Who talked to whom, how, and about what |
| Flow records (NetFlow, IPFIX, cloud flow logs) | Source, destination, ports, bytes, packets, times | Low | Months | Who talked to whom, and how much |

Most teams keep flows and metadata for a long time and full packets briefly, or only for selected segments. Encryption means full packets reveal less than they used to, so metadata (destination, timing, sizes, TLS handshake details) has become the workhorse.

## 7.2 Where to put sensors

A sensor needs to see the traffic you care about. Common positions:

- **Internet edge**, just inside the firewall: all traffic in and out, the best single place to catch command and control and exfiltration.
- **Data centre or server core**: traffic between users and servers, and between servers (lateral movement).
- **In front of critical zones**: domain controllers, payment systems, industrial networks.
- **Cloud**: virtual traffic mirroring or flow logs (Chapter 11).

Feed sensors from a network **TAP** (a hardware device that copies traffic passively and reliably) or a switch **SPAN** port (cheaper, but can drop packets under load). Place edge sensors inside any NAT device, so you see internal addresses rather than one shared public address. Size sensors for peak traffic, not average, and monitor them for packet loss: a sensor dropping 30% of packets will miss things silently.

## 7.3 Zeek: turning traffic into logs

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

## 7.4 Suricata: signatures and metadata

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

## 7.5 Worked example: reading the alerts

The four alerts tell a story worth following up:

- At 09:20, laptop `10.0.10.40` fetched `update.ps1` over plain HTTP from a raw IP address, using Windows PowerShell's own user agent. Three rules fired on the same request, which raises confidence. This looks like a script being pulled down and run, a common second stage after a malicious document. Next steps: find the process on `10.0.10.40` that made the request (EDR or Sysmon event 3), check what it did next, and look up `203.0.113.50` in your threat intelligence and proxy logs for other clients.
- At 09:05, laptop `10.0.10.25` made an HTTP request to `198.51.100.66` on port 8080 with an IP address as the Host header. On its own this is weak (some software does it legitimately). The analytics in the next section show why it matters.
- At 09:33, `10.0.10.31` sent a DNS query with a label of more than 40 characters. Again weak alone; Section 7.7 confirms it.

Notice that a single weak alert is easy to dismiss. Combining network evidence with host evidence, and signatures with behavioural analytics, is what turns noise into a confident finding.

## 7.6 Beaconing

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

## 7.7 DNS tunnelling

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

## 7.8 Encrypted traffic

Most traffic is now encrypted with TLS, but the handshake still reveals a lot:

- **Server name (SNI)** in the client hello, showing which site the client asked for. (Encrypted Client Hello, now being deployed, hides it for supporting sites.)
- **Certificates** in TLS 1.2: self-signed certificates, very new certificates, or certificates whose names do not match the SNI are suspicious. TLS 1.3 encrypts the certificate, so this works less often.
- **Client fingerprints** such as **JA3** and its successor **JA4**, which hash the client hello's parameters. A given malware family often produces a distinctive fingerprint, though fingerprints can be shared by legitimate software and changed by attackers.
- **Timing and sizes**: beacons, long-lived connections and large uploads are visible without decryption.

## 7.9 Exfiltration and large transfers

Data theft shows up as unusual outbound volume. From flow or connection logs, total the bytes each internal host sends to each external destination per day, and alert on hosts that send far more than their own baseline or that upload large amounts to destinations nobody else in the organisation uses (cloud storage accounts, file-sharing sites, raw IP addresses). Ratio of bytes sent to bytes received is a useful feature: normal browsing downloads much more than it uploads, while exfiltration does the opposite.

## Key points

- Combine long-retention flow and metadata with short-retention full packets.
- Place sensors at the internet edge (inside NAT), the server core and in front of critical zones, fed by TAPs where possible, and monitor sensor packet loss.
- Zeek writes rich protocol logs linked by connection UID; Suricata adds signature alerts and similar metadata in EVE JSON.
- Use sticky buffers in Suricata rules, start from a maintained ruleset, thresholds to control volume, and test every rule against captures.
- Beacons show up as regular connection timing; DNS tunnels as many long, random, unique subdomains. Both need allowlists of benign services.
- Encrypted traffic still reveals destinations, fingerprints, timing and volume.

## Exercises

1. **(E)** What is the difference between a TAP and a SPAN port, and why does it matter for a busy sensor?
2. **(E)** In the rule `alert dns $HOME_NET any -> any any (... dns.query; pcre:"/(^|\.)[a-z0-9]{40,}\./i"; ...)`, what does the `dns.query` keyword do?
3. **(M)** Write a Suricata rule that alerts when an internal host requests any URI ending in `.hta` or `.vbs` over HTTP from an external server. Generate a test capture with Scapy (or use the generator described in Appendix D) and prove it fires.
4. **(M)** Extend `beacon_detect.py` to accept an allowlist file of destination IP addresses and ports and to skip those pairs. Run it with `10.0.20.10:443` allowlisted.
5. **(M)** A legitimate content delivery network shows up in `dns_tunnel_detect.py` with a score of 3/4. Which signal is it most likely missing, and how would you add an allowlist that does not blind you to a tunnel through a similar-looking domain?
6. **(H)** Write `exfil_detect.py`, which reads EVE flow events, totals bytes sent from each internal host to each external destination, and flags any pair where the host sent more than 100 MB and the upload-to-download ratio is above 5. Create test data for one positive and one negative case.
