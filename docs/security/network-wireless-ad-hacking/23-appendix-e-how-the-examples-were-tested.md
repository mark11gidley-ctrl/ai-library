# Appendix E: How the examples were tested


All runnable examples were executed on 23 December 2026 in a Linux sandbox running Python 3.13.18, with the `cryptography`/`hashlib` standard facilities. The sandbox is a plain machine with none of the offensive tooling installed, which is why the split below is as it is. Hashes, keys and derived values in the text are the exact outputs of that run; several are checked against published test vectors so you can reproduce them.

**Run and checked against published vectors:**

- WPA2 PMK via PBKDF2-HMAC-SHA1 (4096 iterations), checked against the IEEE 802.11 test vector `password`/`IEEE` → `f42c6f…10a12e` (Chapter 9).
- MD4 / NTLM hash, pure-Python MD4 checked against RFC 1320 (`md4('')` and `md4('abc')`) and the standard empty-password NT hash `31d6…089c0` (Chapters 13, 14).

**Run (self-consistent demonstrations):**

- Subnet arithmetic with Python's `ipaddress` (Chapter 3).
- TCP banner grabbing against two local stand-in services greeting as SMTP and SSH (Chapter 5). The demonstration launches the fake services on localhost and reads their banners; nothing external was contacted.
- A multi-host port-and-banner sweeper (shown, intended to be run against your own lab).
- Byte-level ARP frame construction, 42 bytes, with the opcode decoded back out (Chapter 6).
- A local TCP port-forwarder demonstrating the pivot mechanism, splicing a client to a local "internal" service (Chapter 7).
- The full WPA2 key chain: PMK → PTK (PRF-512) → KCK → MIC, including the demonstration that a wrong passphrase yields a non-matching MIC (Chapter 9).
- A breadth-first shortest-path search over a small hand-built AD graph, reproducing BloodHound's path idea (Chapter 12).
- The RC4-HMAC Kerberos key shown to equal the account's NT hash (Chapter 13).
- Password-spray lockout arithmetic (Chapter 14).

**Not run (written to match official documentation and real tool behaviour as of December 2026, and marked *not run* in the text):**

- Everything driving a security tool against a live host, domain or access point: `nmap`, `tcpdump`, `netexec`, `enum4linux-ng`, `ldapsearch`, `snmpwalk`, `bettercap`/`responder`, the `aircrack-ng` suite, `hcxdumptool`, `hashcat`, `aircrack-ng`, Impacket (`GetUserSPNs`, `GetNPUsers`, `secretsdump`, `ntlmrelayx`, `psexec`), `bloodhound-python`/`SharpHound`, `kerbrute`, `mimikatz`, `chisel`/`ligolo-ng`/`proxychains`.
- Everything needing a running Windows domain, a wireless card in monitor mode, or multiple networked machines.

Tool output shown for the *not run* items is representative of the shape and fields real tools produce; exact values will differ on your lab. The computed outputs for the *run* items are exact and reproducible.

> **A closing word.** You now hold techniques that can take a network apart. The whole book has pointed at one discipline: use them only where you are authorised, in your own lab or with written permission, and spend as much effort on the detection and defence beside each attack as on the attack itself. The best people in this field are the ones who can break in *and* make sure no one else can. Go be one of those.
