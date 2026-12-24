# Chapter 3: Networking for security


Almost every attack travels over a network, and almost every defence watches or controls one. You do not need to be a network engineer to work in security, but you do need a working model of how data moves from one computer to another, where it can be read or changed on the way, and where defenders can intervene. This chapter builds that model.

## 3.1 Layers: how network communication is organised

Network communication is divided into layers, each solving one problem and relying on the layer below. Two models describe the layers. The seven-layer **OSI model** is a teaching and vocabulary tool; the four-layer **TCP/IP model** is what the internet actually runs on. Security people use both, and “a layer 7 attack” or “a layer 2 problem” refers to the OSI numbers.

| OSI layer | TCP/IP layer | What it does | Examples | Attacks that live here |
| --- | --- | --- | --- | --- |
| 7 Application | Application | The program’s own conversation | HTTP, DNS, SMTP, SSH | Injection, phishing pages, application-level denial of service |
| 6 Presentation | Application | Encoding, encryption, compression | TLS (often placed here), character sets | Downgrade attacks, weak ciphers |
| 5 Session | Application | Managing a conversation over time | Session cookies, RPC sessions | Session hijacking |
| 4 Transport | Transport | Delivering data between programs, identified by port numbers | TCP, UDP | SYN floods, port scanning |
| 3 Network | Internet | Routing packets between networks, by IP address | IPv4, IPv6, ICMP | IP spoofing, route hijacking |
| 2 Data link | Link | Moving frames on one local network, by MAC address | Ethernet, Wi-Fi | ARP spoofing, MAC flooding, rogue access points |
| 1 Physical | Link | Signals on a wire, fibre or radio | Cables, radio | Wiretapping, jamming, cable cutting |

When your browser sends a request, each layer wraps the data from the layer above in its own header, a process called **encapsulation**. The HTTP request is placed inside a TCP segment, which goes inside an IP packet, which goes inside an Ethernet or Wi-Fi frame. Each device along the way reads only the layers it needs: a switch reads the frame, a router reads the packet, and the web server unwraps everything.

The security consequence is important. Anyone positioned on the path can read every layer that is not encrypted. Encryption at a given layer protects everything above it.

## 3.2 Addresses: MAC, IP and CIDR

Two kinds of address matter most.

A **MAC address** is a 48-bit hardware identifier for a network interface, written like `3c:22:fb:91:0a:7e`. It is used only on the local network segment and is easily changed in software, so it is not a reliable identity.

An **IP address** identifies a host on a network and is used for routing across the internet. IPv4 addresses are 32 bits, written as four numbers such as `192.168.10.25`. Because there are only about 4.3 billion of them, three ranges were reserved by RFC 1918 for private networks, which are not routed on the public internet: `10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`. Home and office networks use these, and a router performs **network address translation (NAT)** to share one public address. IPv6 addresses are 128 bits, written in hexadecimal such as `2001:db8::25`, and there are enough for every device to have a public address. Security teams must remember that IPv6 is often enabled by default on modern systems even where nobody configured it, and firewall rules written only for IPv4 leave it open.

Networks are described in **CIDR notation**: an address followed by a slash and the number of bits that identify the network. In `192.168.10.0/24`, the first 24 bits are the network and the last 8 bits number the hosts, giving 256 addresses. Dividing a network into smaller subnets is the basis of segmentation (Section 3.7). Python’s built-in `ipaddress` module does the arithmetic:

```python
import ipaddress

net = ipaddress.ip_network("192.168.10.0/24")
print("Network:   ", net.network_address)
print("Netmask:   ", net.netmask)
print("Broadcast: ", net.broadcast_address)
print("Usable hosts:", net.num_addresses - 2)

# Split the /24 into four /26 segments, one per department
for name, sub in zip(["staff", "servers", "guests", "cameras"], net.subnets(new_prefix=26)):
    hosts = list(sub.hosts())
    print(f"{name:8} {str(sub):18} {hosts[0]} - {hosts[-1]}")

for addr in ["10.4.2.1", "172.20.0.5", "192.168.1.7", "8.8.8.8", "127.0.0.1", "169.254.3.3"]:
    ip = ipaddress.ip_address(addr)
    kind = ("loopback" if ip.is_loopback else
            "link-local" if ip.is_link_local else
            "private" if ip.is_private else "public")
    print(f"{addr:12} {kind}")
```

Output:

