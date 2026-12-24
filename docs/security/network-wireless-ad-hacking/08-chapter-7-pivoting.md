# Chapter 7: Pivoting


A network is rarely flat. You land on one machine — a foothold — and the things you actually want are on segments you cannot reach directly, behind firewalls that only let the foothold through. **Pivoting** is using that foothold as a stepping stone to reach what is beyond it. It is the skill that turns a single compromised host into access across a whole network, and it is exactly what segmentation (Chapter 4's defence) is meant to slow down.

## 7.1 Why pivoting exists

Recall the lab layout. Suppose Kali (10.10.0.50) compromises `files01` (10.10.0.30), and there is a second segment — a "server" VLAN on `10.10.1.0/24` — that only `files01` can reach, holding a database at `10.10.1.9`. Kali cannot route to `10.10.1.9` directly; the firewall drops it. But `files01` can. Pivoting means sending Kali's traffic *through* `files01` so that, from the database's point of view, the connection comes from the allowed host.

Build this in the lab by giving `files01` a second NIC on a new `lab-net-2` (10.10.1.0/24) with a target on it, and firewalling so Kali cannot reach `lab-net-2` directly. Now you have a real pivot to practise against.

## 7.2 The mechanism, in miniature

Every pivot is some form of relay: accept a connection here, pass its bytes to there, pass the answers back. A minimal local forwarder makes the plumbing concrete (run output below): it listens on one port and splices each connection to another, copying bytes both ways.

```python
def pipe(a, b):
    while True:
        d = a.recv(4096)
        if not d: break
        b.sendall(d)

def forwarder(listen_port, target_host, target_port):
    s = socket.socket(); s.bind(("127.0.0.1", listen_port)); s.listen(1)
    client, _ = s.accept()
    upstream = socket.socket(); upstream.connect((target_host, target_port))
    threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
    pipe(upstream, client)
```

With an "internal" service on port 9100 and the forwarder on 9000, a client that connects to 9000 reaches the internal service transparently:

```
internal-service saw: hello through the pivot
```

That is real, run output. A forwarder on the foothold does the same across segments: Kali connects to `files01`, and `files01` relays to `10.10.1.9`. Real pivots use hardened, encrypted versions of this, but the idea is exactly the three lines of `pipe`.

## 7.3 SSH tunnels: the everyday pivot

If the foothold runs SSH (or you can SSH into it), you get pivoting for free, encrypted, with no extra tools. Three forms:

**Local forward (`-L`)** — expose one remote service on your own machine:

```
kali> ssh -L 9000:10.10.1.9:5432 user@10.10.0.30
# now localhost:9000 on Kali reaches the database at 10.10.1.9:5432 via files01
```

**Dynamic forward (`-D`)** — a SOCKS proxy that reaches *anything* the foothold can:

```
kali> ssh -D 1080 user@10.10.0.30
# localhost:1080 is now a SOCKS proxy into files01's networks
```

**Remote forward (`-R`)** — bring a service on the foothold's network back to a listener, useful when the foothold cannot accept inbound connections but can dial out.

**not run** (no SSH server in the writing sandbox), but these are the exact commands, and the `-L`/`-D` forms are what you will use most.

## 7.4 proxychains: dragging other tools through the tunnel

A SOCKS proxy is only useful if your tools use it. `proxychains` forces any program's connections through a SOCKS proxy. Point it at the `-D 1080` tunnel and your scanners and clients now operate from the foothold's vantage point:

```
kali> echo "socks5 127.0.0.1 1080" | sudo tee -a /etc/proxychains4.conf
kali> proxychains nmap -sT -Pn -p 5432 10.10.1.9
kali> proxychains netexec smb 10.10.1.0/24
```

**not run.** Two practical notes. Proxychains needs TCP connect scans (`-sT`) and `-Pn`, because a SOCKS proxy cannot carry raw SYN packets or ICMP ping. And it is slow — tunnelled scans crawl — so scan narrowly once you are pivoting.

## 7.5 Purpose-built pivots

Beyond SSH, dedicated tools make multi-hop pivoting manageable:

- **Chisel** — a single Go binary that builds an encrypted TCP/SOCKS tunnel over HTTP, handy when only web ports are allowed outbound.
- **Ligolo-ng** — creates a virtual network interface on the attacker box so the remote network appears as ordinary routes; widely liked because your tools need no proxychains wrapper.
- **Metasploit's `autoroute`/`socks_proxy`** — if your foothold is a Meterpreter session, these add routes through it and expose a SOCKS proxy to the rest of the framework.

These are lab-and-engagement tools; use them against your own segments. The principle is identical to Section 7.2 — relay bytes across a boundary — wrapped in encryption, multiplexing and convenience.

## 7.6 Double pivots

Real networks nest. You pivot through `files01` into `10.10.1.0/24`, compromise `10.10.1.9`, and find *it* can reach a third segment `10.10.2.0/24`. Now you chain: a tunnel through the first foothold, and a second tunnel through the second, so traffic flows Kali → files01 → 10.10.1.9 → 10.10.2.x. Tools like Ligolo-ng and Chisel are popular precisely because they keep multi-hop chains from becoming unmanageable. In the lab, add a third segment and practise the chain once; it cements the mental model that each hop only needs to reach the next.

## 7.7 Detect and defend

**Detect.** A pivot makes a host behave unlike itself. A workstation or file server suddenly initiating many outbound connections to a new subnet, long-lived encrypted sessions to odd ports, SSH where SSH is not normal, or a server that starts port-scanning its neighbours — all are anomalies that flow monitoring and EDR flag. Tunnelling tools over HTTP (Chisel) show as unusually long, high-volume "web" sessions to a single endpoint. Internal east-west scanning from a server is a strong signal, which is why Chapter 4's advice to watch east-west traffic matters here too.

**Defend.** Pivoting lives or dies on reachability, so the defence is **segmentation**:

- Put sensitive systems on their own VLANs/subnets with firewall rules that permit only the specific flows they need, denying the rest by default. A foothold that can only reach three ports on two hosts is a poor pivot.
- Apply **host-based firewalls** so that even within a segment, machines accept only expected connections — this blunts lateral movement between peers.
- Use a **tiered administration** model (Chapter 16) so that compromising a workstation does not hand over credentials that work on servers.
- Monitor and restrict outbound traffic (egress filtering); a foothold that cannot dial out cannot easily build a reverse tunnel.

The theme of Part II closes here: scanning, enumeration, MITM and pivoting are all amplified by flat, permissive, over-sharing networks, and all blunted by segmentation, least privilege, encryption and watching the traffic that crosses internal boundaries.

## Exercises

1. Run the Section 7.2 forwarder locally and confirm a client hitting the listen port reaches the "internal" service. Add a second forwarder in front of the first and convince yourself a two-hop chain still works.
2. In the lab, build `lab-net-2` behind `files01` with a service Kali cannot reach directly. Use `ssh -L` to reach it from Kali, and confirm Kali cannot reach it without the tunnel.
3. Set up `ssh -D 1080` and use `proxychains` to `netexec smb` the hidden segment. Why must you use `-sT -Pn` with nmap through the proxy?
4. From `files01`'s logs or a flow monitor, describe what the pivot looked like to a defender watching that host.

## Solutions

1. The single forwarder relays the client to the internal service (the run output). Chaining a second forwarder in front — client → fwd A → fwd B → service — still works because each stage only cares about copying bytes to the next; this is exactly why multi-hop pivots are possible.
2. Before the tunnel, a direct connection from Kali to the hidden service times out (the firewall drops it). With `ssh -L 9000:<hidden>:<port> user@files01`, `localhost:9000` on Kali reaches it, because the traffic now originates from `files01`, which is allowed.
3. A SOCKS proxy relays established TCP connections; it cannot send raw SYN packets (so `-sS` fails) or ICMP echo (so host discovery fails). `-sT` uses full TCP connects that the proxy can carry, and `-Pn` skips ping so nmap does not discard the host as "down".
4. The defender sees `files01` — a file server — suddenly making outbound connections into a new subnet and possibly scanning it, plus an unusual long-lived SSH session inbound from a workstation. Servers that start acting like scanners are a classic lateral-movement signature.

---

# Part III — The air

> **Read this before Part III.** Every wireless technique in these chapters is shown against **your own access point** — a router you own and control, ideally a dedicated test AP on the isolated lab. Putting a wireless card into monitor mode and capturing frames sweeps up whatever is in the air around you, and capturing or attacking a network you do not own breaks interception and computer-misuse law even if you never connect to it (Section 1.3). "My own AP" is not a suggestion; it is the line that keeps this lawful.
