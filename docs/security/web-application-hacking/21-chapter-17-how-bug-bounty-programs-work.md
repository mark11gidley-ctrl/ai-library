# Chapter 17: How bug bounty programs work


A bug bounty program is an organisation's public or private invitation to find and report security flaws in named systems, usually in exchange for money, under rules the organisation sets. Read those rules as a contract: they define what you may test, how, and what protection you get for doing so.

## 17.1 Disclosure programs and bounty programs

- A **vulnerability disclosure program (VDP)** gives researchers a sanctioned way to report flaws, usually with a promise not to take legal action, but no payment. Many governments and companies run one; US federal civilian agencies have been required to publish one since CISA Binding Operational Directive 20-01 in 2020 ([BOD 20-01](https://www.cisa.gov/binding-operational-directive-20-01)).
- A **bug bounty program (BBP)** adds rewards, typically scaled by severity.
- **Public programs** are open to anyone. **Private programs** are invitation-only, often offered to researchers with a record of valid reports on a platform.

Most programs run on a platform such as HackerOne, Bugcrowd, Intigriti or YesWeHack, which provides the report inbox, triage staff, payments and dispute handling. Large companies such as Google, Microsoft and Apple also run their own programs.

## 17.2 Reading a program brief

Before you send a single request, read the whole policy page. Note:

1. **In-scope assets**, listed precisely: domains, wildcards such as `*.shop.example`, mobile apps, API hosts, sometimes source code repositories.
2. **Out-of-scope assets**, often including third-party services the company uses (help desks, status pages, marketing platforms), recently acquired companies and staging environments. Third-party systems belong to someone else, and the program cannot authorize you to test them.
3. **Prohibited techniques.** Almost always: denial of service, social engineering of staff, physical attacks, spam, and accessing other users' data beyond the minimum needed to show impact. Many programs cap request rates, ban automated scanners, or require a header that identifies your traffic.
4. **Excluded vulnerability types.** Common exclusions are self-XSS, missing security headers without an exploit, clickjacking on pages with no sensitive action, logout CSRF, software version disclosure, missing email-security DNS records, and rate limiting on non-sensitive endpoints. Reporting these wastes everyone's time.
5. **Rewards and severity.** Most programs publish a reward table by severity, often based on CVSS or, on Bugcrowd, on its Vulnerability Rating Taxonomy, which assigns baseline priorities from P1 (most severe) to P5 ([Bugcrowd VRT](https://bugcrowd.com/vrt)).
6. **Disclosure rules.** Whether you may publish details after a fix, and with what notice.
7. **Safe harbor.** What legal protection the program offers (Section 17.4).
8. **Test accounts and credentials.** Some programs provide them or describe how to sign up, and ask you to use an email alias such as the `@wearehackerone.com` address HackerOne gives each researcher, so they can recognise your accounts.

When anything is ambiguous, ask the program before testing, through the platform's messaging, and keep the answer. "I assumed it was in scope" does not help after the fact.

## 17.3 Severity scoring

The Common Vulnerability Scoring System (CVSS), maintained by FIRST, is the most widely used severity scale. Version 4.0 was published in November 2023, with metric groups for base, threat, environmental and supplemental properties ([CVSS v4.0](https://www.first.org/cvss/v4.0/specification-document)). Many programs still score with CVSS 3.1. Scores run from 0 to 10, usually banded as low, medium, high and critical.

Treat any score as a starting point for a conversation. Programs adjust severity for their own context: an IDOR exposing order histories of a few test accounts is not the same as one exposing millions of customers' addresses. Argue severity with facts about impact, never with pressure.

## 17.4 Safe harbor

Safe harbor is the program's promise that research done in good faith and within its rules is authorized, and that it will not pursue legal action against you for it. Two efforts have standardised the wording:

- **disclose.io** publishes open-source policy terms that programs can adopt. Bugcrowd distinguishes programs with **full** safe harbor, which commit to all the required elements, from **partial** safe harbor, where the commitment is weaker ([Bugcrowd documentation](https://docs.bugcrowd.com/researchers/disclosure/disclose-io-and-safe-harbor/), [disclose.io terms](https://github.com/disclose/dioterms)).
- **HackerOne's Gold Standard Safe Harbor**, announced on 16 November 2022, is a short statement that programs adopt in place of their own wording, explicitly authorizing good-faith research ([HackerOne](https://www.hackerone.com/press-release/hackerone-announces-gold-standard-safe-harbor-improve-protections-good-faith-security)).

Safe harbor covers only in-scope work that follows the rules. Testing an out-of-scope host, or using a banned technique, is not covered, even inside an otherwise generous program. Safe harbor is also only as strong as the organisation's commitment; it cannot bind third parties or prosecutors in every country. The DOJ policy described in Chapter 1 adds some comfort in the United States, but the safest position is always clear written scope.

## 17.5 What happens after you submit

1. **Triage.** Platform or company staff reproduce the report. They may ask questions; answer promptly and precisely.
2. **Validation and severity.** The report is accepted as valid, marked as a duplicate of an earlier report, or closed as informational, not applicable or out of scope.
3. **Reward.** Bounties are usually paid when a report is triaged or when it is resolved, depending on the program.
4. **Fix and retest.** Some programs ask you to confirm the fix, sometimes for an extra reward.
5. **Disclosure.** If the program allows it, the report may be published, with or without your write-up.

Duplicates are a fact of life: if someone reported the same flaw first, the first reporter usually gets the reward. That is why depth beats breadth. Common flaws on popular targets are found within hours of launch; subtle logic and access control flaws deep inside features last much longer.

Platforms track your record. Valid reports raise your reputation and lead to private invitations; invalid and out-of-scope reports lower it. A few careful reports are worth more than many speculative ones.

## 17.6 Choosing programs

- **Start with VDPs and programs with wide scope** that welcome new researchers. Competition is lower, and the experience of writing reports and talking to triage teams is worth more than early payouts.
- **Pick applications you understand.** If you know how a booking system or an online shop is supposed to work, you will notice when it does not.
- **Prefer depth.** Learn one target thoroughly over weeks: its roles, features, API, mobile apps and changes over time. New features are where new bugs appear, so watch for releases.
- **Read disclosed reports.** HackerOne's Hacktivity and many researchers' write-ups show what valid findings look like and how they were reported.

## 17.7 Money, taxes and contracts

Bounties are income. Platforms collect tax forms and some countries' laws restrict who can be paid. Read the platform's terms, which you accept when you join; they govern confidentiality, payment and disputes. Some private programs also require you to agree to non-disclosure terms. Never accept payment outside the platform for a finding, and never ask for payment as a condition of telling an organisation about a flaw: that is extortion, not research.

## 17.8 Exercises

1. Choose a public program on any major platform and summarise its scope, exclusions and safe harbor in ten lines. Do not test it.
2. For each of these, say whether a typical program would accept it and why: missing `X-Frame-Options` on the marketing home page; reflected XSS on the main app that steals CSRF tokens; an IDOR exposing other users' invoices; a `.git` folder on `staging.shop.example` when only `www.shop.example` is in scope.
3. Score the IDOR from the Chapter 9 lab with CVSS 4.0 using FIRST's online calculator, and write one sentence justifying each metric you chose.
4. A program's scope lists `*.shop.example` and its out-of-scope list includes `help.shop.example (hosted by a third party)`. You find a flaw on `help.shop.example`. What do you do?
5. Explain the difference between full and partial safe harbor, and why it matters to you.
