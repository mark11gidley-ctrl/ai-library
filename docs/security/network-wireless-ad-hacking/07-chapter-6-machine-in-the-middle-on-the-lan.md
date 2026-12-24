# Chapter 6: Machine-in-the-middle on the LAN


A machine-in-the-middle (MITM) attack puts the attacker between two parties so their traffic flows through the attacker's machine. On a switched LAN the classic route in is **ARP spoofing**, which abuses the trust gap from Section 3.3. This chapter explains exactly how it works, down to the bytes, so you understand it and — more importantly — can detect and stop it. It does not hand you a point-and-shoot tool, because the goal is comprehension and defence, not a weapon; the lab exercises use the standard, well-known tools under your own control.

## 6.1 The idea

Two machines on a switch, `ws01` (10.10.0.20) and the gateway (10.10.0.1), talk to each other via the switch, which sends each one only its own frames. The attacker wants to see that traffic. ARP has no authentication, so the attacker sends:

- to `ws01`, an ARP reply saying "10.10.0.1 is at **the attacker's** MAC";
- to the gateway, an ARP reply saying "10.10.0.20 is at **the attacker's** MAC".

Both victims update their ARP caches and start sending the other's traffic to the attacker. If the attacker enables IP forwarding and passes the frames along to the real destination, neither victim notices anything beyond a tiny extra hop — and the attacker reads (and could alter) everything in between. If the attacker does *not* forward, it is a denial of service instead.

## 6.2 The frame, exactly

An ARP-spoofing tool sends a 42-byte frame: a 14-byte Ethernet header and a 28-byte ARP message. Building one from bytes (run output below) shows there is no magic and no secret — just fields anyone can fill in.

```python
import struct
def mac(m): return bytes(int(b,16) for b in m.split(":"))
def ip(i):  return bytes(int(o) for o in i.split("."))

def build_arp(op, src_mac, src_ip, dst_mac, dst_ip):
    eth = mac(dst_mac) + mac(src_mac) + struct.pack("!H", 0x0806)      # ethertype ARP
    arp = struct.pack("!HHBBH", 1, 0x0800, 6, 4, op)                  # hw/proto types, lens, op
    arp += mac(src_mac) + ip(src_ip) + mac(dst_mac) + ip(dst_ip)
    return eth + arp

# op=2 is an ARP *reply*; this one lies that 10.10.0.1 is at the attacker's MAC
frame = build_arp(2, "de:ad:be:ef:00:01", "10.10.0.1",
                     "00:0c:29:11:22:33", "10.10.0.20")
print("frame length:", len(frame), "bytes")
print("hex:", frame.hex())
```

Run output:

```
frame length: 42 bytes
hex: 000c29112233deadbeef000108060001080006040002deadbeef00010a0a0001000c291122330a0a0014
ARP opcode in frame: 2 (1=request, 2=reply)
```

The dangerous field is the ARP *sender* pair near the middle: `deadbeef0001` (the attacker's MAC) paired with `0a0a0001` (10.10.0.1, the gateway's IP). The frame claims the gateway's address belongs to the attacker's card. Nothing in ARP lets `ws01` tell this reply from a true one. That single missing check is the whole vulnerability.

Building the frame is legal and instructive. **Spraying it continuously at machines to redirect their traffic is the attack, and it belongs only in your lab, against your own VMs.** We stop at the structure; the lab exercise uses a maintained tool so you are not running home-grown packet code at other people's machines.

## 6.3 Doing it safely in the lab

In the lab, the standard tools are `ettercap`, `bettercap` and `arpspoof` (from `dsniff`). A typical lab run with `bettercap` between `ws01` and the gateway:

```
kali> sudo sysctl -w net.ipv4.ip_forward=1        # forward, so it's MITM not DoS
kali> sudo bettercap -iface eth0
> set arp.spoof.targets 10.10.0.20
> arp.spoof on
> net.sniff on
```

**not run** (no interface/tool in the writing sandbox). With both victims poisoned and forwarding on, `net.sniff` shows their plaintext traffic passing through. Point it only at lab VMs you own.

## 6.4 What MITM does and does not get you

This is the part beginners overestimate. A machine-in-the-middle position lets you read and modify traffic that is not protected end-to-end. In 2026 most important traffic *is* protected: HTTPS, SSH, modern SMB and LDAPS are encrypted and authenticated, so sitting in the middle gets you ciphertext, not passwords. What MITM still yields:

- **Plaintext protocols** that remain: some internal HTTP, FTP, Telnet, SNMP, legacy database and mail connections.
- **Metadata**: who talks to whom, when, how much — useful for mapping.
- **Downgrade and poisoning opportunities**: not decrypting TLS, but capturing authentication material from protocols that leak it. The most important of these in a Windows network is name-resolution poisoning, below, which feeds the NTLM attacks in Chapter 14.