```text
Network:    192.168.10.0
Netmask:    255.255.255.0
Broadcast:  192.168.10.255
Usable hosts: 254
staff    192.168.10.0/26    192.168.10.1 - 192.168.10.62
servers  192.168.10.64/26   192.168.10.65 - 192.168.10.126
guests   192.168.10.128/26  192.168.10.129 - 192.168.10.190
cameras  192.168.10.192/26  192.168.10.193 - 192.168.10.254
10.4.2.1     private
172.20.0.5   private
192.168.1.7  private
8.8.8.8      public
127.0.0.1    loopback
169.254.3.3  link-local
```

Two special ranges appear in the output. `127.0.0.0/8` is **loopback**: traffic to it never leaves the machine, which makes `127.0.0.1` the safe target for every hands-on example in this book. `169.254.0.0/16` is link-local, used when a device cannot get an address from the network. In cloud environments one link-local address, `169.254.169.254`, hosts the instance metadata service that hands out credentials to virtual machines, and Chapter 7 shows why attackers love it.

## 3.3 Ports and the services behind them

An IP address gets data to a machine; a **port number** (0 to 65535) gets it to the right program on that machine. A web server listens on port 443, a mail server on 25, an SSH server on 22. Ports below 1024 are “well known” and usually need administrator rights to open. Knowing the common ports lets you read firewall rules, scan results and logs at a glance.

| Port | Protocol | Service | Security note |
| --- | --- | --- | --- |
| 20, 21 | TCP | FTP file transfer | Sends passwords in plaintext. Replace with SFTP (over SSH) or HTTPS |
| 22 | TCP | SSH remote shell and SFTP | Encrypted, but a constant target for password guessing. Use keys, not passwords |
| 23 | TCP | Telnet remote shell | Plaintext. Should never be exposed; still found on old devices |
| 25 | TCP | SMTP mail between servers | Originally no authentication or encryption. Now protected by STARTTLS, SPF, DKIM and DMARC |
| 53 | UDP and TCP | DNS | Abused for amplification attacks and data exfiltration |
| 80 | TCP | HTTP | Plaintext web. Should only redirect to HTTPS |
| 123 | UDP | NTP time | Correct time matters for logs, certificates and authentication |
| 389 / 636 | TCP | LDAP / LDAP over TLS | Directory services such as Active Directory |
| 443 | TCP and UDP | HTTPS (UDP for HTTP/3 over QUIC) | The default for almost all web traffic |
| 445 | TCP | SMB Windows file sharing | Exploited by WannaCry. Never expose to the internet |
| 3306, 5432 | TCP | MySQL, PostgreSQL databases | Databases should not be reachable from the internet |
| 3389 | TCP | RDP Windows Remote Desktop | A top ransomware entry point when exposed |
| 6379, 27017, 9200 | TCP | Redis, MongoDB, Elasticsearch | Often deployed with no password; exposed instances leak data |

The security principle is simple: every open port is a door. Close what you do not need, and put the rest behind a firewall that allows only the people who should use them.

## 3.4 TCP, UDP and the three-way handshake

The transport layer offers two main protocols.

**UDP** (User Datagram Protocol) just sends packets, with no connection, no guarantee of delivery and no check that the sender’s address is real. It is fast and simple, used for DNS lookups, video calls, games and the QUIC protocol under HTTP/3. Because the source address is not verified, UDP is used in **amplification attacks**: an attacker sends small requests with a forged source address (the victim’s) to servers that send large replies, so the servers flood the victim. Chapter 10 returns to this.

**TCP** (Transmission Control Protocol) sets up a reliable, ordered connection before sending data, using a **three-way handshake**:

1. The client sends a segment with the **SYN** (synchronise) flag and a random starting sequence number.
2. The server, if a program is listening on that port, replies with **SYN-ACK**, acknowledging the client’s number and sending its own.
3. The client replies with **ACK**. The connection is established and data can flow.

If no program is listening, the server replies with a **RST** (reset) instead. If a firewall silently drops the SYN, the client hears nothing and eventually times out. Those three outcomes are exactly what a port scanner measures: a port is **open** (SYN-ACK), **closed** (RST) or **filtered** (no reply). Tools such as Nmap automate this for thousands of ports; the ethical hacking books in this library cover them in authorised labs.

The handshake itself can be attacked. In a **SYN flood**, an attacker sends huge numbers of SYNs from forged addresses and never completes the handshake, filling the server’s table of half-open connections. Modern systems defend with **SYN cookies**, which encode the connection state in the server’s sequence number so no table entry is needed until the final ACK arrives.

