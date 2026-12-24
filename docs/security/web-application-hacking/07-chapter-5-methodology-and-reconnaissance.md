# Chapter 5: Methodology and reconnaissance


Testers who find the most flaws are not the ones who know the most payloads; they are the ones who understand the application best. This chapter gives a compact, web-focused method: map what the application does, decide what would hurt its owner, and test systematically. The general penetration testing book in this series covers wider engagement planning; here the focus stays on one web application.

## 5.1 Use a published checklist as your backbone

The OWASP Web Security Testing Guide (WSTG) is the most complete public description of how to test a web application, organised into areas such as configuration, identity management, authentication, authorization, session management, input validation, error handling, cryptography, business logic, client-side and API testing ([OWASP WSTG](https://owasp.org/www-project-web-security-testing-guide/)). The stable release is version 4.2, and version 5.0 is in development. Each test has an identifier such as `WSTG-ATHZ-04` (testing for insecure direct object references), which is handy in professional reports.

The OWASP Application Security Verification Standard (ASVS) is the developer-side counterpart: a list of security requirements an application should meet, at three levels of rigour. Version 5.0.0 was released in May 2025 ([OWASP ASVS](https://github.com/OWASP/ASVS)). Reading ASVS tells you what a well-built application does, which tells you what to look for when one does not.

Appendix B condenses both into a one-page checklist keyed to this book's chapters.

## 5.2 Map the application

Spend the first part of any test as a careful user, with Burp recording:

1. **List features.** Registration, login, password reset, profile, search, upload, checkout, messaging, admin panels, exports, integrations. Each feature is a cluster of requests to study.
2. **List roles.** Anonymous visitor, normal user, premium user, organisation admin, support staff, super-admin. Create at least two accounts of each role you can get. Access control testing (Chapter 9) depends on having them.
3. **List entry points.** For each request in HTTP history, note every parameter, cookie and header the server seems to read. JSON APIs often accept more fields than the front end sends.
4. **Read the front end.** Single-page applications ship their routes, API paths and sometimes feature flags in JavaScript bundles. Burp's **Target > Site map** collects paths it has seen. Searching the bundles for strings like `/api/`, `admin` and `token` often reveals endpoints the interface never links to.
5. **Find documentation.** Many APIs publish OpenAPI (Swagger) or GraphQL schemas at paths like `/openapi.json`, `/swagger/v1/swagger.json` or `/graphql`. A schema is a map of every operation, including the ones the interface hides.
6. **Fingerprint the stack.** Response headers (`Server`, `X-Powered-By`), cookie names (`JSESSIONID` suggests Java, `PHPSESSID` PHP, `connect.sid` Express), error pages and file extensions hint at the framework. That tells you which flaws are likely: template injection syntax differs by engine, and some frameworks escape output by default while others do not.

## 5.3 Discover content carefully

Content discovery means guessing paths the application does not link to, such as `/backup.zip`, `/admin` or `/.git/`. Tools like ffuf and Gobuster send thousands of requests from wordlists such as SecLists. Against your own lab that is fine. Against a bug bounty target, read the policy first: many programs limit request rates, ban automated scanning, or ask you to identify your traffic with a header. Volume you send to a program's servers is your responsibility.

Some discovery needs no requests to the target at all. `robots.txt` and `sitemap.xml` list paths the owner chose to mention. Certificate Transparency logs record every publicly trusted TLS certificate, so searching them (for example at [crt.sh](https://crt.sh/)) reveals subdomains. Public code repositories and archived copies of the site can expose old endpoints. Passive sources still only show you candidates; whether you may test a discovered host depends entirely on the program's scope (Chapter 17).

A file you should always read is `/.well-known/security.txt`. RFC 9116 standardises it as the place an organisation names its security contact and disclosure policy; `Contact` and `Expires` are required, and `Policy`, `Encryption`, `Acknowledgments`, `Preferred-Languages`, `Canonical` and `Hiring` are optional ([RFC 9116](https://www.rfc-editor.org/rfc/rfc9116)). It tells you where to report and sometimes what the rules are.

## 5.4 Decide what matters

Not every bug matters equally. Before testing a feature, ask what an attacker would want from it and what would hurt the owner most:

- **Data:** whose data does this feature touch, and could I see or change someone else's?
- **Money:** does it move money, credits, discounts or inventory?
- **Privilege:** could it make me more powerful than my role allows?
- **Trust:** does it send email, fetch URLs or run code on my behalf?

A password reset flow, a payment step and an export that runs server-side code deserve more of your time than a contact form. Bug bounty payouts follow impact, and so does the owner's gratitude.

## 5.5 Test systematically

For each feature, walk the chapters of Part II as a checklist. Does input reach a database, shell, template or XML parser (Chapters 6 and 7)? Is it reflected into pages (Chapter 8)? Are objects and functions checked against the current user (Chapter 9)? How does authentication behave at its edges (Chapter 10)? Can another site trigger it (Chapter 11)? Does the server fetch anything I point it at (Chapter 12)? Does it handle files (Chapter 13)? Can its steps be skipped, repeated or raced (Chapter 15)?

Change one thing at a time and keep a baseline response to compare against. When something behaves oddly, stay with it: most serious findings start as a small inconsistency that someone refused to ignore.

## 5.6 Keep notes you can report from

Record for each test: the request, what you changed, the response, and what it tells you. Save interesting requests in Repeater tabs with clear names. Screenshots help, but raw HTTP is better evidence because it can be replayed exactly. Notes kept this way turn into a clear report in minutes (Chapter 18), and they protect you if anyone later asks what you did and when.

## 5.7 Exercises

1. Map Juice Shop: list at least ten features, the roles you can identify, and five API endpoints you found in its JavaScript.
2. Find which framework the book's Chapter 6 lab uses from its responses alone. What clues are there, and what would you expect from a hardened server?
3. Write the `security.txt` file for a fictional company, `shop.example`, with a contact address, an expiry less than a year from today (RFC 9116 recommends that), and a link to its disclosure policy.
4. Rank these Juice Shop features by how much time you would spend on them and say why: product search, customer feedback form, basket, login, password change, order history.