Trying to break TLS in the middle means presenting a forged certificate, which a correctly configured client rejects with a loud warning. That is a social-engineering and misconfiguration problem, not a cryptographic one, and it is out of scope here.

## 6.5 The cousin that matters more: LLMNR/NBT-NS poisoning

Windows has a bad habit: when DNS fails to resolve a name, clients fall back to broadcast name resolution (LLMNR and NBT-NS) that asks the *whole local segment* "does anyone know where `fileserver` is?" An attacker on the segment simply answers "yes, it's me". The victim then tries to authenticate to the attacker, handing over an NTLMv2 challenge-response that can be cracked offline or relayed. The tool is `responder`:

```
kali> sudo responder -I eth0
```

**not run.** This is a MITM-family attack by *answering a question nobody should broadcast*, and it is one of the most productive moves in real Windows networks. We pick it up properly in Chapter 14, because what you do with the captured hash is a Kerberos/NTLM story.

## 6.6 Detect and defend

**Detect.** ARP spoofing has clear signatures: a MAC address suddenly claiming an IP it did not have, the *same* MAC answering for several IPs (the attacker impersonating gateway and victims at once), and a flood of unsolicited ARP replies. Tools built for this — `arpwatch`, Zeek's ARP analyser, and most managed switches' "dynamic ARP inspection" logs — alert on a changed IP→MAC binding. On a single host you can watch your own ARP table: if the gateway's MAC changes, be suspicious. For LLMNR/NBT-NS poisoning, the tell is a host answering LLMNR/NBT-NS queries that is not a legitimate server, and `responder`-style replies to names that do not exist.

**Defend.** The structural fixes are at the switch and in configuration:

- **Dynamic ARP Inspection (DAI)** with **DHCP snooping** on managed switches drops ARP replies that do not match the switch's trusted DHCP-learned bindings. This kills classic ARP spoofing on the wire.
- **Port security** limits how many MACs a port may use and can shut a port that misbehaves.
- **Static ARP entries** for critical hosts (gateways, DCs) on sensitive machines stop those bindings being overwritten.
- **Disable LLMNR and NBT-NS** by Group Policy so clients stop broadcasting name queries at all — this single change removes `responder`'s best trick across the whole domain.
- **Encrypt everything end-to-end** so that even a successful MITM yields ciphertext: HTTPS internally, LDAPS not LDAP, SMB signing and encryption, SSH not Telnet.

Notice how many of these you already met as enumeration defences. Defence compounds: SMB signing stops relay, encryption neuters sniffing, and disabling LLMNR removes a whole attack class.

## Exercises

1. Run the Section 6.2 code and identify, in the hex, the two bytes that hold the ARP opcode and the four bytes that hold the spoofed sender IP. Change the opcode to a request (1) and re-read the frame.
2. In the lab, with a snapshot taken first, use `bettercap` or `arpspoof` to put Kali between `ws01` and the gateway with forwarding **on**. Confirm `ws01` still has connectivity, then with forwarding **off** observe the denial of service. Roll back the snapshot.
3. On `ws01`, record the gateway's MAC in the ARP table (`arp -a`) before and during the attack. What changed, and how would a monitoring tool catch it?
4. Enable (or simulate) Dynamic ARP Inspection or set a static ARP entry for the gateway on `ws01`, then repeat the attack. What happens?

## Solutions

1. The opcode is the two bytes at offset 20–21 of the frame (`0002` in the reply); the spoofed sender IP `0a0a0001` (10.10.0.1) follows the sender MAC in the ARP body. Setting the opcode to `0001` makes it an ARP *request*; spoofers often use requests too, because many hosts cache the sender of a request as readily as a reply.
2. With forwarding on, `ws01` browses normally while Kali sees the traffic — a true MITM. With forwarding off, `ws01` loses connectivity because its packets to the "gateway" arrive at Kali and go nowhere. This is why a careless spoof is really a DoS.
3. During the attack, the gateway's entry in `ws01`'s `arp -a` shows the **attacker's** MAC instead of the router's. A monitor like `arpwatch` sees the IP→MAC binding change and the attacker's MAC answering for multiple IPs, and alarms on both.
4. With a static ARP entry for the gateway, `ws01` ignores the spoofed replies and keeps the correct binding, so the MITM fails for that host. With DAI on the switch, the spoofed replies are dropped before they reach anyone, and the attacker's port may be shut down — the attack fails network-wide. This is the difference between a host fix and a fabric fix.
