# Chapter 3: Networks the way attackers see them


You cannot attack what you do not understand. This chapter is a fast refresher on TCP/IP networking, but told from the attacker's side: for each layer, what it is, and what about it an attacker leans on. If you know networking well, skim it for the "why an attacker cares" notes. If you do not, read it carefully, because everything in Part II is an abuse of something here.

## 3.1 The layered model, briefly

Networking is built in layers so that each can change without disturbing the others. The textbook OSI model has seven; in practice four TCP/IP layers do the explaining:

| Layer | Job | Addresses | Attacker's interest |
| --- | --- | --- | --- |
| Link (Ethernet, Wi-Fi) | Move frames on the local segment | MAC addresses | ARP spoofing, rogue APs, VLAN hopping |
| Internet (IP) | Route packets across networks | IP addresses | Scanning, spoofing, routing tricks |
| Transport (TCP, UDP) | Deliver to the right program, reliably or not | Port numbers | Port scanning, session attacks |
| Application (HTTP, SMB, DNS, Kerberos…) | The actual service | Names, URLs | Enumeration, protocol attacks, credential theft |

Data is wrapped as it goes down the stack — a Kerberos message sits inside a TCP segment, inside an IP packet, inside an Ethernet frame — and unwrapped on the way up. An attacker picks the layer that gives them the leverage they need.

## 3.2 The link layer: MAC addresses and switches

On a local segment, machines are identified by 48-bit **MAC addresses** burned into (or set on) each network interface. An Ethernet **switch** learns which MAC lives on which physical port and forwards frames only to the right port. This is why you cannot simply plug in and see everyone's traffic on a modern switched network — the switch does not send you frames that are not yours.

Attackers care because the switch's helpfulness can be turned against it. The switch's MAC-to-port table is built from what it sees, and the mechanism that maps IP addresses to MAC addresses, **ARP**, has no authentication at all. That gap is Chapter 6.

## 3.3 ARP: the trust that isn't there

When `10.10.0.50` wants to send to `10.10.0.40` on the same network, it needs the target's MAC address. It broadcasts an **ARP request**: "who has 10.10.0.40? tell 10.10.0.50." The owner replies with its MAC, and the sender caches that mapping.

The fatal design feature: a host will generally accept and cache an ARP reply even if it never asked, and will believe whoever answers. Nothing proves that the machine claiming to own `10.10.0.40` actually does. An attacker who answers first, or answers at all, can poison every machine's idea of who is who. We build this carefully, from bytes up, in Chapter 6.

## 3.4 The internet layer: IP addresses and subnets

**IP addresses** identify hosts across networks. IPv4 writes them as four bytes, `10.10.0.40`. A **subnet mask** or CIDR suffix splits the address into a network part and a host part: `10.10.0.0/24` means the first 24 bits are the network, leaving 8 bits — 254 usable hosts — on that segment. Hosts on the same subnet talk directly over the link layer; to reach another subnet they send to a **router** (the default gateway).

Attackers care because the subnet defines the local attack surface. Everything on your `/24` is one ARP spoof away; everything beyond it is reached by routing, which is the pivoting problem of Chapter 7. Reading a subnet correctly is the first skill of scanning, so here is the arithmetic, run:

```python
import ipaddress
net = ipaddress.ip_network("10.10.0.0/24")
hosts = list(net.hosts())
print("network ", net.network_address)
print("broadcast", net.broadcast_address)
print("usable   ", hosts[0], "...", hosts[-1], f"({len(hosts)} hosts)")
# A /30 point-to-point link: how many usable hosts?
p2p = ipaddress.ip_network("10.10.9.0/30")
print("/30 usable:", [str(h) for h in p2p.hosts()])
```

Output (run):

```
network  10.10.0.0
broadcast 10.10.0.255
usable   10.10.0.1 ... 10.10.0.254 (254 hosts)
/30 usable: ['10.10.9.1', '10.10.9.2']
```

That second line matters on real engagements: a `/30` holds exactly two usable addresses, the classic router-to-router link, and recognising masks on sight stops you wasting a scan on addresses that cannot exist.

## 3.5 The transport layer: ports, TCP and UDP