You can see the handshake’s result for yourself. This program tries to connect to a few ports on your own machine. `connect_ex` returns 0 only if the full handshake completed. Before running it, the author started a test web server on port 8080 with `python3 -m http.server 8080 --bind 127.0.0.1` in another terminal.

```python
"""Check which TCP ports are open on your OWN machine (127.0.0.1)."""
import socket

def is_open(host, port, timeout=0.5):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((host, port)) == 0   # 0 means the handshake completed

for port in [22, 80, 443, 3306, 8080]:
    state = "open" if is_open("127.0.0.1", port) else "closed"
    print(f"127.0.0.1:{port:<5} {state}")
```

Output (with the test server running):

```text
127.0.0.1:22    closed
127.0.0.1:80    closed
127.0.0.1:443   closed
127.0.0.1:3306  closed
127.0.0.1:8080  open
```

Run this only against your own machine or a lab you control. Pointed at someone else’s address, even this tiny loop is a port scan, and the preface explains why that matters. On your own computer it is a useful audit: anything open that you did not expect deserves investigation. On Linux, `ss -tlnp` lists listening TCP ports and the programs behind them; on Windows, `netstat -ano` does the same.

## 3.5 Finding names: DNS and ARP

People use names; networks use addresses. Two protocols translate, and both were designed without security.

**DNS** (Domain Name System) turns names like `example.com` into IP addresses. Your computer asks a **recursive resolver** (usually run by your internet provider, your company or a public service), which asks the root servers, then the servers for `.com`, then the authoritative servers for `example.com`, and caches the answer for a time set by the record. DNS holds several record types that security work relies on:

| Record | Holds | Security relevance |
| --- | --- | --- |
| A / AAAA | IPv4 / IPv6 address for a name | Pointing a name at the attacker’s server is the goal of DNS hijacking |
| CNAME | An alias to another name | A CNAME pointing at a deleted cloud resource enables subdomain takeover |
| MX | Mail servers for the domain | Where email for the domain is delivered |
| TXT | Free text | Holds SPF and DMARC email policies and domain-ownership proofs |
| NS | The authoritative servers for the domain | Whoever controls these controls the whole domain |

Classic DNS sends questions and answers in plaintext over UDP, with no proof that an answer is genuine. That allows **DNS spoofing**, where an attacker on the network forges answers, and **cache poisoning**, where forged answers are planted in a resolver’s cache so that every user of that resolver is sent to the wrong address. Three defences exist. **DNSSEC** adds digital signatures so resolvers can verify that answers came from the real domain owner. **DNS over HTTPS (DoH)** and **DNS over TLS (DoT)** encrypt the conversation between your device and the resolver, hiding which sites you look up from anyone on the local network. Defenders also watch DNS closely, because malware often uses it to find its controllers or to smuggle data out in long, odd-looking queries.

**ARP** (Address Resolution Protocol) works on the local network. When a computer wants to send to `192.168.10.1`, it broadcasts “who has 192.168.10.1?” and the owner replies with its MAC address. Any device can reply, and computers believe whatever they hear. In **ARP spoofing**, an attacker on the same network tells everyone that the router’s IP address belongs to the attacker’s MAC address, so traffic flows through the attacker, who can read or change it: a classic **man-in-the-middle** position. Switches with dynamic ARP inspection prevent it, and encryption (Chapter 4) makes the intercepted traffic useless.

## 3.6 Plaintext is public: why encryption in transit matters

Anything sent without encryption can be read by every device on its path: the Wi-Fi access point, a compromised router, an ARP spoofer, the internet provider. To make this concrete, this small program acts as a web server and prints exactly the bytes a client sends it:

```python
"""Print exactly the bytes a client sends: what anyone on the path could read."""
import socket

with socket.create_server(("127.0.0.1", 9000)) as srv:
    conn, addr = srv.accept()
    with conn:
        data = conn.recv(4096)
        print(data.decode())
        conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: close\r\n\r\nok")
```

With it running in one terminal, a login form submission over plain HTTP from another:

```console
$ curl -s -A "curl/8" -d "username=rosa&password=Sunflower42" http://127.0.0.1:9000/login
ok
```

The listener prints:

```text
POST /login HTTP/1.1
Host: 127.0.0.1:9000
User-Agent: curl/8
Accept: */*
Content-Length: 34
Content-Type: application/x-www-form-urlencoded

username=rosa&password=Sunflower42
```

