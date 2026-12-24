# Chapter 19: Building a practice and a career


Web security rewards steady, deliberate practice more than talent. This last chapter suggests a learning path, the habits that separate consistent researchers from occasional ones, and the careers the skills lead to.

## 19.1 A learning path

1. **Foundations (weeks 1 to 4).** Work through Chapters 1 to 5, set up the labs, and become fluent in Burp's Proxy and Repeater. Complete the Apprentice labs in the Web Security Academy for SQL injection, XSS, access control, authentication and path traversal.
2. **Core flaws (months 2 to 3).** Work through Part II with the book's labs, then the matching Practitioner labs. Solve Juice Shop challenges up to three or four stars without reading solutions first. Read the source of each DVWA module at every level.
3. **Depth (months 4 to 6).** Pick two topics, perhaps access control and business logic, and go deep: every Academy lab in those topics, disclosed reports about them, and research write-ups. Start on a vulnerability disclosure program with wide scope, applying exactly the method of Chapter 5.
4. **Specialisation.** Choose where you want to excel: APIs, authentication and single sign-on, client-side and browser flaws, cloud-hosted applications, or source code review. Each has its own body of research.

Capture-the-flag competitions sharpen speed and creativity; the CTF book in this series covers them. Treat them as training, and remember that real applications reward patience and understanding of business logic more than puzzle-solving tricks.

## 19.2 Certifications

Certifications are optional for bug bounties, where results speak, but useful for employment. Two are especially relevant to this book:

- **Burp Suite Certified Practitioner (BSCP)** from PortSwigger: a practical exam in which you exploit two web applications in four hours, built on the Web Security Academy material. Unlike everything else in this book, the exam requires an active Burp Suite Professional subscription ([BSCP](https://portswigger.net/web-security/certification), [how the exam works](https://portswigger.net/web-security/certification/how-it-works)).
- **OffSec Web Expert (OSWE)**, from the WEB-300 course: white-box testing, in which you review application source code to find and chain flaws, assessed by a 48-hour proctored exam ([OSWE](https://www.offsec.com/courses/web-300/)).

Choose a certification for what preparing for it teaches you, not for the letters.

## 19.3 Habits that work

- **Keep a knowledge base.** Write up every lab, technique and finding in your own words: what the flaw was, how you found it, what the fix is. Your notes become your most valuable tool.
- **Read the source when you can.** Open-source applications let you see exactly how features work; white-box review finds flaws that black-box testing misses.
- **Follow research.** PortSwigger Research, the annual community vote on the top ten web hacking techniques, OWASP project updates and researchers' blogs show where the field is moving.
- **Automate the boring parts, carefully.** Scripts that organise notes or replay your own test requests save time. Automation pointed at targets must respect each program's limits, and many programs forbid it entirely. AI-assisted tools are no exception: you remain responsible for every request they send.
- **Review your misses.** When a report comes back as a duplicate, read the original if it is disclosed, and ask what you could have tested first.

## 19.4 Careers

Web testing skills lead to several roles:

- **Application security engineer:** works inside a company to secure its software through design review, code review, tooling and training. The "fix" half of every chapter in this book is this job.
- **Penetration tester or security consultant:** tests clients' applications under contract, writes reports, and advises on fixes.
- **Security researcher:** finds new classes of flaw and publishes research, often at a security vendor.
- **Bug bounty hunter:** a full-time living for a small number of people and a valuable side income or training ground for many more. Income is irregular, so most people combine it with one of the roles above.
- **Developer with security depth:** possibly the most valuable of all, because flaws that are never written never need finding.

## 19.5 Look after yourself

Bug bounty work can be isolating and unpredictable: weeks without a valid finding, duplicates by minutes, disagreements over severity. Set your own goals around learning rather than payouts, take breaks, and find a community: local OWASP chapters, conferences and online groups, where researchers share techniques and support.

## 19.6 The principles to carry forward

Every chapter of this book comes back to a few ideas:

1. Get written permission, stay in scope, and do the minimum needed to prove impact.
2. The client controls every byte of every request; the server must check everything that matters.
3. Keep code and data apart: parameterize, encode on output, avoid interpreters.
4. Authorize every object and every function on every request.
5. Pair every attack with its fix, and prove the fix with a test.
6. Report clearly, honestly and privately, and give owners time to fix.

## 19.7 Exercises

1. Write a six-month learning plan for yourself, with one measurable goal per month.
2. Pick one Web Security Academy topic you have not studied and complete every Apprentice lab in it. Write up each lab in your own words.
3. Choose a vulnerability disclosure program with wide scope and write a one-page test plan for it using Chapter 5, without testing yet. Which features would you study first, and why?
4. Read three publicly disclosed bug bounty reports for flaws covered in this book. For each, note what made the report clear or unclear.
5. Write down, in your own words, the personal rules you will follow when testing. Keep them where you will see them.
