# Chapter 5: Identity and access management


Identity has become the new perimeter. When staff work from anywhere and data lives in dozens of cloud services, the most important security question is no longer “is this request coming from inside the building?” but “who is this, can they prove it, and what should they be allowed to do?” Stolen and abused credentials sit near the top of every breach report, so this chapter on **identity and access management (IAM)** covers the controls that stop the largest share of real attacks.

## 5.1 The identity lifecycle

Every account has a life, and most identity failures happen at the transitions. Organisations describe it as **joiner, mover, leaver**:

- **Joiner**: a new person gets an identity and the access their role needs, ideally granted automatically from the HR system rather than by copying a colleague’s permissions (“make her account like Tom’s” gives her everything Tom ever accumulated).
- **Mover**: someone changes role. They should gain the new role’s access and lose the old one’s. In practice they usually just gain, so long-serving staff collect far more access than any one job needs, a problem called **privilege creep**.
- **Leaver**: someone leaves. Every account must be disabled promptly, including in cloud services outside the central directory. Former employees and contractors with live accounts are a constant source of incidents.

Two processes keep the lifecycle honest. **Access reviews** periodically ask managers to confirm that each person’s access is still needed. **Single sources of truth**, usually a central directory connected to HR, mean that disabling one record disables access everywhere.

Not every identity is a person. **Non-human identities** such as service accounts, API keys, cloud roles and the credentials used by automation and AI agents now outnumber human accounts in most organisations by a wide margin. They often have broad permissions, never-expiring secrets and no owner, which makes them attractive targets. Treat them with the same lifecycle discipline: an owner, least privilege, rotation and removal when no longer needed.

## 5.2 Authentication factors

Authentication proves a claimed identity using one or more **factors**, traditionally grouped into three kinds:

| Factor | Examples | Weaknesses |
| --- | --- | --- |
| Something you know | Password, PIN, answers to security questions | Guessed, reused, phished, leaked in breaches |
| Something you have | Phone with an authenticator app, hardware security key, smart card | Lost or stolen; SMS codes intercepted by SIM swap |
| Something you are | Fingerprint, face, voice | Cannot be changed if copied; false matches; privacy concerns |

Location and behaviour (typing rhythm, usual login times, device) are sometimes counted as further signals. **Multi-factor authentication (MFA)** requires factors from at least two different kinds. Two passwords are not MFA; a password and a code from your phone are.

## 5.3 Passwords: what actually makes them strong

Passwords will be with us for years yet, so it is worth knowing what makes one strong. The answer is not complexity rules but **unpredictability**, which for a randomly generated password can be measured in bits of entropy: the base-2 logarithm of the number of equally likely possibilities. Each extra bit doubles an attacker’s work.

```python
"""Estimate the strength of RANDOMLY generated passwords and passphrases."""
import math, secrets, string

def bits(pool_size, length):
    return length * math.log2(pool_size)

print(f"8 random lowercase letters:      {bits(26, 8):5.1f} bits")
print(f"8 random printable characters:   {bits(94, 8):5.1f} bits")
print(f"16 random printable characters:  {bits(94, 16):5.1f} bits")
print(f"4 random words from 7,776:       {bits(7776, 4):5.1f} bits")
print(f"6 random words from 7,776:       {bits(7776, 6):5.1f} bits")

# Guessing time at 100 billion guesses per second (a fast hash on a GPU rig)
def human(seconds):
    for unit, size in [("years", 31_557_600), ("days", 86_400), ("hours", 3_600)]:
        if seconds >= size:
            return f"{seconds / size:,.1f} {unit}"
    return f"{seconds:.1f} seconds"

for label, b in [("8 lowercase", bits(26, 8)), ("8 printable", bits(94, 8)),
                 ("4 words", bits(7776, 4)), ("6 words", bits(7776, 6))]:
    seconds = 2 ** b / 2 / 1e11          # on average, half the space is searched
    print(f"{label:12} average time to guess: {human(seconds)}")

alphabet = string.ascii_letters + string.digits + string.punctuation
print("example generated password:", "".join(secrets.choice(alphabet) for _ in range(16)))
```

