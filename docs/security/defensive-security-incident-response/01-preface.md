# Preface


Attackers only need to find one way in. Defenders need to make every way in harder, notice quickly when someone gets through, and recover with as little damage as possible. This book is about that second job: the daily, practical work of a blue team.

## Who this book is for

This book is for three kinds of reader:

- **New security analysts and engineers** who want a structured path through hardening, monitoring, detection and incident response.
- **System administrators, developers and cloud engineers** who are now responsible for security on top of their main job.
- **Students and career changers** building a home lab and preparing for a first role in a security operations centre (SOC).

You should be comfortable on the command line, know basic networking (IP addresses, ports, TCP and UDP, DNS) and be able to read simple Python. The companion book *Cybersecurity Foundations* covers those basics, along with the core ideas of confidentiality, integrity and availability, cryptography and authentication. This book assumes them and builds on top.

## What you will learn

The chapters follow the life of a defensive program, from preventing attacks to seeing them, reducing exposure, responding and practising.

| Part | Chapters | Question it answers |
| --- | --- | --- |
| I. Building defenses | 1 to 4 | What are we protecting, and how do we harden hosts, identities and networks? |
| II. Seeing attacks | 5 to 8 | What should we log, how do we turn logs into alerts, and how do we hunt for what alerts miss? |
| III. Reducing exposure | 9 to 11 | How do we manage vulnerabilities, build secure software and defend cloud and containers? |
| IV. Responding | 12 to 14 | What do we do when something goes wrong, and how do we collect evidence properly? |
| V. Practice | 15 to 16 | How do we build a lab to practise in, and how do we run a defensive program over time? |

## How to use this book

Read Part I first; the later parts assume a hardened, logged environment. After that, the parts can be read in any order. Incident responders may want to jump to Part IV early and come back.

Every chapter has the same shape: an opening summary, the main material, at least one worked example, a short list of key points and a set of exercises. Exercises are graded: **(E)** easy, **(M)** medium, **(H)** hard or open-ended. Appendix A gives worked solutions or solution outlines for all of them. Appendix B is a glossary, Appendix C lists references, and Appendix D explains how every example was tested.

## A word on ethics and law

Everything in this book is defensive. Even so, some exercises involve running attack simulations in a lab so you can check that your detections work. Only ever run these on systems you own or have written permission to test. Monitoring also raises privacy duties: log what you need for security, protect it, and follow your organisation's policies and local law on employee monitoring and data retention.

## How the examples were tested

Commands, configuration files, detection rules and scripts in this book were run before publication on Ubuntu 24.04 (x86-64) with Python 3.13, Suricata 7.0.3, OpenSSH 9.6, nftables 1.0.9, sigma-cli 4.2 with pySigma 2.5 and its Splunk and Elasticsearch backends, yara-python 4.5 and Lynis 3.0.9. Output shown under a listing is real output from those runs. Some material cannot run on a Linux test machine, such as Windows Group Policy, PowerShell event-log queries and cloud console settings. Those listings are marked as **not run here** and follow vendor documentation; check them on a test system before production. Appendix D lists every example and how it was checked.

## Companion books

This is book 2 of the security set in this library. The other security books are:

- *Cybersecurity Foundations* covers the concepts, cryptography, networking and threat landscape this book builds on.
- *Ethical Hacking and Penetration Testing*, *Web Application Hacking and Bug Bounty*, *Network, Wireless and Active Directory Hacking* and *CTF and Reverse Engineering* cover the attacker's side. Reading them makes you a better defender: you cannot detect what you do not understand.

From the coding set, *Git, the Command Line and Developer Tools* and *How Computers Work: A Practical Guide Through C* are useful background for Chapters 2, 10 and 14.
