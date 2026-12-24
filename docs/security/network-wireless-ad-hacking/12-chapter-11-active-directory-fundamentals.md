# Chapter 11: Active Directory fundamentals


Active Directory (AD) is the identity and access system that runs most corporate Windows networks. It decides who every user and computer is, what they are allowed to do, and how they prove it. Attackers target it because owning AD means owning the organisation: one path from an ordinary user to "Domain Admin" can mean control of every machine. You cannot attack — or defend — what you do not understand, so this chapter builds the model the rest of Part IV stands on.

## 11.1 Domains, trees and forests

A **domain** is a boundary of administration and replication — a set of users, computers and groups that share a directory database and security policy, named like a DNS domain (`lab.local`). The servers that hold the database and answer authentication requests are **domain controllers (DCs)**. Every DC has a full, replicated copy of the domain database.

Domains combine into **trees** (domains sharing a contiguous namespace) and **forests** (one or more trees under a common schema and configuration). The **forest**, not the domain, is the real security boundary: trusts between domains in a forest are automatic and transitive, so compromising one domain often threatens the forest. In the lab you have a single domain in a single forest, which is plenty to learn on.

## 11.2 Objects: users, computers, groups

Everything in AD is an **object** with attributes. The ones that matter most to an attacker:

- **Users** — people and service accounts. Each has a `sAMAccountName` (the login name), a password (stored as hashes on the DC), and attributes like `servicePrincipalName` that turn out to be attackable.
- **Computers** — every domain-joined machine is an object with its own account (shown with a trailing `$`, like `WS01$`) and its own password that it rotates automatically.
- **Groups** — collections that grant rights. **Domain Admins**, **Enterprise Admins** and **Administrators** are the crown jewels; membership in them is effectively total control. Groups nest, which is how a seemingly minor group can, several hops away, lead to Domain Admins (Chapter 12's whole point).

Objects live in a tree of **Organisational Units (OUs)**, which is also how Group Policy is targeted.

## 11.3 Security identifiers (SIDs) and RIDs

Windows identifies every principal by a **Security Identifier (SID)**, not by name — names can change, SIDs do not. A SID looks like `S-1-5-21-<domain>-<RID>`. The domain part is unique to your domain; the trailing **RID** (relative identifier) names the principal within it. Some RIDs are well-known: RID 500 is the built-in Administrator, 512 is Domain Admins. Attacks like DCSync and golden tickets (Chapter 15) manipulate SIDs directly, so it is worth knowing that access checks ultimately compare SIDs, not names.

## 11.4 How authentication works: NTLM and Kerberos

AD supports two authentication protocols, and both are attacked in this book.

**NTLM** is the older challenge-response scheme. The server sends a challenge; the client proves it knows the password by responding with a value computed from the password's **NT hash** (the MD4 of the password — exactly the hash you will compute in Chapter 13). NTLM's fatal properties for a defender: the response is derived from the hash, so the hash is *password-equivalent* (this is what makes "pass-the-hash" possible), and NTLM can be **relayed** (Chapter 14). Microsoft is actively deprecating NTLM, but it is still widely enabled.

**Kerberos** is the default and the more secure of the two, and understanding it is the key to Part IV. The cast:

- The **Key Distribution Center (KDC)**, which runs on every DC.
- A **ticket**, a blob the KDC issues that proves who you are to a service, encrypted so you cannot forge it.

The flow, simplified:

1. **AS-REQ / AS-REP.** At login, the client proves knowledge of its password to the KDC and receives a **Ticket Granting Ticket (TGT)**, encrypted with the secret of a special account, `krbtgt`.
2. **TGS-REQ / TGS-REP.** To use a service (say the file share on `files01`), the client presents its TGT and asks the KDC for a **service ticket** for that service's SPN. The KDC returns a ticket encrypted with the *service account's* key.
3. **AP-REQ.** The client presents the service ticket to the service, which decrypts it with its own key and is satisfied.

Three attack-relevant facts fall straight out of this. The TGT is encrypted with `krbtgt`'s key, so anyone who steals `krbtgt`'s hash can forge any TGT — a **golden ticket**. A service ticket is encrypted with the service account's key, which for a user service account is derived from its password, so a captured service ticket can be cracked offline to recover that password — **Kerberoasting**. And the AS-REP step, for accounts that do not require pre-authentication, hands out a value an attacker can crack — **AS-REP roasting**. Chapters 13 and 15 are those three facts, weaponised in the lab.

## 11.5 Service Principal Names (SPNs)

A **Service Principal Name** maps a service instance to the account that runs it — for example `MSSQLSvc/files01.lab.local:1433` pointing at `svc_sql`. Kerberos uses the SPN to know which account's key to encrypt a service ticket with. SPNs matter to attackers because any authenticated user can *ask* for a service ticket for any SPN, and if the SPN belongs to a user account (as service accounts often do), the returned ticket is crackable offline — that is Kerberoasting, and it is why you deliberately gave `svc_sql` an SPN in Chapter 2.

## 11.6 LDAP and the directory database

The directory is a database you query with **LDAP**. Users, groups, computers and their attributes are all readable over LDAP, and — crucially — **any authenticated domain user can read almost all of it**. That is by design (applications need to look things up), but it means a single low-privileged credential lets an attacker enumerate the entire domain: every user, every group, every computer, every trust, and the relationships between them. Chapter 12 is this enumeration.

## 11.7 Group Policy

**Group Policy Objects (GPOs)** push configuration and security settings to users and computers across OUs. They are powerful — they can deploy scripts, set local group membership, configure security. That power makes them a target: an attacker who can edit a GPO applied to many machines can run code on all of them. We note GPO abuse in Chapter 15 as a privilege-escalation path.

## Exercises

1. On `dc01`, list the members of Domain Admins and note the SID of the domain and the RID of the Administrator account (`Get-ADUser Administrator`). Why does Windows check access by SID rather than name?
2. Draw the Kerberos AS/TGS/AP flow from memory, labelling which key encrypts the TGT and which encrypts a service ticket.
3. Explain why `krbtgt`'s hash is the most dangerous secret in the domain.
4. Why can any ordinary domain user enumerate nearly the whole directory over LDAP, and why is that a problem even though it is "by design"?

## Solutions

1. Domain Admins should contain `alice` (and the built-in Administrator). The Administrator's RID is 500 and Domain Admins' is 512, appended to the domain SID. Windows uses SIDs because they are immutable and unique; names and group memberships can be renamed or re-created, but a SID always refers to the same principal, so access checks must compare SIDs to be correct.
2. AS-REQ/AS-REP yields a TGT encrypted with the `krbtgt` account's key; TGS-REQ/TGS-REP yields a service ticket encrypted with the target service account's key; AP-REQ presents that service ticket to the service, which decrypts it with its own key. The two different encryption keys are what make golden tickets (krbtgt) and Kerberoasting (service account) possible.
3. The TGT — the token that proves identity to the KDC — is encrypted with `krbtgt`'s key. Anyone with that key can forge a valid TGT for *any* user, including a non-existent Domain Admin, with a long lifetime: a golden ticket. Because `krbtgt`'s password is almost never changed, stealing its hash is near-permanent domain control until it is reset twice.
4. AD is a directory meant to be queried, so read access to most attributes is granted to all authenticated users by default. That means one valid credential — however low-privileged — reveals the entire map: users, groups, computers and the privilege relationships between them, which is precisely the information an attacker needs to find a path to Domain Admins. "By design" does not make it safe; it makes enumeration the default first move.