Output (the generated password will differ):

```text
8 random lowercase letters:       37.6 bits
8 random printable characters:    52.4 bits
16 random printable characters:  104.9 bits
4 random words from 7,776:        51.7 bits
6 random words from 7,776:        77.5 bits
8 lowercase  average time to guess: 1.0 seconds
8 printable  average time to guess: 8.5 hours
4 words      average time to guess: 5.1 hours
6 words      average time to guess: 35,027.0 years
example generated password: )%62I5Uz^zzZ;}4-
```

The 7,776-word list is the standard **diceware** list, where five dice rolls pick one word. The lesson is that length beats complexity: six random common words are far stronger than eight random symbols and far easier to type. The calculation assumes an attacker who has stolen a database of fast hashes; against a slow hash like Argon2id (Chapter 4) or an online login form that limits attempts, every password lasts vastly longer.

These figures apply only to passwords chosen randomly by a machine or dice. Human-chosen passwords are far weaker than their length suggests, because people follow patterns (a capitalised word, a year, an exclamation mark), and cracking tools try those patterns first. `Summer2026!` has 11 characters from all four character classes and would be among the first million guesses.

Modern guidance reflects this. NIST Special Publication 800-63B-4, finalised in July 2025, requires verifiers to:

- require passwords of at least 15 characters when the password is the only factor, and at least 8 when it is part of multi-factor authentication, and permit at least 64;
- **not** impose composition rules such as “one uppercase, one number, one symbol”;
- **not** force periodic password changes, only changes when there is evidence of compromise;
- check new passwords against lists of commonly used, expected or breached passwords;
- allow pasting, so password managers work.

([NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html)). Forced rotation and complexity rules were dropped because research showed they push people towards predictable patterns (`Spring2026!` becomes `Summer2026!`) without improving security.

Checking against breached passwords can be done without revealing the password, using a technique called **k-anonymity**. The Have I Been Pwned service holds over a billion breached passwords. A client hashes the candidate with SHA-1 and sends only the first five hexadecimal characters; the service returns every breached hash starting with those characters, and the client looks for its own suffix locally:

```python
"""k-anonymity: check a password against a breach corpus without revealing it."""
import hashlib

digest = hashlib.sha1(b"password").hexdigest().upper()
prefix, suffix = digest[:5], digest[5:]
print("full SHA-1:   ", digest)
print("send only:    ", prefix, "(shared by hundreds of other hashes)")
print("compare local:", suffix)
```

Output:

```text
full SHA-1:    5BAA61E4C9B93F3F0682250B6CF8331B7EE68FD8
send only:     5BAA6 (shared by hundreds of other hashes)
compare local: 1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

The service never learns which of the hundreds of matching hashes, if any, you were asking about. (The request itself, to the public range endpoint documented on the Have I Been Pwned site, was not sent while writing this book.)

The single most useful password habit is a **password manager**: an application that generates a different random password for every site, stores them encrypted behind one strong master password, and fills them in only on the right site. It defeats reuse, weak choices and many phishing pages (a manager will not offer to fill your bank password on a look-alike domain).

## 5.4 Multi-factor authentication, and how attackers get around it

MFA blocks the great majority of attacks that rely on stolen passwords. Not all MFA is equal, though, and attackers have adapted.

**One-time codes** from an authenticator app use the **TOTP** algorithm (time-based one-time password, RFC 6238). Your phone and the server share a secret, delivered once as a QR code. Every 30 seconds, both compute an HMAC of the current time step with that secret and turn it into a six-digit number. Because it is built from HMAC (Section 4.4), it fits in a few lines:

```python
"""Time-based one-time passwords (RFC 6238), built from HMAC in a few lines."""
import hmac, hashlib, struct, time, base64

def hotp(key: bytes, counter: int, digits=6, algo=hashlib.sha1) -> str:
    mac = hmac.new(key, struct.pack(">Q", counter), algo).digest()
    offset = mac[-1] & 0x0F                                   # dynamic truncation
    code = int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF
    return str(code % 10 ** digits).zfill(digits)