The username and password are right there. A packet-capture tool such as Wireshark or tcpdump, run by anyone on the path, would see the same thing. This is why plaintext protocols such as HTTP, Telnet, FTP and unencrypted email have been replaced by encrypted ones. Over HTTPS, an observer sees only that you connected to a particular server, roughly how much data moved and when; the request, the headers, the cookies and the password are encrypted by TLS, the subject of Section 4.6.

## 3.7 Network defences

### Firewalls

A **firewall** decides which traffic may pass, based on rules. Firewalls come in several kinds.

- A **stateless packet filter** looks at each packet alone: source and destination address, port and protocol. It is fast but crude.
- A **stateful firewall** tracks connections, so it can allow replies to connections you started while blocking unsolicited inbound traffic. This is the baseline today, built into every operating system.
- A **next-generation firewall (NGFW)** also identifies applications and users, inspects content and can block known malicious sites.
- A **web application firewall (WAF)** sits in front of web applications and inspects HTTP requests for attacks such as injection. It is a useful extra layer, not a substitute for secure code.

Good rule sets follow the fail-safe principle from Chapter 2: deny everything, then allow only what is needed. Here is a complete host firewall for a small Linux web server, written for **nftables**, the standard Linux firewall framework:

```text
#!/usr/sbin/nft -f
# A default-deny host firewall for a small web server.
flush ruleset

table inet filter {
    chain input {
        type filter hook input priority 0; policy drop;   # deny by default

        iif "lo" accept                                    # local traffic
        ct state established,related accept                # replies to our own connections
        ct state invalid drop

        tcp dport { 80, 443 } accept                       # the website, from anywhere
        ip saddr 192.168.10.0/26 tcp dport 22 accept       # SSH only from the staff subnet
        icmp type echo-request limit rate 5/second accept  # allow ping, rate-limited
    }
    chain forward {
        type filter hook forward priority 0; policy drop;
    }
    chain output {
        type filter hook output priority 0; policy accept;
    }
}
```

Saved as `firewall.nft`, its syntax can be checked without applying it:

```console
$ nft -c -f firewall.nft && echo "syntax OK"
syntax OK
```

Read it line by line. The input policy is `drop`, so anything not explicitly allowed is discarded. Replies to connections the server itself made are allowed. The web ports are open to everyone, SSH only to the staff subnet from Section 3.2. The `inet` family means the rules apply to IPv4 and IPv6 alike, closing the IPv6 gap mentioned earlier. Applying a firewall to a remote server is a classic way to lock yourself out, so administrators test rules on a console connection or set a timer that reverts them.

One common misunderstanding: NAT on a home router hides internal addresses and blocks unsolicited inbound connections as a side effect, but it is not a security policy. It does nothing about malicious traffic your own devices start, such as malware calling home.

### Segmentation

A **flat network**, where every device can reach every other, lets one infected laptop reach the payroll server, the cameras and the backups. **Network segmentation** divides it into zones with controlled paths between them. On a local network this is usually done with **VLANs** (virtual LANs), which split one physical switch into several isolated networks, and firewall rules between them. A **DMZ** (demilitarised zone) is a segment for servers that must be reachable from the internet, such as a public web server, kept separate from the internal network so that a compromised web server does not give direct access inside. **Microsegmentation** takes the idea further, applying rules between individual workloads, and is a common building block of zero trust.

### VPNs

A **virtual private network (VPN)** creates an encrypted tunnel across an untrusted network. Site-to-site VPNs join offices. Remote-access VPNs connect staff to the company network. Common protocols are IPsec, WireGuard and TLS-based VPNs. A traditional VPN gives a connected user broad network access, which is exactly the implicit trust zero trust tries to remove, and VPN appliances themselves have been a favourite target for attackers because they face the internet and hold the keys to the network. Many organisations are moving to **zero trust network access (ZTNA)**, which grants a user access to specific applications rather than to the whole network. Consumer VPNs are a different thing: they hide your traffic from the local network and your provider, and show sites the VPN company’s address instead of yours, but they move trust to the VPN company rather than remove it.

### Intrusion detection and prevention

An **intrusion detection system (IDS)** watches traffic or host activity and raises alerts on signs of attack, using signatures of known attacks and models of normal behaviour. An **intrusion prevention system (IPS)** sits inline and can block what it detects. Open-source examples are Suricata, Snort and Zeek. Network monitoring is a large topic in the companion book on defensive security; for now, remember that encryption cuts both ways. TLS stops attackers reading your traffic, and it also stops network sensors reading attackers’ traffic, which pushes detection towards endpoints and logs.

## 3.8 Wireless networks