A single host runs many services, so the transport layer adds **port numbers** to say which program a packet is for. A web server listens on TCP 443; SMB on TCP 445; Kerberos on 88; LDAP on 389. The combination of IP address and port is a socket, and it is what a scanner probes.

**TCP** is connection-oriented and reliable. It opens with a three-way handshake: the client sends `SYN`, the server replies `SYN-ACK`, the client finishes with `ACK`. That handshake is the heart of port scanning. A full connect scan completes it; a SYN ("half-open") scan sends the `SYN`, reads the server's answer, and tears down before completing — `SYN-ACK` means the port is open, `RST` means closed. **UDP** is connectionless and gives no handshake, which is why UDP scanning is slower and less certain: silence can mean "open" or "your packet was dropped".

**UDP** carries some of the juiciest services for an attacker anyway — DNS (53), SNMP (161), and the Windows name services — precisely because they are easy to overlook.

## 3.6 The application layer: the services that matter here

Up at the top are the protocols this book spends most of its time on. A quick orientation, with the ports you will scan for:

- **DNS (53)** maps names to addresses. In a Windows domain it also publishes *where the services are*: the SRV records that tell a client which host is the domain controller. Attackers read DNS to map the domain without touching a single host aggressively.
- **SMB (445)** is Windows file sharing and far more — it carries authentication, remote administration and inter-process communication. It is the workhorse of Windows lateral movement.
- **LDAP (389/636)** is how you query Active Directory's database. Enumeration (Chapter 12) is mostly LDAP.
- **Kerberos (88)** is the domain's authentication protocol, and the target of Chapter 13.
- **DHCP (67/68)** hands out IP addresses to machines as they join. An attacker who controls DHCP controls each new host's gateway and DNS, which is a man-in-the-middle position by configuration.
- **SNMP (161)**, **NFS (2049)**, **SMTP (25)**, **SSH (22)**, **RDP (3389)** and the web ports round out what you will routinely find and enumerate.

## 3.7 A packet, start to finish

Tie it together with one request. `ws01` (10.10.0.20) asks the domain controller for a Kerberos ticket.

1. `ws01` needs `dc01`'s address. DNS (application) resolves `dc01.lab.local` → `10.10.0.10`.
2. The Kerberos message (application) is placed in a TCP segment (transport) addressed to port 88.
3. The segment goes in an IP packet (internet) from 10.10.0.20 to 10.10.0.10.
4. Since both are on `10.10.0.0/24`, `ws01` uses ARP (link) to find `dc01`'s MAC, then sends the Ethernet frame straight to it through the switch.

An attacker can attack this at every step: poison the DNS answer, poison the ARP mapping to sit in the middle, read or relay the Kerberos message, or attack the Kerberos protocol itself. The rest of the book is, in a sense, a tour down and back up this stack.

## Exercises

1. For `172.16.5.0/24`, give the network address, broadcast address, and the first and last usable host. Check yourself with the Python in Section 3.4.
2. A host at `10.10.0.20/24` wants to reach `10.10.3.9`. Same subnet or different? What does the host do first in each case?
3. Explain why a SYN scan can tell "open" from "closed" without completing a TCP connection.
4. Name the port and transport for DNS, SMB, LDAP, Kerberos and RDP from memory, then check them.

## Solutions

1. Network `172.16.5.0`, broadcast `172.16.5.255`, usable `172.16.5.1` to `172.16.5.254`. The `/24` always gives 254 usable hosts.
2. Different subnet (`10.10.3.x` is not in `10.10.0.0/24`). For a same-subnet target the host would ARP for the target directly; for this different-subnet target it ARPs for the **default gateway** and sends the packet there to be routed.
3. The server's response to a lone `SYN` is diagnostic: `SYN-ACK` means a service is listening (open), `RST` means nothing is listening (closed). The scanner learns the state from that first reply and sends a `RST` instead of the final `ACK`, so no full connection is ever established.
4. DNS 53/UDP (and 53/TCP for large answers and zone transfers), SMB 445/TCP, LDAP 389/TCP (636/TCP for LDAPS), Kerberos 88/TCP and UDP, RDP 3389/TCP.

---

# Part II — The wired network
