# Chapter 1: The law and ethics of web hacking


Authorization is the line between security testing and crime. The techniques in this book are the same ones criminals use; what makes your work legitimate is written permission from the system's owner, staying inside it, and handling what you find with care.

## 1.1 Why permission matters even when you mean well

Most computer crime laws do not ask whether you caused harm or meant well. They ask whether you were authorized. In the United States the Computer Fraud and Abuse Act (CFAA, 18 U.S.C. § 1030) makes it a crime to access a computer "without authorization" or to "exceed authorized access" ([18 U.S.C. § 1030](https://www.law.cornell.edu/uscode/text/18/1030)). In the United Kingdom, section 1 of the Computer Misuse Act 1990 makes unauthorized access an offence on its own, with more serious offences for access with intent to commit further crimes and for impairing a system ([Computer Misuse Act 1990](https://www.legislation.gov.uk/ukpga/1990/18/contents)). Across the European Union, Directive 2013/40/EU requires member states to criminalise illegal access to information systems ([Directive 2013/40/EU](https://eur-lex.europa.eu/eli/dir/2013/40/oj)).

A single test request can be enough. Typing `' OR 1=1--` into a stranger's login form is an attempt to get access you were not given. "I was only checking" is not a defence the law recognises.

## 1.2 How the US position has changed, and what has not

Two developments narrowed how the CFAA applies to researchers, and neither one makes unauthorized testing safe.

In *Van Buren v. United States* (2021), the Supreme Court read "exceeds authorized access" narrowly: it covers entering parts of a system you are not allowed into, not misusing data you were entitled to see ([Van Buren v. United States, 593 U.S. 374](https://www.supremecourt.gov/opinions/20pdf/19-783_k53l.pdf)).

On 19 May 2022 the Department of Justice told federal prosecutors not to charge "good-faith security research", which it defined as accessing a computer solely for good-faith testing, investigation or correction of a security flaw, done in a way designed to avoid harm to individuals or the public, with the results used mainly to improve security ([DOJ press release](https://www.justice.gov/opa/pr/department-justice-announces-new-policy-charging-cases-under-computer-fraud-and-abuse-act)). The same announcement warned that calling something research is no free pass: finding flaws in order to extort their owners is not good faith.

That policy binds federal prosecutors only. It does not stop a company suing you, it does not bind state prosecutors, and it does not apply outside the United States. Treat it as a reason the law is moving in a sensible direction, not as permission.

## 1.3 What real permission looks like

Permission you can rely on is written, specific and from someone entitled to give it. A professional engagement records these points, and a bug bounty program's policy page covers most of them:

1. **Who authorizes it.** The system's owner or someone with authority to act for them. A friend who works at the company is not enough. Third-party hosting matters too: testing an app on a cloud provider must also respect that provider's rules.
2. **Scope.** The exact domains, IP ranges, apps and API versions you may test, and those you may not.
3. **Techniques.** What is allowed and what is banned. Most programs ban denial of service, social engineering, physical attacks and high-volume automated scanning.
4. **Time window and contacts.** When testing may happen, who to call if something breaks, and how to report.
5. **Data handling.** What to do if you reach personal or confidential data. The usual answer is to stop, take the minimum evidence, and report at once.

If any of these is unclear, ask the owner in writing before you test, and keep the answer.

## 1.4 Behaving well inside the scope

Permission to test is not permission to do damage. Good practice inside an authorized test, and the rules many bug bounty programs write into their policies, come down to a few habits:

- **Prove the flaw with the smallest step that shows impact.** Read one row, not the table. Show you could change a record using your own second test account, not a stranger's.
- **Use your own accounts.** Create two or more test accounts and attack across them. Most programs ask you not to touch other users' data at all.
- **Do not pivot.** Finding a flaw does not authorize you to use it to explore further into internal systems unless the scope explicitly allows that.
- **Stop when you reach sensitive data.** Personal information, credentials, health or financial records: stop, keep only what you need to describe the issue, and report. Delete local copies when the report is resolved.
- **Avoid harm to availability.** Throttle your tools, avoid payloads that delete or lock data, and never run tests that could take a service down.
- **Keep findings confidential** until the owner agrees to disclosure (Chapter 18).

## 1.5 The rules this book follows

Every exercise in this book is designed to be legal and safe to run:

- The book's own labs run on your computer and listen only on `127.0.0.1`.
- OWASP Juice Shop and DVWA run on your computer, ideally inside a virtual machine. DVWA's own documentation warns never to put it on an internet-facing server, because it will be compromised ([DVWA README](https://github.com/digininja/DVWA)).
- PortSwigger's Web Security Academy labs are hosted for the purpose of being attacked. Its terms still apply: attack only the lab instance it gives you.
- No chapter includes a tool for scanning or exploiting real websites at scale. Where the text mentions such tools, it is so you can recognise them, configure them safely in a lab, and understand the scope rules that restrict them.

## 1.6 Ethics beyond the law

The law sets the minimum. The security community's norms go further: respect users whose data you may glimpse, give owners a fair chance to fix problems before you talk about them, do not sell flaws to people who will use them against users, and be honest about severity. Those norms are why organisations increasingly welcome researchers, and why safe harbor (Chapter 17) exists at all.

## 1.7 Exercises

1. A friend asks you to "see if my employer's website is secure" and says their boss will not mind. List what you would need before you start, and who must provide it.
2. You are testing an in-scope app under a bug bounty program and discover an API that returns other customers' home addresses. Write down, step by step, what you do next.
3. Explain in two sentences why the May 2022 DOJ policy does not make it safe to test a site that has no disclosure program.
4. Find the security or disclosure policy of a company whose products you use. Does it offer safe harbor? What does it say is out of scope? (Read only; do not test.)