Wi-Fi broadcasts through walls to anyone in range, so it needs strong encryption. **WPA2** has been the baseline since 2006, and **WPA3**, introduced in 2018, improves it in two important ways: it resists offline password guessing (in WPA2-Personal, an attacker who captures a login handshake can try passwords against it at leisure) and its Enhanced Open mode encrypts even open café networks. The older WEP and WPA standards are broken and should never be used. Enterprise networks use WPA2- or WPA3-Enterprise, where each user authenticates individually through a server rather than sharing one password.

The main wireless threats are **rogue access points** (unauthorised devices plugged into the company network), **evil twins** (an attacker’s access point with the same name as a legitimate one, to capture logins and traffic), and weak shared passwords. Practical defences: WPA3 or at least WPA2 with a long passphrase, a separate guest network that cannot reach internal devices, and treating every public network as hostile, which in practice means relying on TLS for everything.

## 3.9 Worked example: segmenting a small office network

Return to the bakery from Chapter 1, which has grown to a second shop and an office. Today everything sits on one network: two staff laptops, the point-of-sale terminals, a network storage box holding accounts and recipes, four security cameras, a smart thermostat, and a Wi-Fi network whose password is printed on the counter for customers.

The problem is clear once you think like an attacker. A customer on the Wi-Fi can reach the storage box. The cameras run firmware last updated in 2021, and if one is compromised it can reach the laptops. The point-of-sale terminals, which process card payments, share a network with everything, which also puts the whole network in scope for card-industry compliance audits (Chapter 11).

The redesign uses the four /26 subnets computed in Section 3.2, each on its own VLAN, with firewall rules between them:

| Segment | Subnet | Devices | May reach | May not reach |
| --- | --- | --- | --- | --- |
| Staff | 192.168.10.0/26 | Laptops | Internet; storage box | Cameras’ management pages except from one admin laptop |
| Servers and payments | 192.168.10.64/26 | Storage box; point-of-sale terminals | Payment processor; backup service | Guests, cameras; anything not explicitly needed |
| Guests | 192.168.10.128/26 | Customer devices | Internet only | Every internal segment; other guest devices (client isolation) |
| Cameras and IoT | 192.168.10.192/26 | Cameras; thermostat | The camera vendor’s cloud service | Everything else |

Now a compromised camera can talk only to its vendor; a malicious customer sees nothing but the internet; and the payment systems sit in a small, tightly controlled zone. The cost is a business-grade router and switch that support VLANs, and an afternoon of configuration. Defence in depth still applies: the laptops keep their own host firewalls, because segmentation reduces how far an attacker can move but does not stop a phished laptop from being compromised.

## Exercises

1. At which OSI layer does each of these operate: (a) a switch forwarding frames; (b) a router forwarding packets; (c) a web application firewall; (d) a TCP SYN flood; (e) ARP spoofing?
2. Using Python’s `ipaddress` module, write a program that splits `10.20.0.0/22` into eight equal subnets and prints the first and last usable host of each.
3. A scan of a company’s public IP address shows ports 22, 443, 3389 and 6379 open. For each, say what service is probably behind it and whether it should be reachable from the internet.
4. Explain the difference between a closed port and a filtered port, in terms of what the scanner receives.
5. Why does a UDP-based protocol lend itself to amplification attacks while TCP-based protocols mostly do not?
6. Explain how ARP spoofing places an attacker in the middle of a conversation, and why HTTPS still protects the victim’s password.
7. Modify the nftables rule set in Section 3.7 so the server also accepts PostgreSQL connections on port 5432, but only from the servers subnet `192.168.10.64/26`. Check the syntax with `nft -c` if you have nftables available.
8. A coffee shop wants free Wi-Fi for customers and a network for its card terminals and staff tablet. Describe a segmentation plan and the Wi-Fi security settings you would choose.

## Key takeaways

- Networks are layered; each layer has its own attacks, and encryption at one layer protects everything above it.
- Know private address ranges, CIDR notation and common ports well enough to read rules, scans and logs at a glance.
- TCP’s handshake explains port states and SYN floods; UDP’s lack of a handshake explains amplification attacks.
- DNS and ARP trust whatever they hear, which enables spoofing and man-in-the-middle attacks. DNSSEC, encrypted DNS and switch protections help, and TLS makes intercepted traffic useless.
- Plaintext protocols expose passwords to anyone on the path.
- Default-deny firewalls, segmentation, careful use of VPNs and modern Wi-Fi security limit both entry and movement.
