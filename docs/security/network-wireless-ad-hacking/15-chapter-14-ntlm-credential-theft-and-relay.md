# Chapter 14: NTLM, credential theft and relay


Kerberos is the default, but NTLM is still enabled almost everywhere, and it carries two of the most reliable attacks in a Windows network: **relay** and **pass-the-hash** (pass-the-hash is in Chapter 15, with the other lateral-movement techniques). This chapter covers how NTLM authentication works, why it can be relayed, and — because it is the usual *way in* with no credential at all — **password spraying**, with the lockout arithmetic worked out so you spray safely in the lab instead of locking out a domain.

## 14.1 How NTLM authentication works

NTLM is a challenge-response protocol:

1. The client tells the server who it is (**NEGOTIATE**).
2. The server sends a random **challenge** (**CHALLENGE**).
3. The client computes a response from the challenge and its **NT hash** (the MD4 from Chapter 13) and sends it back (**AUTHENTICATE**). The server (or a DC) checks it.

Two consequences drive everything in this chapter. First, the response is computed from the **NT hash**, not the plaintext — so possessing the hash is as good as possessing the password (pass-the-hash). Second, the client will authenticate to **whatever server it connected to**, and NTLM has no binding to the specific service — so if an attacker can get a victim to authenticate to *them*, they can pass that authentication on to a different server (relay).

## 14.2 Capturing NTLM authentication

You met the capture in Chapter 6: **LLMNR/NBT-NS poisoning** with `responder`. When a victim mistypes a share name or a stale reference causes a broadcast name lookup, the attacker answers, the victim tries to authenticate, and `responder` collects the NTLMv2 challenge-response:

```
kali> sudo responder -I eth0
[+] Listening for events...
[SMB] NTLMv2-SSP Client   : 10.10.0.20
[SMB] NTLMv2-SSP Username : LAB\bob
[SMB] NTLMv2-SSP Hash     : bob::LAB:1122...:A1B2...:0101...
```

**not run.** That captured NTLMv2 hash can be cracked offline (`hashcat -m 5600`) if the password is weak — or, far more powerfully, **relayed** without cracking at all.

## 14.3 NTLM relay

Relay is the elegant, dangerous one. Instead of cracking the captured authentication, the attacker **forwards it live** to another server and authenticates *as the victim* there. The classic chain:

1. The attacker poisons name resolution (or coerces authentication — see below) so a victim authenticates to the attacker's machine.
2. The attacker relays that authentication to a *third* server where the victim has access.
3. If the victim is privileged on that server and the server does not require **SMB signing**, the attacker now has that access — often a SYSTEM shell or the ability to dump credentials.

Recall Chapter 5: `netexec` showed `files01` with `signing:False`. That is the relay target, because SMB signing is exactly what stops relay (a signed session cannot be forwarded). The tool is Impacket's `ntlmrelayx`:

```
kali> sudo ntlmrelayx.py -tf targets.txt -smb2support
# with responder's SMB/HTTP servers off so ntlmrelayx can take the connection
```

**not run.** Relay is devastating because it needs **no password and no cracking** — it borrows a live authentication. It is also the engine behind several named attacks that *coerce* a privileged machine (like a domain controller) into authenticating to the attacker, which, relayed to the right place, can escalate straight to domain compromise. This book names that these coercion techniques exist and that the fix is the same set of controls below; it does not provide a step-by-step domain-takeover chain, because a copy-paste path to owning a real company's domain is exactly the operational tradecraft Section 1.6 keeps out. In the lab, relaying a poisoned `bob` authentication to `files01` to list shares or get a shell is enough to see the mechanism and its defences.

## 14.4 Password spraying: the usual way in

Before any of this, the attacker often has no credential at all — just a list of usernames (from enumeration, or guessed from a naming convention like `first.last`). **Password spraying** tries *one* common password against *every* account, then waits and tries the next, staying under the lockout threshold. It is the inverse of brute-forcing one account, and it works because in any large population someone has chosen `Winter2026!`.

The whole art is not locking everyone out, which is loud and harmful. The arithmetic (run):

```python
def plan(users, threshold, window_min, passwords):
    rounds = len(passwords)
    attempts = users * rounds
    total_time_min = rounds * window_min
    return rounds, attempts, total_time_min

users, threshold, window_min = 500, 5, 30
passwords = ["Winter2026!", "Password1", "Company@123", "Autumn2026!"]
rounds, attempts, mins = plan(users, threshold, window_min, passwords)
print(f"accounts={users}, lockout threshold={threshold} per {window_min}min")
print(f"spray 1 password per account per {window_min}min window (margin under {threshold})")
print(f"{rounds} passwords -> {attempts} attempts over ~{mins} min ({mins/60:.1f} h)")
print("expected hits at a 1-in-50 weak-password rate: ~%.0f accounts" % (users*0.02))
```

