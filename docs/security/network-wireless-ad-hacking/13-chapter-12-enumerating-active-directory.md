# Chapter 12: Enumerating Active Directory


With a single valid domain credential — the kind you might get from a cracked WPA2 passphrase that matched a reused password, a poisoned LLMNR hash, or a weak account found by spraying — you can read the directory and find the path from where you are to where you want to be. This chapter is that enumeration, and its centrepiece is the idea that turned AD attacks from an art into a map: treating the domain as a **graph** of who-can-control-whom, and finding the shortest path to Domain Admins.

## 12.1 What you are looking for

Enumeration in AD is not random data-gathering; it is building the graph. You want:

- Every **user** and their attributes (service accounts, accounts that do not need pre-auth, stale accounts, descriptions that contain passwords — it happens).
- Every **group** and its (nested) membership, especially the privileged ones.
- Every **computer** and who is a local admin on it.
- **Sessions**: which users are currently logged on where (a Domain Admin's session on a workstation you can reach is a goldmine).
- **Rights and ACLs**: who has `GenericAll`, `WriteDacl`, `ForceChangePassword` and similar over whom — the non-obvious control relationships.

The last two are what separate modern AD attacks from old ones: the win is rarely a direct exploit, it is a *chain* of legitimate-looking rights that leads, hop by hop, to the top.

## 12.2 Classic enumeration tools

Before the graph, the direct queries. With a credential, the Impacket and netexec tool suites read the directory over LDAP and SMB:

```
kali> netexec ldap 10.10.0.10 -u bob -p 'Summer2026!' --users
kali> netexec ldap 10.10.0.10 -u bob -p 'Summer2026!' --groups
kali> netexec smb  10.10.0.0/24 -u bob -p 'Summer2026!' --loggedon-users
kali> GetADUsers.py -all lab.local/bob:'Summer2026!' -dc-ip 10.10.0.10
kali> ldapsearch -x -H ldap://10.10.0.10 -D 'bob@lab.local' -w 'Summer2026!' \
        -b 'dc=lab,dc=local' '(objectClass=user)' sAMAccountName servicePrincipalName
```

**not run** (no domain in the writing sandbox). The last query is how you find Kerberoastable accounts: users with a `servicePrincipalName` set. In the lab, `svc_sql` shows up here because you gave it an SPN in Chapter 2.

## 12.3 BloodHound: the domain as a graph

**BloodHound** changed AD attacking permanently by modelling the domain as a directed graph: nodes are users, groups, computers and OUs; edges are rights that an attacker can use — `MemberOf`, `AdminTo`, `HasSession`, `GenericAll`, `WriteDacl`, `CanRDP`, and dozens more. Once the graph exists, "how do I get from this user to Domain Admins?" becomes a shortest-path query a computer answers instantly, even when the path is six non-obvious hops through nested groups and borrowed sessions that no human would spot.

Collecting the graph is done by a **collector** that runs the LDAP and SMB queries for you and outputs JSON:

```
kali> bloodhound-python -u bob -p 'Summer2026!' -d lab.local -ns 10.10.0.10 -c All
# or, run on a Windows foothold:
C:\> SharpHound.exe -c All
```

**not run.** You then load the JSON into the BloodHound UI (or BloodHound Community Edition) and run queries like "Shortest Paths to Domain Admins" or "Find Principals with DCSync Rights". The UI draws the path; you read off the hops to execute.

## 12.4 The graph idea, in code you can run

To make the graph concrete rather than magical, here is a shortest-path search over a tiny hand-built AD graph — the same breadth-first search BloodHound runs, minus the thousands of nodes. Each edge is an attacker-usable right.

```python
from collections import deque

edges = {
    "BOB@LAB":      [("MemberOf", "HELPDESK@LAB")],
    "HELPDESK@LAB": [("GenericAll", "WS01$")],      # helpdesk fully controls WS01
    "WS01$":        [("HasSession", "ALICE@LAB")],  # Alice (a DA) is logged on to WS01
    "ALICE@LAB":    [("MemberOf", "DOMAIN ADMINS@LAB")],
}

def shortest_path(start, goal):
    q = deque([(start, [start])]); seen = {start}
    while q:
        node, path = q.popleft()
        if node == goal:
            return path
        for right, nxt in edges.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, path + [f"-[{right}]->", nxt]))
    return None

print(" ".join(shortest_path("BOB@LAB", "DOMAIN ADMINS@LAB")))
```

Run output:

```
BOB@LAB -[MemberOf]-> HELPDESK@LAB -[GenericAll]-> WS01$ -[HasSession]-> ALICE@LAB -[MemberOf]-> DOMAIN ADMINS@LAB
```

Read that path as an attack plan: `bob` is in Helpdesk; Helpdesk has `GenericAll` over `WS01$` (so you can control that computer); a Domain Admin, `alice`, has a live session on `WS01`, so controlling the machine lets you steal her token or credentials; `alice` is in Domain Admins. Four hops from an ordinary user to the top, none of them an "exploit" — every edge is a legitimate right, misconfigured. This is why AD defence is about *removing edges* (excess rights, admin sessions on workstations) as much as patching.

## 12.5 Reading paths like an attacker and a defender

Each BloodHound edge type is a technique and a fix:

| Edge | What it means | Attacker uses it to | Defender removes it by |
| --- | --- | --- | --- |
| `MemberOf` | Group membership | Inherit the group's rights | Trimming group membership; no nesting into privileged groups |
| `AdminTo` | Local admin on a computer | Run code / dump creds there | Least-privilege local admin; LAPS |
| `HasSession` | A user is logged on there | Steal that user's token/creds | Keep admins off workstations (tiering) |
| `GenericAll` / `WriteDacl` | Full/ACL control of an object | Reset passwords, add SPNs, take over | Audit and remove excessive ACLs |
| `ForceChangePassword` | Can reset a user's password | Take over that account | Remove the right where not needed |

A defender runs BloodHound too — on their own domain — and works to cut the shortest paths to Tier 0 (the DCs and Domain Admins) until none is short. "BloodHound says your shortest path to DA is 2 hops" is a finding that motivates real change.

## Detect and defend

**Detect.** Heavy enumeration has signatures: a single account performing large LDAP queries that enumerate all users/groups, SharpHound's characteristic burst of LDAP and SMB session-enumeration traffic across many hosts, and anonymous or unusual LDAP binds. Microsoft Defender for Identity and similar tools specifically flag "reconnaissance using directory services" and mass session enumeration. Honeytoken accounts (a fake "admin" that nothing should ever query) turn enumeration into a high-confidence alert.

**Defend.** You cannot forbid LDAP reads without breaking Windows, so defence is about shrinking the graph and watching for collection:

- **Cut the edges.** Remove excess group memberships and ACLs; this is the single highest-value AD hardening activity. Run BloodHound against your own domain and eliminate short paths to Tier 0.
- **Tiered administration** (Chapter 16): never let Domain Admin credentials land on workstations, which removes the `HasSession` goldmine.
- **Monitor for mass enumeration** with Defender for Identity or equivalent, and plant honeytokens.
- **Least privilege on service accounts** so a cracked service account does not have `GenericAll` over half the domain.

## Exercises

1. With `bob`'s credential, enumerate all users and groups in `lab.local` over LDAP. Find the account with a `servicePrincipalName` — this is your Kerberoasting target for Chapter 13.
2. Run `bloodhound-python` (or SharpHound) against the lab, load the data, and run "Shortest Paths to Domain Admins". How many hops is it, and what are the edges?
3. Run the Section 12.4 code, then add an edge giving `SVC_SQL@LAB` `GenericAll` over `ALICE@LAB` and re-run. Did a shorter path appear? What does that tell you about adding rights to service accounts?
4. For each edge on your lab's shortest path to Domain Admins, name the concrete defensive change that would remove it.

## Solutions

1. The LDAP user enumeration lists every account; filtering for `servicePrincipalName` returns `svc_sql` (SPN `MSSQLSvc/files01.lab.local:1433`). That one attribute is what makes the account Kerberoastable.
2. The exact answer depends on the deliberate weaknesses you configured, but if you set up the Chapter 2 lab you should see a short path through the shared local admin or a privileged group — often 2–4 hops. Reading the edges tells you the attack sequence.
3. Adding `SVC_SQL -[GenericAll]-> ALICE` creates a new one-hop-from-DA route for anyone who can become `svc_sql` (which Kerberoasting may allow). It demonstrates that each right you grant a service account can create a brand-new shortest path to Domain Admins — which is why over-privileged service accounts are so dangerous.
4. Typical answers: `MemberOf` into a privileged group → remove the membership or de-nest the group; `GenericAll`/`WriteDacl` → remove the excessive ACL; `HasSession` of a Domain Admin on a workstation → enforce tiering so DAs never log on to workstations; `AdminTo` via a shared local admin password → deploy LAPS so every machine has a unique one.
