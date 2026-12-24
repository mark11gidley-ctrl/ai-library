# Chapter 17: The engagement report


The report is the product. A client does not pay for you to break in; they pay for a document that tells them what is wrong, how bad it is, and what to do about it. A brilliant compromise written up badly is worthless, and a modest set of findings written up well can transform an organisation's security. This chapter is how to write the thing that makes the work matter — and, in the lab, how to practise writing it so the habit is there when it counts.

## 17.1 Who reads it, and what they need

A good report serves two very different readers in one document:

- **Executives** need the **executive summary**: in plain language, how exposed is the organisation, what are the biggest risks, and what should happen now. No jargon, no packet captures — the business impact and the priorities. One page.
- **Technical staff** need the **detailed findings**: enough to understand, reproduce, verify the fix and retest each issue. Commands, evidence, affected systems, references.

Write for both deliberately. The executive who only reads the summary must come away with the right priorities; the engineer who jumps to a finding must be able to act on it without reading the rest.

## 17.2 The structure

A standard penetration-test report:

1. **Executive summary** — posture, headline risks, key recommendations, in business language.
2. **Scope and methodology** — what was tested, when, how, and what was explicitly out of scope. This is where the authorisation and rules of engagement from Chapter 1 are referenced, anchoring the whole document in the permission that made it lawful.
3. **Findings**, each with: a clear title, a **risk rating**, affected assets, a description, the **evidence/reproduction**, the **impact**, and the **remediation**.
4. **The attack narrative** (optional but powerful) — the story of how you went from nothing to domain admin, as a chain. This is what makes executives understand that individually "medium" findings combined into a catastrophe.
5. **Strategic recommendations** — the systemic fixes (tiering, segmentation, logging) beyond the individual findings.
6. **Appendices** — full tool output, methodology detail, retest results.

## 17.3 Writing a finding

Each finding is a small, self-contained argument. A good one for this book's territory:

> **Finding: SMB signing not required on file servers (High)**
> **Affected:** files01.lab.local (10.10.0.30), and 4 other servers (Appendix B).
> **Description:** SMB signing is not required on these servers, allowing NTLM authentication captured elsewhere on the network to be relayed to them.
> **Reproduction:** Using a poisoned LLMNR response to capture a privileged user's NTLM authentication, the authentication was relayed to files01 with `ntlmrelayx`, yielding administrative access without knowing any password. [evidence: screenshots, timestamps]
> **Impact:** An attacker on the internal network can gain administrative access to these servers without credentials, enabling data theft and lateral movement toward domain compromise.
> **Remediation:** Require SMB signing via Group Policy on all servers; additionally disable LLMNR/NBT-NS to remove the capture vector. [reference: Microsoft docs]

Notice it names the asset, proves the claim with evidence, explains *business* impact (not just "signing is off"), and gives an actionable fix with a reference. Vague findings ("SMB is insecure") are useless; this is specific, reproducible and fixable.

## 17.4 Risk ratings

Clients triage by severity, so rate consistently. Most teams use a scheme based on **likelihood × impact**, or a standard like **CVSS**. Whatever you use, apply it the same way every time and explain it, so a "High" means the same thing across findings. Crucially, rate the **chain**, not just the parts: three "medium" findings that together give domain admin should be surfaced as a high-severity attack path in the narrative, even if each link is individually medium. This is exactly what BloodHound's path view teaches — the whole is worse than the sum.

## 17.5 Remediation that gets done

A remediation is only good if it can be acted on. Make each one specific (the exact setting, not "harden it"), prioritised (what to do first — mirror Chapter 16's deployment order), and realistic (acknowledge where a fix is hard and suggest a compensating control). Where many findings share a root cause — say, a dozen findings that all stem from flat networking or missing logging — say so in the strategic recommendations, because fixing the root is worth more than fixing a dozen symptoms.

## 17.6 The retest

Good engagements end with a **retest**: after the client fixes the findings, you verify the fixes work and update each finding's status (fixed, partially fixed, not fixed, risk accepted). The retest is what turns a report from a list of complaints into a closed loop, and it is where the client gets real assurance. Offer it, and record the outcomes clearly.

## 17.7 Practising the report in the lab

You can — and should — practise reporting on your own lab work. After each part of this book, write up what you found as if `lab.local` were a client: the SMB-signing finding, the Kerberoastable service account, the shared local admin password, the short BloodHound path to Domain Admins. Rate them, chain them into a narrative ("from an unprivileged foothold to Domain Admin in four steps"), and write the remediations. Doing this turns a pile of commands into the professional artefact that actually protects an organisation — and it is the habit that separates someone who can run tools from someone who can do the job.

## Exercises

1. Write a one-page executive summary for a fictional engagement against `lab.local`, assuming you reached Domain Admin. No jargon; business impact and top three priorities only.
2. Write a full finding (title, rating, affected, description, reproduction, impact, remediation) for the Kerberoastable `svc_sql` account, modelled on Section 17.3.
3. Write the attack narrative that chains your lab findings from unprivileged foothold to Domain Admin. Then explain why the chain's severity is higher than any single finding's.
4. For three of your lab findings, write remediations specific enough that an administrator could implement each without asking you a follow-up question.

## Solutions

1. A strong summary states the bottom line first ("an attacker starting with no credentials on the internal network was able to gain complete control of the Windows domain within the test window"), names the few root causes in business terms (missing network segmentation and logging, weak service-account passwords, reused local admin passwords), and gives three prioritised actions, avoiding all technical jargon. The test is whether a non-technical director would know what to worry about and what to fund.
2. A good finding rates it High, names `svc_sql` and the affected SPN service, describes that any domain user can request and offline-crack its ticket, reproduces it with the `GetUserSPNs`/`hashcat` steps and evidence, explains the impact (compromise of the SQL service account and whatever it can reach, a step toward domain compromise), and remediates with "convert to a gMSA or set a 25+ character random password; disable RC4 for Kerberos", with a reference.
3. The narrative walks the reader: poisoned LLMNR → captured NTLM → relayed to an unsigned file server → local admin → dumped a shared local admin hash → pass-the-hash to a server where a Domain Admin had a session → stole that token → Domain Admin. Its severity exceeds any single link because the business impact is total domain compromise, which no individual "medium" finding conveys; the chain is the real risk, and rating only the parts would understate it.
4. Specific remediations name the exact control: "Enable the Group Policy setting *Microsoft network server: Digitally sign communications (always)* on all servers"; "Deploy LAPS via the official GPO template so each machine has a unique local administrator password"; "Set the domain lockout policy to 10 attempts per 15 minutes and deploy a banned-password list via Azure AD Password Protection". Each is actionable with no further questions — the mark of a remediation that will actually be done.

---

# Appendices
