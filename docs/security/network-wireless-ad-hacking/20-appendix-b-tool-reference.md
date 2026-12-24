# Appendix B: Tool reference


What each tool is for and where it comes from. Install the offensive tools from Kali's repositories or the official project; they are legitimate security software, to be used only within authorised scope.

**Discovery and enumeration**

- **Nmap** (nmap.org) — host discovery, port scanning, version/OS detection, and the NSE scripting engine.
- **netexec** (the maintained successor to CrackMapExec) — swiss-army enumeration and auth testing across SMB/LDAP/WinRM/MSSQL.
- **enum4linux-ng** — SMB/Windows enumeration wrapper.
- **ldapsearch** (OpenLDAP) — raw LDAP queries.
- **snmpwalk / onesixtyone** — SNMP enumeration and community-string discovery.

**Traffic and MITM**

- **tcpdump / Wireshark / tshark** — packet capture and analysis.
- **bettercap / ettercap / arpspoof (dsniff)** — LAN MITM frameworks for lab use.
- **Responder** — LLMNR/NBT-NS/mDNS poisoner and credential capturer.

**Wireless** (use only against your own AP)

- **aircrack-ng suite** (airmon-ng, airodump-ng, aireplay-ng, aircrack-ng) — monitor mode, capture, deauth, crack.
- **hcxdumptool / hcxtools** — PMKID capture and conversion.
- **Kismet** — wireless detection and WIDS.

**Cracking**

- **hashcat** (GPU) and **John the Ripper** — offline password/hash cracking. Modes used here: 22000 (WPA), 13100 (Kerberoast), 18200 (AS-REP), 5600 (NTLMv2).

**Active Directory**

- **Impacket** (GetUserSPNs, GetNPUsers, secretsdump, ntlmrelayx, psexec, wmiexec) — the Python Swiss army knife for Windows protocols.
- **BloodHound / SharpHound / bloodhound-python** — AD attack-path graphing.
- **kerbrute** — fast Kerberos pre-auth username enumeration and spraying.
- **mimikatz** — Windows credential extraction (used in the lab to understand credential theft and its detection).

**Pivoting**

- **chisel, ligolo-ng, proxychains**, and Metasploit's routing — tunnelling and pivoting.

**Platforms for legal practice:** Hack The Box, TryHackMe, VulnHub, PortSwigger Web Security Academy, and bug-bounty programs on HackerOne/Bugcrowd/Intigriti (within each program's published scope).
