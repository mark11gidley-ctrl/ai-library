# Chapter 18: Writing reports and coordinated disclosure


A vulnerability nobody understands does not get fixed. The report is the product of all your testing: it has to let a busy triage engineer reproduce the flaw in minutes, understand why it matters, and see how to fix it. Good reports get triaged faster, rated more fairly and paid more often.

## 18.1 What a good report contains

1. **Title.** The flaw, where it is, and what it allows: "IDOR in `/api/invoices/{id}` lets any user read other customers' invoices". Not "Critical bug!!!".
2. **Summary.** Two or three sentences a manager could read.
3. **Affected asset.** The exact host, endpoint, parameter and, for apps, version.
4. **Severity.** Your rating, with the CVSS vector if the program uses it, and one sentence justifying it.
5. **Steps to reproduce.** Numbered, complete and minimal. Include the accounts you used (your own test accounts), exact requests, and what to look for at each step.
6. **Proof of concept.** Raw HTTP requests and responses, trimmed to what matters, or a short script. Screenshots and a short video help with complex flows but never replace raw requests.
7. **Impact.** What a real attacker could do, in realistic business terms, without exaggeration. "An attacker can read the name, address and order history of every customer by changing one number" beats "full database compromise".
8. **Remediation.** A short, specific suggestion. You are not the developer, but naming the fix ("check `invoice.owner_id` against the session user before returning it") shows you understand the flaw and speeds the fix.
9. **What you accessed.** State what data you saw, that you used only your own accounts where possible, and that you have deleted anything you saved. This builds trust and protects you.

## 18.2 A worked example

Here is a report for the Chapter 9 lab's IDOR, written as if the lab were an in-scope program target.

```markdown
## Title
IDOR in GET /api/invoices/{id} lets any authenticated user read other users' invoices

## Summary
The invoice endpoint returns any invoice by ID without checking that it belongs to the
logged-in user. Any customer can read every other customer's invoices by changing the ID.

## Asset
http://127.0.0.1:5000/api/invoices/{id} (Chapter 9 lab, vulnerable build)

## Severity
High. CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N
Low-privileged network attacker, no user interaction, full read access to invoice data.

## Steps to reproduce
1. Log in as test account A ("alice", token `token-alice`). Note that her invoice is 101.
2. Send this request with account A's token, asking for invoice 102:

   GET /api/invoices/102 HTTP/1.1
   Host: 127.0.0.1:5000
   Authorization: Bearer token-alice

3. The response is 200 OK and contains invoice 102, which belongs to test account B ("bob"):

   {"id": 102, "owner_id": 2, "total": 980.0}

## Impact
Any customer can read the totals and ownership of every invoice in the system by iterating
over IDs. In production this endpoint would expose customers' purchase history.

## Suggested fix
Check that the invoice's owner_id matches the authenticated user (or that the user is an
admin) before returning it, ideally by including the owner in the database query. Return
404 for invoices the user does not own.

## Data accessed
Only invoices 101 and 102, both belonging to my own test accounts. No data was retained.
```

Notice what it leaves out: no speculation about other endpoints, no list of every ID tried, no demand for a reward. One clear flaw, proven, with its impact and fix.

## 18.3 Communicating with programs

- **Be patient and polite.** Triage teams handle large volumes. Programs usually publish response targets; wait for them before following up, and follow up once, briefly.
- **Answer questions precisely.** If triage cannot reproduce, reproduce it again yourself first, then explain what differs. Often it is account state, an expired token or a region.
- **Disagree with evidence.** If you think a severity rating is wrong, explain the concrete impact once. If you cannot agree, platforms offer mediation.
- **Never threaten.** Hinting that you will publish, or that others will find the flaw, if you are not paid more, ends your relationship with the program and may be treated as extortion.
- **Keep it confidential** until disclosure is agreed.

## 18.4 Coordinated disclosure without a program

Sometimes you find a flaw in a system with no bug bounty and no disclosure policy, perhaps in open-source software you were testing in your own lab, or something you noticed while using a site normally without testing it. Coordinated vulnerability disclosure is the norm for this situation: report privately to the owner, give them reasonable time to fix, and publish only after a fix or an agreed deadline.

1. **Find the right contact.** Check `/.well-known/security.txt` (RFC 9116), a security page, or the project's `SECURITY.md` file. Avoid general support channels for sensitive details.
2. **If you cannot reach the owner,** coordinators such as CERT/CC or your national computer security incident response team can act as an intermediary. CERT/CC's policy is to publish 45 days after the initial report, whether or not a fix exists, with exceptions in extenuating circumstances ([CERT/CC disclosure policy](https://certcc.github.io/certcc_disclosure_policy/)).
3. **Agree a timeline.** Common deadlines range from 45 to 90 days. Google Project Zero's current policy gives vendors 90 days, and 7 days when a flaw is being exploited in the wild, and it has announced shorter deadlines from 2027 ([Project Zero policy](https://projectzero.google/vulnerability-disclosure-policy.html)).
4. **Request a CVE identifier** if the flaw is in software others run. CVE Numbering Authorities, often the vendor itself, assign them.

Organisations that receive reports should follow the international standards ISO/IEC 29147 (vulnerability disclosure) and ISO/IEC 30111 (vulnerability handling processes) ([ISO/IEC 29147:2018](https://www.iso.org/standard/72311.html), [ISO/IEC 30111:2019](https://www.iso.org/standard/69725.html)). Knowing them helps you understand what a well-run process looks like.

Remember Chapter 1: noticing something while using a site normally is not the same as testing it. Do not run attack payloads against a system without permission to "confirm" a suspicion. Report what you observed, and let the owner investigate.

## 18.5 Publishing write-ups

Public write-ups teach the community and build your reputation. Publish only with the program's permission or after the agreed disclosure date, redact personal data, internal hostnames and anything the program asks you to remove, and credit the team that fixed it. A respectful write-up makes organisations more willing to work with researchers.

## 18.6 Exercises

1. Write a full report, in the format of Section 18.2, for the mass assignment flaw in the Chapter 9 lab.
2. Rewrite this weak title and summary: "XSS found!!! Your site is hackable, please fix ASAP and pay bounty."
3. Triage replies to your report: "We cannot reproduce; the endpoint returns 401." List three things you would check before replying.
4. Write the first email you would send to an open-source project whose `SECURITY.md` names a security contact, reporting the zip slip flaw from Chapter 13 in its import feature. Keep it under 150 words.
5. Explain why a report should include what data you accessed and that you deleted it.
