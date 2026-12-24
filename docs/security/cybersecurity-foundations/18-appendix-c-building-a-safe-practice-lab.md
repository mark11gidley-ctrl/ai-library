# Appendix C: Building a safe practice lab


Everything in this book’s hands-on sections runs on your own computer against 127.0.0.1. When you want to go further, build a lab you own and that cannot harm anyone else.

## What you need

- A computer with at least 16 GB of memory and 100 GB of free disk space; 32 GB makes running several virtual machines comfortable.
- A hypervisor: VirtualBox (free, Windows, macOS and Linux), VMware Workstation Pro (free for personal use since 2024), UTM on Apple silicon Macs, or KVM with virt-manager on Linux.
- Docker or Podman, for running single applications in containers.
- Python 3.12 or newer, with a virtual environment per project (`python3 -m venv .venv`).

## A starter layout

1. **Attacker / analyst machine:** a Linux virtual machine (Ubuntu, Debian or a security distribution such as Kali Linux) with Wireshark, nmap and Python.
2. **Target machines:** deliberately vulnerable systems that exist for practice. Good choices are OWASP Juice Shop (a modern vulnerable web shop, runs as a container), DVWA (Damn Vulnerable Web Application), and Metasploitable 2 or 3 (vulnerable operating systems). For defensive practice, a Windows evaluation virtual machine and a free SIEM such as Wazuh or Elastic Security let you generate and analyse realistic logs.
3. **Network:** put the attacker and targets on a host-only or internal network in the hypervisor, so they can reach each other but not your home network or the internet. Never expose vulnerable machines to the internet: they will be compromised by automated scanners within hours.

Run Juice Shop bound to your own machine only:

```bash
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

Then open `http://127.0.0.1:3000`. The `127.0.0.1:` prefix matters: without it, Docker publishes the port on every network interface.

## Lab rules

- Only test systems you own or have written permission to test. Your lab is yours; your employer’s network, your school’s Wi-Fi and a website you use are not.
- Take a snapshot of each virtual machine before you start, so you can roll back.
- Do not reuse real passwords, real personal data or company data in the lab.
- Download vulnerable images and tools only from their official project pages.
- Shut targets down when you are finished.

## Legal practice platforms

Online platforms provide hosted, legal targets: TryHackMe and Hack The Box (guided rooms and machines), PortSwigger Web Security Academy (free, excellent web security labs), OverTheWire (command-line wargames), picoCTF (beginner capture-the-flag challenges) and CyberDefenders or Blue Team Labs Online (defensive investigations). Each has its own rules of engagement; read and follow them.
