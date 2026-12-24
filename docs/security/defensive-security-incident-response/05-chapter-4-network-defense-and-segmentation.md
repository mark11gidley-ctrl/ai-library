# Chapter 4. Network Defense and Segmentation


A flat network, where every device can talk to every other device, turns one infected laptop into a company-wide incident. This chapter shows how to divide a network into zones, control what crosses between them, restrict traffic leaving the network and protect the services every attack touches: DNS, email and remote access.

## 4.1 Why segmentation matters

Ransomware groups follow a predictable path: get a foothold on one machine, steal credentials, move sideways to servers and domain controllers, then encrypt everything at once. Each step needs network access. **Segmentation** divides the network into zones and only allows the traffic each zone needs, so a compromised device can reach very little.

Good segmentation:

- limits **lateral movement**, the attacker's spread from machine to machine,
- shrinks the set of systems in scope for compliance rules such as PCI DSS,
- contains devices you cannot secure well, such as printers, cameras and old industrial equipment,
- creates **choke points** where traffic can be logged and inspected.

## 4.2 Designing zones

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

## 4.3 Worked example: a zone firewall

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

## 4.4 Microsegmentation and zero trust networking

VLANs and zone firewalls are coarse. **Microsegmentation** applies policy per workload: each server or container gets rules about exactly which other workloads may connect to it. It is usually done with host firewalls managed centrally, cloud security groups (Chapter 11), Kubernetes network policies or dedicated products.

A practical middle step is **host firewalls on every workstation that block inbound connections from other workstations**. Laptops almost never need to accept connections from each other, yet that is exactly how attackers spread with SMB, RDP and WinRM. One Group Policy rule closes the path.

**Zero trust network access** (ZTNA) replaces the traditional VPN. Instead of putting a remote user's laptop onto the internal network, a broker checks identity and device health and then connects the user to one application at a time. The user never gets network-level access to anything they were not granted.

## 4.5 Egress filtering

Most defenders filter traffic coming in and let anything go out. Attackers rely on this: malware calls home, and stolen data leaves, over outbound connections. **Egress filtering** controls outbound traffic:

- Servers should reach only the specific external services they need: update repositories, partner APIs. Most servers need no general internet access at all.
- User web traffic goes through a **forward proxy** or secure web gateway that logs every request, blocks known-bad and newly registered domains, and can enforce authentication.
- Block outbound protocols that should never leave: SMB (445), RDP (3389), direct DNS from anything except your resolvers, SMTP (25) from anything except mail servers.
- Alert on large or unusual outbound transfers, a sign of exfiltration (Chapter 7).

**TLS inspection** at the proxy lets you see inside encrypted traffic, but it is intrusive, breaks some applications and certificate pinning, and raises privacy and legal questions. Many organisations inspect selectively (uncategorised and high-risk sites) and exempt banking and health sites. Even without inspection, the proxy still sees the destination host name, the server certificate and the volume of traffic, which is enough for much detection work.

## 4.6 DNS: the network's most useful log

Almost every connection starts with a DNS lookup, including malware calling home. That makes DNS both a control point and a rich source of evidence.

- **Force all clients to use your resolvers** and block other DNS at the firewall (as in Section 4.3). Watch for DNS over HTTPS (DoH) from browsers and malware, which bypasses this; set browser policy to use your resolver or disable DoH, and block known public DoH endpoints at the proxy.
- **Use protective DNS.** Resolvers that refuse to resolve known malicious, phishing and newly registered domains stop many attacks before a connection is made. Many national cyber agencies and commercial providers offer them; Quad9 is a free public example.
- **Log every query** with client IP, name, type and answer. DNS logs answer the most common incident question: "which machines talked to this bad domain, and when?"
- **Detect DNS tunnelling.** Long, random-looking subdomains, very high query rates to one domain and lots of TXT queries suggest data being smuggled through DNS. Chapter 7 shows detection code.
- **Sinkhole** known-bad domains by answering with an internal IP, so infected machines reveal themselves by connecting to it.

Protect your own domains too: lock registrar accounts with MFA and registry lock, sign zones with **DNSSEC** where your registrar supports it, and remove dangling records that point at cloud resources you no longer own, which attackers can claim to host content under your name (subdomain takeover).

## 4.7 Email security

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

## 4.8 Remote access

Internet-facing remote access is one of the top ways ransomware groups get in. VPN appliances, remote desktop gateways and file-transfer servers are attacked within hours of a new vulnerability being published.

- **Never expose RDP, SMB or database ports directly to the internet.** Scan your own address ranges regularly to check.
- **Require phishing-resistant MFA** on every remote access path, including the VPN.
- **Patch edge devices first.** Treat a new critical vulnerability in your VPN or firewall as an emergency (Chapter 9). Several national agencies maintain lists of vulnerabilities being exploited in the wild; check them daily.
- **Log and alert** on remote access: new countries, impossible travel, logins outside working hours, many failures followed by a success.
- Move towards ZTNA (Section 4.4) so remote users reach applications rather than the network.

## 4.9 Network access control and wireless

**Network access control** (NAC) decides what a device may do when it plugs in. With **IEEE 802.1X**, the switch port or wireless network asks for a certificate or credentials before granting access, and places the device in the right VLAN. Unknown devices land in a quarantine VLAN with internet access only.

For wireless, use **WPA3-Enterprise** (or WPA2-Enterprise where devices cannot do WPA3) with certificate-based authentication (EAP-TLS) for corporate devices, so there is no shared password to leak. Put guests and IoT on separate SSIDs mapped to their own zones. Shared-key WPA2-Personal networks should never reach internal systems.

## Key points

- Segment the network into zones by function and trust, deny by default and document every rule.
- Keep at least one backup copy immutable or offline, unreachable from production.
- Block workstation-to-workstation traffic; it is how attackers spread.
- Filter outbound traffic: proxy for users, allow-lists for servers, no direct DNS, SMB or RDP to the internet.
- Force clients to your DNS resolvers, use protective DNS and log every query.
- Publish SPF, DKIM and DMARC, and move DMARC to `p=reject` in stages.
- Never expose RDP or SMB to the internet, require phishing-resistant MFA on remote access and patch edge devices first.

## Exercises

1. **(E)** Name three ways a flat network helps a ransomware group, and the segmentation control that addresses each.
2. **(E)** What does `p=none` in a DMARC record do, and why is it only a first step?
3. **(M)** Add a guest Wi-Fi VLAN (`vlan50`) to the zone firewall in Section 4.3 that can reach the internet on TCP 80 and 443 and UDP 443, but nothing internal. Check it with `nft -c -f`.
4. **(M)** A finance application server needs to call one payment provider's API over HTTPS and receive security updates. Write the egress policy for it in plain English, then as rules for your firewall of choice.
5. **(M)** Extend `dmarc_check.py` to fetch the records itself with the `dnspython` library, given only a domain name, and to report a problem when the domain publishes more than one SPF record. Explain why two SPF records break SPF.
6. **(H)** Draw the current network of an organisation you know (or a lab). Propose a zone design, list the rules between zones with a reason for each, and identify the three changes that would most reduce the blast radius of a compromised laptop.
