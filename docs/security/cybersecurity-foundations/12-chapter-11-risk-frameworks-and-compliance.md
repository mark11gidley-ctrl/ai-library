# Chapter 11: Risk, frameworks and compliance


No organisation can do everything, so security is a series of choices about where to spend limited money and attention. Risk management is how those choices are made deliberately. Frameworks give a structure so nothing important is forgotten, and laws and regulations set minimum requirements that carry penalties. This chapter turns the idea of risk from Chapter 1 into a working method, then surveys the frameworks and laws every security professional meets.

## 11.1 The risk management cycle

Risk management is a continuous cycle with five steps:

1. **Identify** assets, threats and vulnerabilities (Chapter 1’s vocabulary), often through threat modelling (Chapter 2), vulnerability scanning, audits and incident history.
2. **Analyse** each risk’s likelihood and impact.
3. **Evaluate** risks against the organisation’s **risk appetite**: how much risk its leaders are willing to accept in pursuit of their goals. A start-up racing to market and a nuclear power station have very different appetites.
4. **Treat** each risk, choosing one of the four responses from Section 2.8: mitigate, avoid (eliminate), transfer or accept.
5. **Monitor and review**, because threats, systems and the business all change.

The results are recorded in a **risk register**: a list of risks with their scores, owners, treatments and status. A named **risk owner**, usually a business leader rather than the security team, is accountable for each risk, because the decision to accept a risk is a business decision. Security teams advise; leaders decide.

Two terms matter for every risk. **Inherent risk** is the level before any controls; **residual risk** is what remains after them. Controls rarely reduce risk to zero, and the residual risk is what leaders formally accept.

## 11.2 Qualitative and quantitative analysis

Most organisations analyse risk **qualitatively**, scoring likelihood and impact on a simple scale such as 1 to 5 and multiplying them. It is fast and easy to communicate, though the numbers are judgements, not measurements. A small risk register shows the method:

```python
"""A small risk register: score risks, apply controls, and rank what to fix first."""
LEVELS = {1: "Very low", 2: "Low", 3: "Medium", 4: "High", 5: "Very high"}

# (risk, likelihood 1-5, impact 1-5, planned control, likelihood after, impact after)
RISKS = [
    ("Ransomware encrypts file servers",   4, 5, "Immutable backups + EDR",       2, 3),
    ("Email account phished",              5, 4, "Phishing-resistant MFA",        2, 4),
    ("Fake invoice payment (BEC)",         4, 4, "Call-back verification rule",   1, 4),
    ("Laptop stolen",                      3, 3, "Full-disk encryption",          3, 1),
    ("Website down for a day (DDoS)",      2, 3, "CDN with DDoS protection",      1, 2),
    ("Insider copies customer list",       2, 4, "Access review + DLP alerts",    1, 4),
]

def band(score):
    return "HIGH" if score >= 15 else "MEDIUM" if score >= 8 else "LOW"

print(f"{'Risk':34} {'Inherent':>10} {'Residual':>10}  Control")
rows = []
for name, l, i, control, l2, i2 in RISKS:
    inherent, residual = l * i, l2 * i2
    rows.append((inherent - residual, name, inherent, residual, control))
    print(f"{name:34} {inherent:3} {band(inherent):6} {residual:3} {band(residual):6}  {control}")

print("\nControls ranked by risk reduction:")
for reduction, name, inherent, residual, control in sorted(rows, reverse=True):
    print(f"  {reduction:2} points  {control:30} ({name})")

# Quantitative view of one risk: annualised loss expectancy
asset_value = 400_000          # value of the business systems and data at risk, in dollars
exposure_factor = 0.5          # fraction of that value lost in one incident
aro_before, aro_after = 0.3, 0.05   # expected incidents per year
sle = asset_value * exposure_factor
print(f"\nRansomware: SLE ${sle:,.0f}; ALE before ${sle * aro_before:,.0f}, after ${sle * aro_after:,.0f}")
print(f"A control costing under ${sle * (aro_before - aro_after):,.0f} a year pays for itself")
```

Output:

```text
Risk                                 Inherent   Residual  Control
Ransomware encrypts file servers    20 HIGH     6 LOW     Immutable backups + EDR
Email account phished               20 HIGH     8 MEDIUM  Phishing-resistant MFA
Fake invoice payment (BEC)          16 HIGH     4 LOW     Call-back verification rule
Laptop stolen                        9 MEDIUM   3 LOW     Full-disk encryption
Website down for a day (DDoS)        6 LOW      2 LOW     CDN with DDoS protection
Insider copies customer list         8 MEDIUM   4 LOW     Access review + DLP alerts

Controls ranked by risk reduction:
  14 points  Immutable backups + EDR        (Ransomware encrypts file servers)
  12 points  Call-back verification rule    (Fake invoice payment (BEC))
  12 points  Phishing-resistant MFA         (Email account phished)
   6 points  Full-disk encryption           (Laptop stolen)
   4 points  CDN with DDoS protection       (Website down for a day (DDoS))
   4 points  Access review + DLP alerts     (Insider copies customer list)

Ransomware: SLE $200,000; ALE before $60,000, after $10,000
A control costing under $50,000 a year pays for itself
```

Notice how different controls reduce different factors. Encryption on laptops does not make theft less likely, but it slashes the impact, because a stolen encrypted laptop exposes no data. The call-back rule leaves the impact of a successful fraud unchanged but makes success very unlikely. Thinking in terms of likelihood and impact separately helps choose the right control.

**Quantitative** analysis puts money on risk. The classic formulas, shown at the end of the program, are:

- **Single loss expectancy (SLE)** = asset value × **exposure factor** (the fraction lost in one incident).
- **Annualised rate of occurrence (ARO)**: how many times a year the event is expected; 0.3 means roughly once every three years.
- **Annualised loss expectancy (ALE)** = SLE × ARO.

The difference in ALE before and after a control is the most you should pay for it each year. In the example, a ransomware defence that cuts the expected rate from 0.3 to 0.05 a year is worth up to $50,000 a year. Real quantification uses ranges and probability distributions rather than single numbers; the **FAIR** (Factor Analysis of Information Risk) model is the most widely used method. Quantitative analysis is harder, because good data on likelihood is scarce, but it speaks the language of finance and helps leaders compare security with other investments.

## 11.3 Risk treatment in practice

The four treatments apply to every risk:

| Treatment | Example |
| --- | --- |
| Mitigate | Deploy MFA to reduce the likelihood of account takeover |
| Avoid | Stop collecting customers’ dates of birth, which the business does not need |
| Transfer | Use a payment processor so card data never touches your systems; buy cyber insurance |
| Accept | Accept that a public marketing website might be defaced, given its low impact, and record the decision |

**Cyber insurance** deserves a note. It can cover incident response costs, legal fees, business interruption and sometimes extortion payments. Insurers now require evidence of baseline controls, typically MFA, EDR, tested backups and patching, before they will offer cover, which has made insurance a powerful driver of security improvement in smaller organisations. Insurance transfers financial loss, not responsibility: reputational damage and legal duties remain.

## 11.4 Security governance and policy

**Governance** is how an organisation directs and oversees security: who is accountable, how decisions are made, and how leaders know whether security is working. Typical roles are a board that sets risk appetite and asks hard questions, a **chief information security officer (CISO)** who leads the programme, risk owners in the business, and everyone else, who must follow policy.

Governance is written down in a hierarchy of documents:

| Document | Purpose | Example |
| --- | --- | --- |
| Policy | High-level statement of intent and rules, approved by leadership | “All access to company systems requires multi-factor authentication.” |
| Standard | Specific, mandatory requirements that implement a policy | “MFA must use FIDO2 security keys or passkeys for administrators.” |
| Procedure | Step-by-step instructions | How to enrol a new security key |
| Guideline | Recommended, non-mandatory advice | Tips on choosing a passphrase |

Common policies include an acceptable use policy, an information security policy, data classification, access control, incident response, business continuity and supplier security. Policies that nobody reads or follows are worse than useless, because they create false confidence; good ones are short, clear and backed by controls that make compliance the easy path.

**Data classification** underpins much of this: labelling information as, for example, Public, Internal, Confidential or Restricted, with handling rules for each, so that controls match the value of the data.

## 11.5 Security frameworks

A **framework** is a structured set of practices that helps an organisation build and assess a security programme. You do not need to invent one. The main ones:

### NIST Cybersecurity Framework 2.0

The **NIST Cybersecurity Framework (CSF)**, first published in 2014 for US critical infrastructure and now used worldwide by organisations of every size, was updated to version 2.0 in February 2024. It organises cybersecurity outcomes into six **functions** ([NIST CSWP 29](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)):

| Function | Outcome | Example categories |
| --- | --- | --- |
| Govern (GV) | The organisation’s cybersecurity strategy, expectations and policy are established, communicated and monitored | Organisational context, risk management strategy, roles, policy, oversight, supply chain risk management |
| Identify (ID) | The current cybersecurity risks are understood | Asset management, risk assessment, improvement |
| Protect (PR) | Safeguards to manage risks are used | Identity and access control, awareness and training, data security, platform security, resilience |
| Detect (DE) | Possible attacks and compromises are found and analysed | Continuous monitoring, adverse event analysis |
| Respond (RS) | Action is taken on detected incidents | Incident management, analysis, communication, mitigation |
| Recover (RC) | Affected assets and operations are restored | Recovery plan execution, recovery communication |

