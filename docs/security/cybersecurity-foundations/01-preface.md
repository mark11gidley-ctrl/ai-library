# Preface


This book explains how computer systems are attacked and how they are defended, from first principles, so that every later topic in security has somewhere to stand. It covers the threat landscape, the core principles defenders reason with, networking, cryptography, identity, operating systems, web applications and the cloud, then shows how real attacks unfold, how organisations manage risk, and how to build a career in the field.

## Who it is for

It is written for three readers. Newcomers who are curious about security and want a map before choosing a path. Developers, system administrators and IT staff who already build or run systems and want to understand the threats those systems face. And students preparing for an entry-level certification such as CompTIA Security+ who want the ideas behind the exam objectives, not just the vocabulary. You need no security background. You should be comfortable using a computer, and it helps to have typed a few commands into a terminal and read a short Python script. Chapter 3 teaches all the networking you need.

## Where it sits in the library

This is the first of the security books in this library. It is the foundation the others build on. The companion book on defensive security and incident response goes deep on the blue team: monitoring, detection engineering, security operations centres and handling incidents from first alert to lessons learned. The books on ethical hacking teach offensive testing in authorised labs. Where a topic belongs to one of those books, this one gives you the concept and points you there. Readers coming from the AI books will find Chapter 10 and Chapter 14 touch on how machine learning is changing both attack and defence, and the AI safety and governance book in this library covers the risks of AI systems themselves.

## How the book is organised

| Part | Chapters | What you will be able to do |
| --- | --- | --- |
| I. Thinking about security | 1 to 2 | Describe who attacks and why, and reason about any system with the core principles and a threat model |
| II. The technical foundations | 3 to 8 | Explain how networks, cryptography, identity, operating systems, web applications and cloud platforms work and where each one fails |
| III. Attacks, risk and operations | 9 to 12 | Trace an attack from first step to impact, explain the common attack types, measure and manage risk, and describe how a security team detects and responds |
| IV. Practice and career | 13 to 14 | Secure yourself and a small organisation, and plan a path into the profession |

Read Part I first. Parts II and III build on it and are best read in order, because each technical chapter ends by naming the attacks that target it and Part III gathers those attacks together. Part IV can be read at any point. Each chapter ends with exercises, and Appendix A has a full worked solution to every one.

## How the examples were tested

Every command and program in this book that runs on a single machine was executed while the book was written, on 23 December 2026, in a sandbox running Ubuntu 24.04 with Python 3.13, OpenSSL 3.0, the Python cryptography library 50.0 and argon2-cffi 25.1. Outputs shown in the text are the real outputs from that run, trimmed only where marked with `...`. Values that are random by design, such as keys, salts and nonces, will differ on your machine. Appendix E lists what was run and what was not. Anything that would touch a system the author does not own was not run, and no example in this book needs one.

## Conventions

- `$ command` is something you type in a POSIX shell such as bash. Do not type the `$`.
- Lines without a prompt are output.
- `# comment` explains a line and is ignored by the shell.
- Python listings are complete programs you can save and run with `python3 file.py`.
- **Bold** marks a term when it is first defined. Every bold term is in the glossary in Appendix B.

## A note on law and ethics

Security knowledge cuts both ways. The same understanding that lets you defend a system tells you how it can be broken, so the field runs on one rule above all others: **only test systems you own, or systems whose owner has given you explicit written permission to test.** Scanning, probing or logging in to someone else’s computer without permission is a crime in most countries, under laws such as the US Computer Fraud and Abuse Act and the UK Computer Misuse Act 1990, even if you mean no harm and change nothing. This book explains attacks so that you can recognise and stop them. Its hands-on examples run only against your own machine. Chapter 14 covers the law, authorisation and responsible disclosure in more detail, and Appendix C shows how to build a safe practice lab of your own.
