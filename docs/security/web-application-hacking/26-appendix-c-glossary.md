# Appendix C: Glossary


| Term | Meaning |
| --- | --- |
| Access control | Rules deciding what an authenticated user may do or see. Also called authorization. |
| Algorithm confusion | A JWT attack that makes a server verify a token with the wrong algorithm, such as HS256 instead of RS256. |
| API | Application programming interface; here, an HTTP interface that programs call, usually with JSON. |
| ASVS | OWASP Application Security Verification Standard, a list of security requirements for applications. |
| Blind injection | Injection where the response does not show data; answers are inferred from behaviour or timing. |
| BOLA | Broken object level authorization; API term for IDOR. |
| Bug bounty program | An invitation to report flaws in named systems, with rewards and rules. |
| Burp Suite | PortSwigger's intercepting proxy and toolkit for web testing. |
| Clickjacking | Tricking a user into clicking on a hidden, framed page. |
| Content Security Policy (CSP) | A response header that tells the browser which scripts and other resources a page may load and run. |
| Coordinated disclosure | Reporting a flaw privately and publishing only after a fix or agreed deadline. |
| CORS | Cross-Origin Resource Sharing; headers that let a server allow other origins to read its responses. |
| CSRF | Cross-site request forgery; making a victim's browser send an authenticated request it did not intend. |
| CVE | Common Vulnerabilities and Exposures; public identifiers for known vulnerabilities. |
| CVSS | Common Vulnerability Scoring System, FIRST's 0 to 10 severity scale; version 4.0 dates from 2023. |
| Deserialization | Rebuilding objects from stored or transmitted data; unsafe with untrusted input in some formats. |
| DOM XSS | XSS caused by front-end JavaScript moving attacker-controlled data into a dangerous sink. |
| Duplicate | A bug bounty report of a flaw someone else reported first. |
| IDOR | Insecure direct object reference; access to an object by ID without an ownership check. |
| Intruder | Burp tool that sends many variations of a request. |
| JWT | JSON Web Token; a signed, Base64url-encoded set of claims. |
| Mass assignment | Copying all request fields into a data model, letting users set fields they should not. |
| Origin | The scheme, host and port of a URL; the unit of the same-origin policy. |
| OWASP | Open Worldwide Application Security Project, a non-profit producing security standards, tools and guides. |
| Parameterized query | A query whose values are sent separately from the SQL text, preventing SQL injection. |
| Path traversal | Using `../` or absolute paths to reach files outside an intended folder. |
| Race condition | A flaw whose outcome depends on the timing of concurrent requests. |
| Repeater | Burp tool for editing and resending individual requests. |
| Safe harbor | A program's commitment that good-faith research within its rules is authorized. |
| Same-origin policy | The browser rule that stops scripts reading responses from other origins. |
| SameSite | A cookie attribute limiting when browsers send it on cross-site requests. |
| Scope | The assets and techniques a test or program authorizes. |
| security.txt | A file at `/.well-known/security.txt` naming an organisation's security contact (RFC 9116). |
| Single-packet attack | Withholding the last frame of many HTTP/2 requests and sending those frames in one TCP packet so the requests complete together; used for race conditions. |
| SSRF | Server-side request forgery; making the server send requests to destinations of the attacker's choice. |
| SSTI | Server-side template injection; user input evaluated as template code. |
| Stored XSS | XSS whose payload is saved and served to other users. |
| TOCTOU | Time of check to time of use; the gap a race condition exploits. |
| Triage | A program's process of reproducing and assessing a report. |
| VDP | Vulnerability disclosure program; a sanctioned channel for reports, usually without payment. |
| WSTG | OWASP Web Security Testing Guide. |
| XSS | Cross-site scripting; running attacker JavaScript in another user's browser in the site's origin. |
| XXE | XML external entity injection; abusing XML entity resolution to read files or make requests. |
| Zip slip | Archive entries with `../` paths that extract outside the target folder. |