Version 2.0 added Govern, recognising that security is a leadership and risk issue, not just a technical one, and gave supply chain risk its own category. The CSF describes outcomes, not specific controls, so organisations use **profiles** to describe their current state and their target, then plan how to close the gap.

### ISO/IEC 27001

**ISO/IEC 27001** is the leading international standard for an **information security management system (ISMS)**: the policies, processes and controls an organisation uses to manage security risk, run as a continuous improvement cycle. Organisations can be **certified** against it by accredited auditors, which is why customers and partners often ask for it. The 2022 edition’s Annex A lists 93 reference controls grouped into four themes: organisational, people, physical and technological. The companion standard ISO/IEC 27002 explains each control in detail.

### CIS Critical Security Controls

The **CIS Controls**, from the Center for Internet Security, are a prioritised list of concrete actions. Version 8.1 has 18 controls containing 153 safeguards, divided into three **implementation groups**. **IG1**, called essential cyber hygiene, has 56 safeguards that every organisation should implement, including inventories of hardware and software, secure configuration, account management, data recovery and awareness training. IG2 and IG3 add safeguards for organisations with more resources and higher risk. For a small organisation unsure where to start, IG1 is an excellent answer.

### Others you will meet

- **NIST SP 800-53**: a large catalogue of security and privacy controls used across the US federal government and beyond, with **SP 800-171** for protecting controlled unclassified information in contractors’ systems.
- **SOC 2**: an audit report, defined by the American Institute of CPAs, on a service organisation’s controls against the trust services criteria (security, availability, processing integrity, confidentiality and privacy). SaaS companies are routinely asked for one.
- **COBIT** for IT governance, and **ITIL** for IT service management, which overlap with security in change and incident management.
- Sector frameworks, such as the **NERC CIP** standards for the North American power grid.

These frameworks overlap heavily, and organisations map them to each other so that one control (for example, MFA) satisfies requirements in several at once.

## 11.6 Laws and regulations

Security is also a legal obligation. The landscape varies by country and sector, and this section is an orientation, not legal advice. The most widely encountered:

| Law or regulation | Scope | Key security requirements |
| --- | --- | --- |
| **GDPR** (EU General Data Protection Regulation, 2018) and **UK GDPR** | Personal data of people in the EU or UK, wherever the organisation is | “Appropriate technical and organisational measures”; data protection by design; notify the regulator of a personal data breach within 72 hours where required; fines up to 20 million euros or 4% of global annual turnover |
| **PCI DSS** (Payment Card Industry Data Security Standard) v4.0.1 | Anyone who stores, processes or transmits payment card data; a contractual industry standard, not a law | 12 requirements covering networks, data protection, vulnerability management, access control, monitoring and policy; all version 4 requirements in force since March 2025 |
| **HIPAA** Security Rule (US) | Health information handled by healthcare providers, insurers and their business associates | Administrative, physical and technical safeguards; breach notification |
| **NIS2 Directive** (EU) | Essential and important entities in sectors such as energy, transport, health, digital infrastructure and manufacturing | Risk management measures, supply chain security, incident reporting (early warning within 24 hours), management accountability |
| **DORA** (EU Digital Operational Resilience Act), applying from January 2025 | Financial entities and their critical technology providers | ICT risk management, incident reporting, resilience testing, third-party risk |
| **Cyber Resilience Act** (EU) | Manufacturers of products with digital elements sold in the EU | Security by design, vulnerability handling, support periods; reporting of actively exploited vulnerabilities since 11 September 2026, main obligations from 11 December 2027 |
| **SEC cybersecurity disclosure rules** (US) | Public companies | Disclose material cybersecurity incidents, generally within four business days of determining materiality; describe risk management and governance annually |
| US state breach notification laws; **CCPA/CPRA** (California) | Personal information of state residents | Notify affected people of breaches; reasonable security; privacy rights |

([European Commission: Cyber Resilience Act](https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act)). Two trends run through recent regulation. Responsibility is moving up, to boards and senior managers who can be held personally accountable. And it is moving to suppliers, with software makers expected to ship secure products rather than leave customers to cope. The EU AI Act adds requirements, including cybersecurity and robustness, for high-risk AI systems; the AI safety and governance book in this library covers it.