def totp(key: bytes, at=None, step=30, digits=6) -> str:
    t = time.time() if at is None else at
    return hotp(key, int(t // step), digits)

# Check against the published test vectors in RFC 6238, Appendix B
rfc_key = b"12345678901234567890"
for t, expected in [(59, "94287082"), (1111111109, "07081804"), (2000000000, "69279037")]:
    got = totp(rfc_key, at=t, digits=8)
    print(f"T={t:<11} {got}  {'matches RFC' if got == expected else 'MISMATCH'}")

# What an authenticator app does with the secret from a QR code
secret_b32 = "JBSWY3DPEHPK3PXP"                   # a well-known demo secret
key = base64.b32decode(secret_b32)
print("code for 2026-12-23 09:00:00 UTC:", totp(key, at=1798016400))
```

Output:

```text
T=59          94287082  matches RFC
T=1111111109  07081804  matches RFC
T=2000000000  69279037  matches RFC
code for 2026-12-23 09:00:00 UTC: 293427
```

The implementation reproduces the RFC’s official test vectors exactly. It also reveals TOTP’s weakness: the code is just a number a person types. Anything that can trick a person into typing a password can trick them into typing the code too.

The main ways attackers defeat MFA:

| Technique | How it works | Defence |
| --- | --- | --- |
| SIM swapping | The attacker persuades a mobile carrier to move the victim’s number to a new SIM, then receives their SMS codes | Avoid SMS codes for important accounts; carrier account PINs |
| Real-time phishing (adversary in the middle) | A phishing kit sits between the victim and the real site, relaying the password and the code as they are typed, and steals the logged-in session cookie | Phishing-resistant MFA (passkeys, security keys) |
| MFA fatigue (push bombing) | The attacker, holding a stolen password, triggers dozens of push approvals, often at night, until the victim taps “approve” to make it stop | Number matching (type the number shown on screen), limits on prompts, reporting |
| Help-desk social engineering | The attacker phones the help desk pretending to be the victim and asks for an MFA reset | Strict identity verification for resets, such as video calls or manager confirmation |
| Session or token theft | Malware on the device steals browser cookies or tokens after login, so no login is needed | Device security, short session lifetimes, binding tokens to devices |

Several of the most damaging intrusions of recent years used these techniques against large companies, often combining a phone call to the help desk with push bombing. The lesson is that MFA is essential but not invincible, and the strongest forms resist phishing outright.

## 5.5 Passkeys and phishing-resistant authentication

**Passkeys** are the industry’s replacement for passwords, built on the **FIDO2** standards from the FIDO Alliance and the W3C, whose web part is called **WebAuthn**. When you register a passkey with a site, your device creates a new key pair for that site alone. The private key stays on the device or in your platform’s encrypted password manager, protected by your fingerprint, face or device PIN; the site stores only the public key. To log in, the site sends a random challenge, your device signs it with the private key after you unlock it, and the site verifies the signature (Section 4.6).

Three properties make passkeys far stronger than passwords plus codes:

- **Nothing secret is stored on the server.** A breach of the site’s database leaks only public keys, which are useless to attackers.
- **Nothing secret is typed.** There is no password to reuse or guess.
- **Phishing resistance.** The browser tells the device which website is asking, and the device will only sign for the exact site the passkey was created for. A look-alike domain gets nothing, however convincing it is. Real-time phishing kits are defeated because the signature is bound to the real site’s origin.

Hardware **security keys** (small USB or NFC devices) use the same protocols and are favoured for high-risk accounts and administrators. Passkeys synced through Apple, Google, Microsoft and password-manager accounts make the same protection practical for ordinary users. Recovery is the remaining weak point: an account that falls back to an SMS code when the passkey is lost is only as strong as that fallback.

## 5.6 Single sign-on and federation

Remembering a separate account for every application is bad for users and for security. **Single sign-on (SSO)** lets a person log in once to an **identity provider (IdP)**, such as Microsoft Entra ID, Okta or Google Workspace, which then vouches for them to many applications (the **service providers** or relying parties). One strong login with phishing-resistant MFA protects everything, and disabling one account removes access everywhere, which fixes the leaver problem. The trade-off is concentration: the identity provider becomes the most valuable target in the organisation and must be protected accordingly.

Three protocols do most of the work, and they are easy to confuse.

| Protocol | Purpose | Format | Typical use |
| --- | --- | --- | --- |
| **SAML 2.0** | Authentication (who the user is) | XML assertions signed by the IdP | Enterprise SSO into business web applications |
| **OAuth 2.0** | Delegated **authorisation** (what an app may do on a user’s behalf) | Access tokens | “Allow this app to read your calendar”; API access |
| **OpenID Connect (OIDC)** | Authentication layered on OAuth 2.0 | Signed ID tokens, usually JWTs | “Sign in with Google”; modern web and mobile SSO |

The distinction between OAuth and OIDC matters. OAuth answers “may this application access these resources?”, not “who is this person?”. Using a bare OAuth access token as proof of identity has caused real vulnerabilities. A related attack, **consent phishing**, tricks users into granting a malicious application OAuth access to their mail or files; no password is stolen, and changing the password does not revoke the grant.

Many of these systems carry identity in **JSON Web Tokens (JWTs)**: three base64url-encoded parts (a header, a set of claims and a signature) joined by dots. A JWT is signed, not encrypted, so anyone holding it can read it. Its security depends entirely on the receiving server checking the signature correctly:

```python
"""A JSON Web Token is signed, not encrypted: anyone can read it, nobody can alter it."""
import base64, hashlib, hmac, json

def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def unb64url(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))

SECRET = b"server-side-signing-key-keep-me-out-of-git"

def make_token(claims: dict) -> str:
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = b64url(json.dumps(claims).encode())
    sig = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{b64url(sig)}"

def check_token(token: str) -> dict:
    header, body, sig = token.split(".")
    if json.loads(unb64url(header)).get("alg") != "HS256":   # never trust the token's choice
        raise ValueError("unexpected algorithm")
    expected = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(expected, unb64url(sig)):
        raise ValueError("bad signature")
    return json.loads(unb64url(body))

token = make_token({"sub": "rosa", "role": "staff", "exp": 1798020000})
print(token)
print("anyone can read the claims:", unb64url(token.split(".")[1]).decode())
print("server verifies:", check_token(token))

# An attacker edits the claims to make themselves an admin
h, b, s = token.split(".")
forged_body = b64url(json.dumps({"sub": "rosa", "role": "admin", "exp": 1798020000}).encode())
try:
    check_token(f"{h}.{forged_body}.{s}")
except ValueError as e:
    print("forged token:", e)

# ...or claims the token needs no signature at all
none_header = b64url(json.dumps({"alg": "none", "typ": "JWT"}).encode())
try:
    check_token(f"{none_header}.{forged_body}.")
except ValueError as e:
    print("alg=none token:", e)
```

Output:

```text
eyJhbGciOiAiSFMyNTYiLCAidHlwIjogIkpXVCJ9.eyJzdWIiOiAicm9zYSIsICJyb2xlIjogInN0YWZmIiwgImV4cCI6IDE3OTgwMjAwMDB9.YVU-g4qu3IpzJS2y7BAQZzq0t3WwL39osbuwOd2xMbI
anyone can read the claims: {"sub": "rosa", "role": "staff", "exp": 1798020000}
server verifies: {'sub': 'rosa', 'role': 'staff', 'exp': 1798020000}
forged token: bad signature
alg=none token: unexpected algorithm
```

This is a teaching implementation; real systems should use a maintained library. It illustrates two famous classes of JWT bug. Some early libraries accepted tokens whose header said `"alg": "none"`, meaning unsigned, so attackers simply removed the signature. Others let the token’s header choose the algorithm, which enabled tricks such as verifying an HMAC signature using the server’s public RSA key as the secret. The fix is the line marked “never trust the token’s choice”: the server decides which algorithm it accepts. A real verifier must also check the expiry (`exp`), the issuer and the intended audience, which this example leaves as an exercise. And because anyone can read the claims, never put secrets in a JWT.

## 5.7 Authorisation models

Once a user is authenticated, the system must decide what they may do. Several models exist.

| Model | Who decides | How | Typical use |
| --- | --- | --- | --- |
| **Discretionary access control (DAC)** | The owner of each resource | Owners grant access to others, as with file permissions or document sharing | Desktop operating systems, file shares, cloud documents |
| **Mandatory access control (MAC)** | A central policy the user cannot change | Labels such as Secret or Top Secret on users and data | Military and government systems; SELinux |
| **Role-based access control (RBAC)** | Administrators define roles | Permissions are attached to roles, and users are given roles | Most business applications |
| **Attribute-based access control (ABAC)** | Policies over attributes | Rules combine user, resource and context attributes, such as “managers in the finance department, on a managed device, during working hours” | Fine-grained, context-aware decisions; zero trust |
| **Relationship-based access control (ReBAC)** | The relationships between users and objects | “Editors of a folder may edit documents in it” | Collaboration apps, social networks |

RBAC is the workhorse. A minimal version with deny-by-default behaviour:

```python
"""Role-based access control with a deny-by-default check on every request."""
ROLE_PERMISSIONS = {
    "staff":   {"orders:read", "products:read"},
    "manager": {"orders:read", "orders:refund", "products:read", "products:edit"},
    "admin":   {"orders:read", "orders:refund", "products:read", "products:edit", "users:manage"},
}
USER_ROLES = {"rosa": {"admin"}, "tom": {"manager"}, "lia": {"staff"}}

def allowed(user: str, permission: str) -> bool:
    roles = USER_ROLES.get(user, set())               # unknown users get no roles
    return any(permission in ROLE_PERMISSIONS.get(r, set()) for r in roles)

for user, perm in [("lia", "orders:read"), ("lia", "orders:refund"),
                   ("tom", "orders:refund"), ("tom", "users:manage"), ("eve", "orders:read")]:
    print(f"{user:4} {perm:15} {'ALLOW' if allowed(user, perm) else 'deny'}")
```

Output:

```text
lia  orders:read     ALLOW
lia  orders:refund   deny
tom  orders:refund   ALLOW
tom  users:manage    deny
eve  orders:read     deny
```

Notice the fail-safe defaults: an unknown user or unknown role gets nothing. Notice also what RBAC alone cannot express: whether `lia` may read *this particular* order. Checks on individual objects (is this order hers, or her shop’s?) must be added in the application, and forgetting them is the most common serious web vulnerability, which Chapter 7 explores.

The **separation of duties** principle, a form of separation of privilege, applies to roles as well: no single role should be able to both create a supplier and approve payments to it.

## 5.8 Privileged access management

Administrator accounts can change everything, so attackers hunt for them above all else. **Privileged access management (PAM)** is the set of controls that protect them:

- **Separate admin accounts.** Administrators use an ordinary account for email and browsing, and a separate privileged account only for administration, ideally from a dedicated, hardened device. Phishing the everyday account then does not yield admin rights.
- **Just-in-time access.** Instead of permanent admin rights, staff request elevated access for a specific task and time window, with approval and automatic expiry. Standing privilege that does not exist cannot be stolen.
- **Credential vaulting.** Shared and service passwords are kept in a vault that rotates them automatically and records who checked them out.
- **Session recording and monitoring** for privileged actions.
- **Break-glass accounts.** A small number of emergency accounts, with long random credentials stored offline and alerts on any use, for when normal login systems fail.
- **Local administrator password randomisation.** Every machine’s built-in admin account gets a unique, rotated password, so one stolen password does not unlock every machine. Microsoft’s LAPS does this for Windows.

## 5.9 Directories and Active Directory

Most organisations keep identities in a **directory service**. On-premises, that is overwhelmingly Microsoft **Active Directory (AD)**, which stores users, groups and computers and authenticates them, primarily with the **Kerberos** protocol, in which a central service issues time-limited tickets that prove identity to other services. In the cloud, Microsoft Entra ID (formerly Azure AD), Okta and Google Workspace fill the same role, and most companies run a hybrid of both.

Active Directory deserves special mention because it is central to so many ransomware attacks. An attacker who reaches **domain administrator** rights controls every Windows machine in the organisation and can push ransomware to all of them at once. Attack techniques against AD, such as stealing reusable password hashes from memory, requesting service tickets to crack offline, and abusing misconfigured permissions, are covered in the ethical hacking books. Defensive essentials are tiered administration (domain admins log in only to domain controllers), few domain admins, strong service-account passwords, and monitoring of changes to privileged groups.

## 5.10 Worked example: fixing a start-up’s access mess

A 40-person software start-up asks for help after a near miss: a developer who left three months ago was found to still have access to the production cloud account. A short review finds:

- Logins are separate for each of 23 SaaS tools; some accounts are shared, with passwords in a group chat.
- MFA is enabled on email but uses SMS codes; it is off for the cloud console and the code repository.
- 14 people have full administrator rights in the cloud account, because “it was easier”.
- A deployment script contains a long-lived cloud access key with administrator rights, committed to the repository two years ago.
- Offboarding is a checklist email that nobody owns.

A prioritised plan follows the principles of this chapter.

1. **Immediately**: revoke the leaver’s access everywhere and rotate the committed access key (assume it is compromised, because the repository was briefly public last year). Check the cloud logs for any use of either.
2. **Within a week**: move all 23 tools behind SSO with one identity provider, so disabling one account removes access everywhere. Replace shared accounts with individual ones.
3. **Within a week**: require phishing-resistant MFA (passkeys or security keys) at the identity provider for everyone, starting with administrators and developers.
4. **Within a month**: cut cloud administrators from 14 to 2, using just-in-time elevation for occasional needs. Give developers role-based access scoped to their projects.
5. **Within a month**: replace the long-lived key in the deployment script with short-lived credentials issued to the build system through workload identity federation, so there is no stored secret to leak. Add secret scanning to the repository.
6. **Ongoing**: automate joiner, mover and leaver changes from the HR system, and run quarterly access reviews.

Each step is an application of a principle: complete mediation and a single source of truth (SSO), phishing resistance (passkeys), least privilege (fewer admins), no standing secrets (short-lived credentials) and accounting (logs and reviews). None needs exotic technology, and together they remove the routes behind a large share of real breaches.

## Exercises

1. Describe a joiner, a mover and a leaver failure, and the incident each could cause.
2. Classify each as know, have or are, and say whether the combination is true MFA: (a) password plus security question; (b) password plus fingerprint on the phone that holds a passkey; (c) smart card plus PIN; (d) password plus SMS code.
3. Using `entropy.py`, find how many random words from the diceware list match the strength of 20 random printable characters. Then explain why the program’s figures do not apply to a password a person invented.
4. Explain why NIST stopped recommending forced periodic password changes and composition rules.
5. Use `totp.py` to compute the six-digit code for the demo secret at the current time, and compare it with an authenticator app given the same secret. Why must the phone’s clock be accurate?
6. Explain step by step how a real-time phishing kit defeats a password plus TOTP, and why the same kit fails against a passkey.
7. Extend `check_token` in `jwt_demo.py` to reject expired tokens and tokens whose `iss` claim is not `"bakery-auth"`. Test both rejections.
8. A hospital wants nurses to read records only for patients on their own ward, only while on shift, and only from hospital devices. Which authorisation model fits best, and why does plain RBAC struggle?
9. List four privileged access management controls and the specific attack each one blunts.

## Key takeaways

- Identity is the new perimeter. Manage the full joiner-mover-leaver lifecycle, including non-human identities.
- Length and randomness make passwords strong; complexity rules and forced rotation do not. Use a password manager and check against breached passwords.
- MFA stops most credential attacks, but SMS codes, push approvals and typed codes can be bypassed. Passkeys and security keys resist phishing outright.
- SSO centralises and strengthens authentication; protect the identity provider as a crown jewel. Know the difference between OAuth (authorisation) and OIDC (authentication).
- Authorisation needs checks on every request and every object, with deny by default.
- Protect privileged accounts with separation, just-in-time access, vaulting and monitoring.