Run output:

```
accounts=500, lockout threshold=5 per 30min
spray 1 password per account per 30min window (margin under 5)
4 passwords -> 2000 attempts over ~120 min (2.0 h)
expected hits at a 1-in-50 weak-password rate: ~10 accounts
```

The logic every spraying tool implements: never send more than `threshold - 1` attempts to any one account inside the lockout window, so leave margin and send *one* password per account per window, then wait out the window before the next password. With a realistic lockout policy, four careful passwords over a couple of hours can hand an attacker roughly ten valid credentials in a 500-account domain — and one of those ten may be a service account or an admin. The tools:

```
kali> netexec smb 10.10.0.10 -u users.txt -p 'Winter2026!' --continue-on-success
kali> kerbrute passwordspray -d lab.local users.txt 'Winter2026!'
```

**not run.** `kerbrute` sprays via Kerberos pre-auth, which is quieter and faster than SMB. Note the lab discipline: spray only your own domain, and watch the DC's lockout and logon events from the other side as you do.

## 14.5 Detect and defend

**Detect.** Password spraying is a distinctive pattern: many accounts each seeing a *single* failed logon from one source in a short window — **Event ID 4625** (failed logon) across many accounts, or **4771**/**4768** failures for Kerberos spraying. A rise in failures that is broad (many accounts) but shallow (one or two each) is spraying, as opposed to brute force (one account, many failures). NTLM relay and poisoning show as LLMNR/NBT-NS answers from an unexpected host and NTLM authentications arriving at a server from the wrong source. Defender for Identity flags both relay and spraying.

**Defend.**

- **Kill NTLM relay at the root**: require **SMB signing** on all servers (this alone stops SMB relay), enable **LDAP signing and channel binding**, and disable NTLM where you can in favour of Kerberos.
- **Disable LLMNR and NBT-NS** by Group Policy, removing the poisoning that feeds relay (the same fix as Chapter 6).
- **Against spraying**: enforce **strong passwords** and ban the predictable ones (`Season+Year!`, the company name) with a banned-password list; deploy **multi-factor authentication**, which makes a sprayed password far less useful; set a sensible **lockout policy** (but beware making it a self-inflicted DoS); and **alert on broad-shallow failed-logon patterns**.
- **Monitor and rate-limit** authentication from single sources across many accounts.

Notice that SMB signing and disabling LLMNR appear yet again — the same handful of controls defuse enumeration, MITM, poisoning and relay together.

## Exercises

1. Run the Section 14.4 code. Change the lockout threshold to 3 and the window to 60 minutes and recompute how long a safe four-password spray of 500 accounts takes. Why does a stricter lockout policy slow the attacker but not stop them?
2. In the lab, with `responder` running on Kali, trigger an LLMNR lookup from `ws01` (reference a non-existent share like `\\fileserver1\x`). Capture `bob`'s NTLMv2 hash and crack it with a wordlist containing his password.
3. Enable SMB signing on `files01`, then attempt to relay a captured authentication to it with `ntlmrelayx`. What happens, and why?
4. Perform a small password spray against your lab with `netexec`, then open the DC's security log and identify the spray by its Event ID 4625 pattern. How does it differ from a brute-force attempt against one account?

## Solutions

1. With threshold 3 and a 60-minute window, you still send one password per account per window for safety, so four passwords take ~4 hours instead of ~2 — the stricter policy doubles the attacker's time but does not stop them, because a careful sprayer simply waits longer between rounds. Lockout policy limits the *rate*, not the *possibility*; strong passwords and MFA are what actually defeat spraying.
2. `responder` captures a `NTLMv2-SSP` hash for `LAB\bob`; `hashcat -m 5600` with a wordlist containing his password recovers it. If the password is strong, the capture is useless for cracking — which is why relay (no cracking) is the more powerful use of the same capture.
3. With SMB signing required, the relay fails: a signed SMB session cannot be forwarded, because the signature binds the authentication to the specific session the victim established, not the attacker's onward connection. This is why `signing:False` hosts are flagged as relay targets and signing is the primary fix.
4. The spray appears as Event ID 4625 failures spread across *many* accounts, typically one failure each, from a single source, clustered in time. A brute-force attack is the opposite shape: many 4625 failures against *one* account. Broad-and-shallow versus narrow-and-deep is the distinguishing signature.
