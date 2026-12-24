# Preface


This book teaches you to find, prove, fix and responsibly report security flaws in web applications. It follows one loop through every chapter: understand how a feature is meant to work, break it in a lab you control, read the vulnerable code, apply the fix, and prove the fix holds. The second half turns that skill into professional practice: bug bounty programs, scope, safe harbor and writing reports that get flaws fixed.

## Who it is for

It is for developers who want to understand the attacks their code must survive, for students heading into application security, and for testers moving from general penetration testing into web work. You should be able to read Python and JavaScript, use a terminal, and know roughly what HTML and HTTP are. Chapter 2 fills in the HTTP details you need.

## The rule that comes before everything else

**Only test systems you own or have written permission to test.** Sending attack traffic to someone else's website without permission is a crime in most countries, including under the US Computer Fraud and Abuse Act and the UK Computer Misuse Act 1990, even if you mean well and even if you change nothing. Bug bounty programs are permission, but only for the targets and techniques their published scope allows. Every hands-on exercise in this book targets one of three things: the small practice labs in this book running on your own computer, deliberately vulnerable training apps such as OWASP Juice Shop and DVWA running on your own computer, or PortSwigger's Web Security Academy, which hosts labs built to be attacked. Chapter 1 explains the law and ethics in more detail. Read it before any other chapter.

## What the book covers

- **Part I, Foundations (Chapters 1 to 5):** the law and ethics of testing, how web applications work, building a safe lab, Burp Suite workflows, and a testing methodology.
- **Part II, Finding and fixing flaws (Chapters 6 to 16):** SQL injection; command, template and XML injection; cross-site scripting; broken access control; authentication and session flaws; CSRF, CORS and clickjacking; server-side request forgery; file handling; the rest of the OWASP Top 10; business logic and race conditions; and API security. Each chapter pairs every attack with the code that fixes it.
- **Part III, Bug bounties (Chapters 17 to 19):** how programs work, scope and safe harbor; writing reports and coordinated disclosure; and building a sustainable practice and career.
- **Appendices:** answers to the exercises, a testing checklist, a glossary, references, and notes on how the code was checked.

## Where this book sits in the series

This is the second of four hacking books in the library. The others cover general penetration testing, network, wireless and Active Directory attacks, and capture-the-flag competitions. This book touches those subjects only where web testing needs them: Chapter 5 gives a short web-focused methodology rather than a full penetration testing process, and Chapter 19 mentions capture-the-flag events only as practice. The two cybersecurity books cover defence across a whole organisation; this book's defensive advice stays at the level of the application code and its configuration.

## How the labs work

Chapters 6 to 16 each come with a small practice lab: a Flask application in one Python file with a `create_app(secure=...)` function. `secure=False` builds a deliberately vulnerable version and `secure=True` builds the fixed one, so you can attack both and watch the fix work. Each lab has a pytest file that performs the attacks automatically, mostly asserting that they succeed against the vulnerable version and fail against the fixed one. Chapter 3 shows how to set the labs up and run them. The labs listen only on `127.0.0.1`, which means only your own computer can reach them.

The labs teach the mechanics in their simplest form. Real applications hide the same flaws behind frameworks, caches and front-end code, which is why each chapter also sends you to the matching exercises in Juice Shop, DVWA and the Web Security Academy, where the flaws look more like they do in the wild.

## How the code was checked

Every lab file and test in this book was run on 2026-12-23 with Python 3.13.18, Flask 3.1.3, Werkzeug 3.1.9, PyJWT 2.15.1, lxml 6.2.1, defusedxml 0.7.1, requests 2.34.2 and pytest 9.2.0 on Linux. All 88 tests passed, including the worked solutions in Appendix A. Commands that need Burp Suite or Docker, and JavaScript and HTML that only make sense in a browser, could not be run in that environment; each of those blocks is marked with a `not run` comment. Appendix E has the details.

## A note on sources

Facts about standards, laws and tools link to their primary sources: OWASP, PortSwigger, the IETF, FIRST, the US Department of Justice and the bug bounty platforms' own documentation. Appendix D lists them all. Where a statement is a judgement from practice rather than a documented fact, the text says so. Nothing in this book is legal advice; when your situation is unclear, ask the program owner in writing, or a lawyer.