**Compliance** means meeting these requirements and being able to prove it. It is necessary but not the same as security. An organisation can pass an audit and still be breached, because audits sample controls at a point in time and frameworks set minimums. Good programmes treat compliance as a by-product of managing real risk well, not as the goal.

## 11.7 Business continuity and disaster recovery

Some incidents cannot be prevented, so organisations plan how to keep going. **Business continuity planning (BCP)** keeps critical business functions running during a disruption; **disaster recovery (DR)** restores the IT systems they depend on. Both start with a **business impact analysis** that identifies critical processes and sets two targets for each:

- **Recovery time objective (RTO)**: the maximum acceptable time to restore the process. For a hospital’s patient records, minutes; for an internal wiki, days.
- **Recovery point objective (RPO)**: the maximum acceptable data loss, measured in time. An RPO of one hour means backups or replication at least hourly.

These targets drive the design of backups, redundancy and recovery sites, and they must be tested through exercises. Ransomware has made this planning a core security concern: a plan that assumes the backup servers and the identity system are available fails if the attacker destroyed both.

## 11.8 Worked example: a first-year security plan for a small company

A 60-person marketing agency wins a contract with a bank, which requires evidence of a security programme within a year. It has no security staff. A practical plan using this chapter:

1. **Govern.** The managing director becomes the accountable executive; an operations manager is given part-time responsibility for security with an outside adviser. A one-page information security policy is approved, with acceptable use, access control and incident response policies.
2. **Identify.** Build an inventory of devices, SaaS applications and data. Classify client data as Confidential. Run a risk assessment workshop and create the risk register, similar to Section 11.2, with owners for each risk.
3. **Protect.** Implement CIS Controls IG1, starting with the controls that cut the top risks: SSO with phishing-resistant MFA on all SaaS, managed devices with disk encryption and automatic updates, EDR, a password manager, and a payment verification procedure.
4. **Detect.** Enable and centralise audit logs from the identity provider, email and EDR, with alerts reviewed by a managed detection and response service.
5. **Respond and recover.** Write a short incident response plan with contacts (insurer, legal adviser, the bank’s security team), immutable backups of key systems with a tested restore, and a tabletop exercise (Chapter 12).
6. **Assure.** Map the controls to the bank’s questionnaire and to NIST CSF 2.0; consider ISO 27001 certification in year two. Buy cyber insurance once the insurer’s baseline controls are in place.

The agency ends the year with lower risk, a credible answer for its client, and a programme it can grow. The order matters: govern and identify first, so that the protection budget goes to the risks that matter.

## Exercises

1. Explain the difference between inherent and residual risk, and why a business leader rather than the security team should accept residual risk.
2. Add two risks of your own to `risk_register.py` with controls, and rerun it. Then change the program to print a 5 by 5 matrix showing how many risks fall in each likelihood and impact cell.
3. A laptop fleet worth $300,000 contains customer data. A stolen unencrypted laptop costs an estimated $150,000 in breach costs; about two are stolen each year. Disk encryption reduces the cost of each theft to $2,000. Calculate the ALE before and after, and the maximum worthwhile annual cost of encryption.
4. For each of these, say which risk treatment it is: (a) moving card payments to a hosted payment page; (b) deciding not to launch a feature that would store passport scans; (c) installing EDR; (d) formally recording that an old printer cannot be patched and will be isolated until replacement next year.
5. Name the six NIST CSF 2.0 functions and give one activity for each in a school.
6. Explain why an organisation could be ISO 27001 certified and still suffer a major breach.
7. A European online retailer of 300 staff suffers a breach of customer records. Which laws and standards in Section 11.6 are likely to apply, and what deadlines might it face?
8. Set an RTO and an RPO for (a) a hospital pharmacy system, (b) a company’s payroll system, and (c) a staff intranet, and justify each.

## Key takeaways

- Risk management is a cycle: identify, analyse, evaluate against appetite, treat, monitor. Record it in a risk register with business owners.
- Qualitative scoring is quick; quantitative methods such as ALE and FAIR put risk in financial terms.
- Treat each risk by mitigating, avoiding, transferring or accepting it, and choose controls that cut likelihood or impact where it matters most.
- Governance sets accountability and policy; policies, standards, procedures and guidelines turn intent into action.
- NIST CSF 2.0, ISO 27001 and the CIS Controls are the main frameworks; CIS IG1 is the best starting point for small organisations.
- Laws such as GDPR, NIS2, DORA and the Cyber Resilience Act make security a legal duty with growing personal accountability. Compliance is necessary but not the same as security.
- Business continuity and disaster recovery, with tested RTOs and RPOs, ensure the organisation survives what it cannot prevent.
