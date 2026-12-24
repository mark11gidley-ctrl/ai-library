# Appendix A: Solutions to the exercises


These are worked solutions. For open-ended questions, the answer shows one good response and the reasoning a marker would look for; yours may differ and still be right. Every program in this appendix was run on 23 December 2026 in the environment described in the preface, and the outputs shown are from that run.

## Chapter 1

**1.** (a) Vulnerability: the flawed browser version is a weakness. (b) Threat: a group with a motive to cause harm. (c) Control: the update removes the vulnerability. (d) Asset: the data of value. (e) Exploit: the technique that takes advantage of the vulnerability.

**2.** A security incident is any event that harms or threatens confidentiality, integrity or availability; a data breach is an incident where data is confirmed to have been exposed to an unauthorised party. A denial-of-service attack that takes a website offline for an hour is an incident but not a breach, because no data was exposed. So is ransomware that encrypts files without stealing them, or a malware infection caught and removed before it accessed anything.

**3.** Example answers. **WannaCry**: launched by a state-linked group (it has been attributed to North Korea) though it behaved like criminal ransomware; applying the March 2017 patch, or blocking SMB from untrusted networks, would have prevented infection. **Colonial Pipeline**: an organised ransomware group; multi-factor authentication on the VPN, or removing the unused account, would have blocked the entry point. **SolarWinds**: a nation-state group; hardening and monitoring the build pipeline, and limiting what the monitoring software could reach on customer networks, would have limited it. Any well-justified pairing earns full marks.

**4.** “Most attacks are not aimed at you personally; criminals run automated tools that scan the whole internet and send phishing to millions of addresses, then exploit whoever is vulnerable. Small businesses are attractive precisely because they often lack basic defences, and their money, customer data and email accounts are worth stealing. A few simple steps, such as MFA, updates and backups, stop most of these attacks.”

**5.** Digital: the school website, the learning platform, student information system, staff and student email, Wi-Fi network, cloud file storage, remote-access tools, payment system for meals and trips, CCTV system. Human: teachers, administrative staff (especially those handling payments), students, parents, IT contractors. Physical: offices and server cupboards, staff laptops taken home, classroom computers, USB ports, printers holding documents, paper records.

**6.** Possible reasons: attackers increasingly use automated and AI-assisted tools to find and exploit vulnerabilities quickly, especially in internet-facing edge devices; and wider use of MFA and passkeys has made stolen credentials less useful, pushing attackers towards exploitation. Caution: one year’s figure reflects the incidents contributed to that year’s dataset and how they were classified; methodology and sample changes can move percentages, so look for trends across several years and corroborating sources before drawing firm conclusions.

**7.** Assets: patient records and appointment data (high confidentiality, also availability), the booking website, email, payment details, staff devices, reputation. Threats: phishing criminals, ransomware affiliates, payment fraudsters, a careless or disgruntled insider. Vulnerabilities to look for: shared logins on the practice-management system, no MFA, unpatched reception PCs, no tested backups, no payment verification. Risks: account takeover exposing patient data and regulatory fines; ransomware halting appointments; invoice fraud. Most important single control: MFA on email and the practice-management system, because account takeover is the most likely route to the most damaging outcome. (A strong case can also be made for backups if the records are stored locally.)

## Chapter 2

**1.** (a) Integrity: the grade was changed without authorisation. (b) Availability. (c) Confidentiality: the data is exposed; integrity and availability of the company’s own copy are unaffected if it was backed up. (d) Availability (files encrypted) and confidentiality (data leaked): double extortion attacks both.

**2.** Hospital records: availability first (clinicians need records in emergencies), then integrity (a wrong allergy or dose is dangerous), then confidentiality (very important, but a breach is less immediately life-threatening than missing or wrong data). Train timetable: integrity first (wrong times mislead thousands), availability second, confidentiality last (the data is public).

**3.** Authorisation is missing: the application authenticates the user but never checks that the requested invoice belongs to them. An attacker can change the number in the URL and read other customers’ invoices, an insecure direct object reference (Section 7.3).

**4.** Least privilege: a hotel key card opens only your room, and only during your stay. Separation of privilege: a bank safe-deposit box needs both the customer’s key and the bank’s key. Fail-safe defaults: an electronic door lock that stays locked during a power cut (for security doors; fire exits are deliberately the opposite, showing that safety and security sometimes conflict). Defence in depth: a home with a locked gate, a locked door, an alarm and a safe for valuables.

**5.** (a) Detective, administrative. (b) Preventive, technical (it can also be seen as limiting impact). (c) Preventive, physical. (d) Corrective, technical. (e) Deterrent, physical.

**6.** In a flat network protected only at the perimeter, anything inside is trusted, so an attacker who phishes one laptop can usually reach every server and move freely. Zero trust removes trust based on network location: every request to every resource is authenticated and authorised using the user’s identity, device health and context, access is granted per application with least privilege, and activity is monitored, so one compromised device yields little.

**7.** Elements: user and mobile app (external entity and process on the user’s device), API back end (process), cloud object storage (data store), user database (data store), other users viewing photos (external entities). Trust boundaries: between the device and the API (internet), between the API and cloud storage, and between stored photos and the users who view them. Threats: **S**poofing: an attacker uses a stolen session token to upload as someone else; mitigate with secure sessions and MFA. **T**ampering: a user overwrites another user’s photo by guessing its storage path; mitigate with server-side ownership checks and random object names. **R**epudiation: a user denies uploading an offensive image; mitigate with upload logs. **I**nformation disclosure: the storage bucket is public and photos marked private are viewable, or photo metadata leaks GPS location; mitigate with private buckets, signed URLs and stripping metadata. **D**enial of service: huge uploads exhaust storage; mitigate with size limits and rate limits. **E**levation of privilege: a crafted image exploits a vulnerable image-processing library on the server; mitigate with updated libraries, sandboxed processing and type checking.

## Chapter 3

**1.** (a) Layer 2, data link. (b) Layer 3, network. (c) Layer 7, application. (d) Layer 4, transport. (e) Layer 2 (ARP maps layer 3 addresses to layer 2 addresses, so it is often described as working between them).

**2.** A /22 has 1,024 addresses; eight equal subnets are /25 each (128 addresses, 126 usable hosts).

```python
import ipaddress
for sub in ipaddress.ip_network("10.20.0.0/22").subnets(new_prefix=25):
    hosts = list(sub.hosts())
    print(f"{str(sub):16} {hosts[0]} - {hosts[-1]}")
```

Output:

```text
10.20.0.0/25     10.20.0.1 - 10.20.0.126
10.20.0.128/25   10.20.0.129 - 10.20.0.254
10.20.1.0/25     10.20.1.1 - 10.20.1.126
10.20.1.128/25   10.20.1.129 - 10.20.1.254
10.20.2.0/25     10.20.2.1 - 10.20.2.126
10.20.2.128/25   10.20.2.129 - 10.20.2.254
10.20.3.0/25     10.20.3.1 - 10.20.3.126
10.20.3.128/25   10.20.3.129 - 10.20.3.254
```

**3.** 22: SSH. Acceptable only if needed, key-only, and ideally restricted to known addresses or replaced by a managed access service. 443: HTTPS, expected for a public website. 3389: Windows Remote Desktop; it should not be exposed to the internet, as it is a leading ransomware entry point; put it behind a VPN or ZTNA. 6379: Redis, a database cache that often runs without authentication; it must never be internet-facing.

**4.** A closed port means the host replied with a TCP RST: it is reachable but nothing is listening. A filtered port means no reply came back (or an ICMP unreachable message), usually because a firewall silently dropped the probe, so the scanner cannot tell whether a service is there.

**5.** UDP has no handshake, so a server replies to whatever source address a packet claims, and an attacker can forge the victim’s address. If the reply is much larger than the request, the attacker’s traffic is multiplied towards the victim. TCP requires a three-way handshake before data flows, so a forged source address never completes the connection, and only small SYN-ACK packets are sent to the victim.

**6.** The attacker on the same local network sends forged ARP replies saying the router’s IP address belongs to the attacker’s MAC address (and may tell the router the victim’s IP belongs to them too). Devices update their ARP caches and send traffic to the attacker, who forwards it on, sitting in the middle. HTTPS still protects the password because it is encrypted with keys agreed through TLS, and the attacker cannot impersonate the real site without a valid certificate for its name; the browser would show a certificate error.

**7.** Add one line after the SSH rule in the input chain:

```text
        ip saddr 192.168.10.64/26 tcp dport 5432 accept    # PostgreSQL from the servers subnet
```

With the modified file saved as `fw2.nft`, `nft -c -f fw2.nft && echo "syntax OK"` printed `syntax OK`. Because the default policy is drop, PostgreSQL remains closed to every other address.

**8.** Three VLANs or SSIDs: a guest Wi-Fi network with client isolation and internet-only access; a payments network for card terminals, reachable only to the payment processor; and a staff network for the tablet with access to the business systems it needs. Use WPA3 (or WPA2 with a long passphrase) for staff and payments networks, WPA3 Enhanced Open or a separate passphrase for guests, change router defaults, keep firmware updated, and never print the staff passphrase on the counter.

## Chapter 4

**1.** Hashing produces a fixed-size, one-way fingerprint with no key; use it to check file integrity or, with a slow salted function, to store passwords. Encryption transforms data with a key so only key holders can reverse it; use it to protect data in transit (TLS) or at rest (disk encryption). Encoding changes data’s representation with no secret at all and anyone can reverse it; use it to carry binary data in text formats, as Base64 does in email attachments and JWTs. Only encryption provides confidentiality.

**2.** SHA-256 being unbroken is irrelevant: attackers do not reverse it, they guess passwords and hash each guess. SHA-256 is designed to be fast, so a stolen database can be attacked at billions of guesses per second, and without a salt identical passwords share hashes and precomputed tables work. Use a slow, salted, memory-hard password hashing function such as Argon2id (or scrypt, bcrypt, or PBKDF2 with a high iteration count), through a maintained library.

**3.** With `PasswordHasher(time_cost=6, memory_cost=131072)`, one hash took 293 ms on the test machine (compared with 69 ms for the defaults) and the stored hash records `m=131072,t=6,p=4`. Higher cost makes offline guessing about four times more expensive per guess and uses 128 MiB per hash. For a busy site, each login costs that CPU time and memory, so many simultaneous logins could exhaust the server or become a denial-of-service risk. The usual approach is to pick the highest settings that keep login latency acceptable (OWASP suggests targets) on the production hardware, and to rate-limit login attempts.

**4.** The shop must recompute the HMAC of the exact raw request body with the shared secret and the algorithm the processor documents, compare it with the tag in the request header using a constant-time comparison, reject it if it does not match, and also check a timestamp or unique ID to stop an attacker replaying an old genuine message. Only then should it trust the “paid” status, ideally by also confirming the payment with the processor’s API. The comparison must be constant-time because an ordinary comparison returns faster when early characters differ, letting an attacker recover a valid tag character by character from timing.

**5.** This program shows both:

```python
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
k1, k2 = AESGCM.generate_key(bit_length=256), AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
ct = AESGCM(k1).encrypt(nonce, b"secret recipe", None)
try:
    AESGCM(k2).decrypt(nonce, ct, None)
except InvalidTag:
    print("wrong key: InvalidTag")
# Nonce reuse: XOR of two ciphertexts equals XOR of the two plaintexts
p1, p2 = b"PAY ROSA 100 GBP", b"PAY EVE 9999 GBP"
c1 = AESGCM(k1).encrypt(nonce, p1, None)[:16]
c2 = AESGCM(k1).encrypt(nonce, p2, None)[:16]
x = bytes(a ^ b for a, b in zip(c1, c2))
print("c1 XOR c2 == p1 XOR p2:", x == bytes(a ^ b for a, b in zip(p1, p2)))
print("recovered p2 from p1:", bytes(a ^ b for a, b in zip(x, p1)).decode())
```

Output:

```text
wrong key: InvalidTag
c1 XOR c2 == p1 XOR p2: True
recovered p2 from p1: PAY EVE 9999 GBP
```

Decryption still “works” with a reused nonce, which is what makes the mistake dangerous: nothing fails visibly. GCM encrypts by XORing the plaintext with a keystream derived from the key and nonce, so the same nonce gives the same keystream. XORing two ciphertexts cancels it, and anyone who knows or guesses one plaintext recovers the other, as the last line shows. Nonce reuse also lets an attacker recover the authentication key and forge messages.

**6.** Alice generates a random symmetric key and encrypts the file with AES-GCM (fast bulk encryption). She encrypts that symmetric key with Bob’s public key (or derives a shared key with Bob’s public key through key agreement), so only Bob’s private key can recover it. She signs the file, or a hash of it, with her own private key. Bob uses his private key to recover the symmetric key, decrypts the file, and verifies the signature with Alice’s public key. Both public keys must be authentic, for example via certificates or verified fingerprints.

**7.** Using the lab CA from Section 4.8:

```console
$ openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout api.key -out api.csr -subj "/CN=api.bakery.test"
$ printf "subjectAltName=DNS:api.bakery.test\nextendedKeyUsage=serverAuth\n" > api.cnf
$ openssl x509 -req -in api.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out api.crt -days 30 -extfile api.cnf
$ openssl verify -CAfile ca.crt api.crt
api.crt: OK
$ openssl req -x509 -newkey ed25519 -nodes -keyout rogue.key -out rogue.crt -days 30 -subj "/CN=Rogue CA"
$ openssl verify -CAfile rogue.crt api.crt
error 20 at 0 depth lookup: unable to get local issuer certificate
error api.crt: verification failed
```

`openssl x509 -in api.crt -noout -dates` showed a 30-day validity period (23 December 2026 to 22 January 2027). The certificate verifies only against the CA that signed it.

**8.** (1) Chain to a trusted root with valid signatures: stops an attacker presenting a self-made certificate. (2) Name matches the Subject Alternative Name: stops an attacker using a valid certificate for their own domain to impersonate yours. (3) Within validity dates: limits the use of old certificates whose keys may have leaked. (4) Not revoked: stops use of certificates known to be compromised or misissued. (5) Correct purpose (server authentication): stops, for example, an email-signing certificate being used to impersonate a website.

**9.** TLS 1.3 derives session keys from temporary (ephemeral) key-agreement keys generated fresh for each connection and discarded afterwards; the server’s long-term private key is used only to sign the handshake, proving identity. An attacker who later steals the long-term key can impersonate the server in future, but cannot decrypt previously recorded sessions, because the ephemeral keys that protected them no longer exist.

**10.** An adversary recording the traffic today could decrypt it once a large quantum computer can break RSA, and medical records must stay confidential for decades, so the threat is already real. Actions: move connections to hybrid post-quantum key exchange (X25519 with ML-KEM) where supported, and inventory systems handling long-lived sensitive data to prioritise their migration and require post-quantum plans from vendors. Reducing the amount of sensitive data sent over the network at all also helps.

## Chapter 5

**1.** Joiner: a new hire’s account is created by copying a colleague’s, inheriting access to payroll they should never see; an incident could be accidental exposure of salaries. Mover: an engineer moves to sales but keeps production database access; if their laptop is compromised, the attacker reaches production. Leaver: a contractor’s cloud account is not disabled; months later they, or someone who stole their credentials, copy customer data.

**2.** (a) Know plus know: not MFA. (b) The password is know; unlocking the passkey with a fingerprint on a phone combines have (the phone holding the private key) and are (the fingerprint), so this is MFA, and strong. (c) Have plus know: MFA. (d) Know plus have (the phone receiving the SMS): technically MFA, but the weakest form because of SIM swapping and phishing.

**3.** Twenty random printable characters give 20 × log2(94), about 131.1 bits. Each diceware word gives log2(7776), about 12.9 bits, so 11 words (about 142 bits) are needed to match or exceed it; 10 words give about 129 bits, just short. The program’s figures assume every character or word is chosen uniformly at random. A person inventing a password follows predictable patterns (words, names, dates, keyboard runs, substitutions like @ for a), and cracking tools try those first, so a human-chosen password has far less entropy than its length suggests.

**4.** Research and real breach data showed that forced changes lead people to make small predictable edits (`Spring2026!` to `Summer2026!`) and to write passwords down, while composition rules produce predictable patterns (a capital first letter, a digit and a symbol at the end) without adding much real unpredictability. Both add user burden without improving security. NIST now emphasises length, blocking known-bad passwords, allowing password managers, and changing passwords only when there is evidence of compromise.

**5.** Call `totp(key)` with no `at` argument to use the current time; an authenticator app given the secret `JBSWY3DPEHPK3PXP` shows the same six digits during the same 30-second window. (The result changes every 30 seconds, so no fixed output is shown here.) The clock must be accurate because both sides compute the code from the current time step; if the phone’s clock drifts by more than the server’s tolerance (usually one step either side), the codes will not match.

**6.** The victim clicks a link to a look-alike domain that proxies the real site. They type their password; the kit forwards it to the real site, which asks for a TOTP code; the kit shows the same prompt, the victim types the code, and the kit relays it within the 30-second window. The real site issues a session cookie, which the kit captures, so the attacker is now logged in as the victim. With a passkey, the browser tells the authenticator the origin of the page asking (the look-alike domain), and the authenticator has no key for that origin, so it signs nothing. Even if a signature were relayed, it is bound to the wrong origin and the real site would reject it.

**7.** This extension reuses the helper functions from `jwt_demo.py`:

```python
import time, json, hmac, hashlib, base64
exec(open("../ch5/jwt_demo.py").read().split("token = make_token")[0])   # reuse helpers

def check_token_full(token, now=None, issuer="bakery-auth"):
    claims = check_token(token)                       # signature and algorithm first
    now = time.time() if now is None else now
    if "exp" not in claims or now >= claims["exp"]:
        raise ValueError("token expired")
    if claims.get("iss") != issuer:
        raise ValueError("wrong issuer")
    return claims

good = make_token({"sub": "rosa", "iss": "bakery-auth", "exp": 1798020000})
print(check_token_full(good, now=1798010000))
for label, tok, now in [("expired", good, 1798030000),
                        ("wrong iss", make_token({"sub": "rosa", "iss": "evil", "exp": 1798020000}), 1798010000)]:
    try:
        check_token_full(tok, now=now)
    except ValueError as e:
        print(label, "->", e)
```

Output:

```text
{'sub': 'rosa', 'iss': 'bakery-auth', 'exp': 1798020000}
expired -> token expired
wrong iss -> wrong issuer
```

The signature is checked first, so the claims are trusted only once they are known to be genuine. Passing `now` explicitly makes the checks testable.

**8.** Attribute-based access control fits best: the rule combines user attributes (role nurse, assigned ward), resource attributes (patient’s ward), and context (on shift now, hospital-managed device). Plain RBAC grants permissions per role, so it would need a separate role for every ward and every shift pattern, an explosion of roles that still cannot express time or device conditions.

**9.** Separate admin accounts blunt phishing of the everyday account. Just-in-time access blunts theft of standing privileged credentials, because they mostly do not exist. Credential vaulting with rotation blunts reuse of leaked shared or service passwords. Unique local administrator passwords (LAPS) blunt lateral movement with one stolen local admin password. Session monitoring and alerts on break-glass use blunt quiet abuse of privileged access.

## Chapter 6

**1.** (a) 600. (b) 750. (c) 444. A file containing an API key should be 600 (or 400), readable only by the account that needs it, and ideally the key should be in a secrets manager rather than a file.

**2.** `/etc/passwd` must be readable by all users so programs can map user IDs to names, which meant anyone could copy the password hashes stored there and crack them offline. Moving the hashes to `/etc/shadow`, readable only by root and the shadow group, prevents ordinary users from obtaining hashes to crack.

**3.** A setuid program runs with its owner’s privileges; if root owns it and it has a flaw (for example, it runs another program found through the user’s PATH, or overflows a buffer), a normal user can make it do things as root. An attacker who already has root may also plant a setuid copy of a shell as a backdoor. Monitoring: regularly list setuid files with `find / -perm -4000 -type f`, compare against a known-good baseline (or use file integrity monitoring), and alert on any new entry.

**4.** NX/DEP: the attacker reuses existing executable code instead of injecting new code (return-oriented programming). ASLR: the attacker needs an information leak to discover addresses, or tries repeatedly where crashes are cheap. Stack canaries: the attacker leaks the canary value or overwrites something other than the return address, such as a function pointer. Control-flow integrity: the attacker finds valid targets that still achieve their goal, or flaws in the CFI implementation. Combining them helps because the attacker must defeat all at once, usually needing several bugs (a leak plus a corruption), which raises the cost enormously.

**5.** First, any finding in the CISA KEV catalog on an internet-facing system, then KEV findings internally. Next, high-EPSS critical and high-severity findings on exposed systems, then on systems holding sensitive data. Then remaining critical and high CVSS findings on the regular patch cycle, then medium and low. Group findings by fix (one update may close hundreds of findings) and by owner, track exceptions with compensating controls, and verify fixes with a rescan.

**6.** This version extracts timestamps and computes, for each source, the first and last attempt and the largest number of failures in any 60-second span:

```python
import re, sys
from collections import defaultdict
from datetime import datetime

FAILED = re.compile(r"^(\w{3} +\d+ [\d:]{8}) .*Failed password for (?:invalid user )?\S+ from (\S+)")
times = defaultdict(list)
for line in open(sys.argv[1]):
    if m := FAILED.search(line):
        stamp, ip = m.groups()
        times[ip].append(datetime.strptime("2026 " + stamp, "%Y %b %d %H:%M:%S"))

for ip, ts in times.items():
    ts.sort()
    burst = max(sum(1 for u in ts if 0 <= (u - t).total_seconds() < 60) for t in ts)
    flag = "  <-- burst over 10/min" if burst > 10 else ""
    print(f"{ip:15} first {ts[0]:%H:%M:%S} last {ts[-1]:%H:%M:%S} max/min {burst}{flag}")
```

Run against the sample `auth.log` from Section 6.7:

```text
203.0.113.45    first 03:14:07 last 23:47:52 max/min 4
198.51.100.7    first 03:20:44 last 03:20:47 max/min 2
```

Neither source exceeds ten failures a minute in this small sample, so nothing is flagged. The year is added because syslog timestamps omit it.

**7.** Store both the hash and the permission bits for each file, and report permission changes separately:

```python
"""fim.py extended to record and compare file permissions as well as content."""
import hashlib, json, os, sys

def snapshot(root):
    result = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = os.path.join(folder, name)
            with open(path, "rb") as f:
                digest = hashlib.sha256(f.read()).hexdigest()
            result[os.path.relpath(path, root)] = {"sha256": digest,
                                                   "mode": oct(os.stat(path).st_mode & 0o7777)}
    return result

command, root, baseline_file = sys.argv[1:4]
if command == "baseline":
    json.dump(snapshot(root), open(baseline_file, "w"), indent=1)
    print("baseline saved")
else:
    old, new = json.load(open(baseline_file)), snapshot(root)
    for path in sorted(old.keys() | new.keys()):
        if path not in new:
            print("DELETED    ", path)
        elif path not in old:
            print("ADDED      ", path)
        else:
            if old[path]["sha256"] != new[path]["sha256"]:
                print("MODIFIED   ", path)
            if old[path]["mode"] != new[path]["mode"]:
                print("PERMISSIONS", path, old[path]["mode"], "->", new[path]["mode"])
    print("check complete")
```

Saved as `fim_perms.py` and tested:

```console
$ mkdir site; echo "<h1>hi</h1>" > site/index.html; chmod 644 site/index.html
$ python3 fim_perms.py baseline site b.json
baseline saved
$ chmod 777 site/index.html
$ python3 fim_perms.py check site b.json
PERMISSIONS index.html 0o644 -> 0o777
check complete
```

The mask `0o7777` also captures setuid, setgid and sticky bits, so a newly setuid file (exercise 3) is reported too.

**8.** Ransomware running with the rights of any server, or of an administrator account, can encrypt or delete everything on a share that every server can write to, so the backups die with the systems. A 3-2-1-1-0 design: three copies (production plus two backups), on two kinds of storage (for example, a backup appliance and cloud object storage), one copy off-site in the cloud, one copy immutable using object lock or a write-once retention policy so not even an administrator can delete it during the retention period, managed with separate credentials and MFA outside the main directory, and zero errors verified by regular automated restore tests.

## Chapter 7

**1.** Everything in the browser, including hidden fields, can be changed by the user with developer tools or an intercepting proxy. If the server charges the price the browser sends, an attacker can change it to 0.01. The server must look up the price from its own database using the product ID, and validate quantities and discounts itself.

**2.** Add a role check so administrators bypass the ownership test while customers do not:

```python
INVOICES = {1001: {"owner": "ana", "total": "42.00"}, 1002: {"owner": "ben", "total": "1,250.00"}}
ROLES = {"ana": "customer", "ben": "customer", "rosa": "admin"}

def get_invoice(current_user, invoice_id):
    if current_user is None:
        raise PermissionError("login required")
    invoice = INVOICES.get(invoice_id)
    is_admin = ROLES.get(current_user) == "admin"
    if invoice is None or (not is_admin and invoice["owner"] != current_user):
        raise PermissionError("not found")
    return invoice

print("rosa (admin) 1002:", get_invoice("rosa", 1002))
print("ana 1001:", get_invoice("ana", 1001))
try:
    get_invoice("ana", 1002)
except PermissionError as e:
    print("ana 1002:", e)
```

Output:

```text
rosa (admin) 1002: {'owner': 'ben', 'total': '1,250.00'}
ana 1001: {'owner': 'ana', 'total': '42.00'}
ana 1002: not found
```

In a real system, administrator access to customer data should also be logged (accounting).

**3.** The attack string `nobody' OR role='admin` produces the query `SELECT name, role FROM users WHERE name = 'nobody' OR role='admin'`, which returned only `[('rosa', 'admin')]` when run against the same table. The safe version sends the whole string as a single data value for the `name` parameter, so the database looks for a user literally named `nobody' OR role='admin` and finds none. No change to the input can alter the query’s structure, because the structure was fixed before the data arrived.

**4.** Parameters can only stand in for data values, not for identifiers such as column or table names or keywords such as `ASC` and `DESC`. The program should map allowed user choices to fixed strings it controls, for example `{"date": "order_date", "total": "order_total"}`, and reject anything not in the map, then build the `ORDER BY` from the mapped value.

**5.** (a) Stored XSS: the payload is saved and served to every viewer. (b) Reflected XSS: the search term from the request is echoed in the response. (c) DOM-based XSS: the browser’s own JavaScript moves untrusted data into the page.

**6.** With `SameSite=Lax` or `Strict`, the browser does not attach the session cookie to cross-site requests such as a hidden form submitted from a malicious site (Lax still sends it on top-level GET navigations), so the forged request arrives unauthenticated and fails. Changing state with GET is still bad because Lax cookies are sent on top-level GET navigation, links can be triggered in many ways (image tags, prefetching, crawlers), GET requests end up in logs and browser history, and HTTP semantics say GET must be safe to repeat.

**7.** In DNS rebinding, the attacker controls a domain whose DNS server answers with a public address (passing the check) and then, moments later, with a private address such as 169.254.169.254 when the application actually connects, because the application resolves the name twice. Fix it by resolving once, validating every resolved address, and then connecting to that exact validated IP address (setting the HTTP Host header to the original name), refusing redirects or validating each redirect target the same way, and running the fetcher in a network segment with no route to internal or metadata addresses.

**8.** An allowlist that permits only expected characters and one optional extension:

```python
import os, re

BASE = os.path.realpath("uploads")
ALLOWED = re.compile(r"[A-Za-z0-9_-]+(\.[A-Za-z0-9]+)?")      # letters, digits, - and _, one dot

def safe_name(filename: str) -> str:
    if not ALLOWED.fullmatch(filename):
        raise PermissionError(f"rejected: {filename!r}")
    return os.path.join(BASE, filename)

for name in ["menu.pdf", "../../etc/passwd", "report.final.pdf", "photo 1.jpg", "a\x00.txt", "notes"]:
    try:
        print(f"{name!r:22} ok -> {os.path.basename(safe_name(name))}")
    except PermissionError as e:
        print(f"{name!r:22} {e}")
```

Output:

```text
'menu.pdf'             ok -> menu.pdf
'../../etc/passwd'     rejected: '../../etc/passwd'
'report.final.pdf'     rejected: 'report.final.pdf'
'photo 1.jpg'          rejected: 'photo 1.jpg'
'a\x00.txt'            rejected: 'a\x00.txt'
'notes'                ok -> notes
```

An allowlist is stronger because it defines exactly what is acceptable, so unanticipated tricks (null bytes, Unicode look-alikes, alternative separators, encoded dots) are rejected automatically; a blocklist must anticipate every bad pattern and fails open on anything it forgot. Combining it with the `realpath` check from Section 7.8 adds defence in depth.

**9.** Running `headers_server.py` and `curl -sI http://127.0.0.1:8000/` shows the headers listed in Section 7.10. A suitable policy:

```text
Content-Security-Policy: default-src 'self'; script-src 'self'; img-src 'self' https://images.bakery.example; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
```

`script-src 'self'` allows scripts only from the site’s own origin, with no inline scripts; `img-src` adds the image host; `object-src 'none'` blocks plugins, and `base-uri` stops attackers changing the base URL for relative links.

**10.** With an SBOM for every product and SCA scanning, the company can search for the vulnerable library and version and know within minutes which applications, containers and devices contain it, including indirect dependencies, then prioritise patching the exposed ones and tell customers accurately whether they are affected. Without them, teams must manually search source code, build files and running systems, often missing copies bundled inside other software, which takes days or weeks while attackers are already scanning.

## Chapter 8

**1.** (a) Customer, for IaaS virtual machines. (b) Customer: configuration and data are always the customer’s. (c) Provider: physical infrastructure. (d) Customer: SaaS sharing settings and user behaviour are the customer’s responsibility.

**2.** Temporary credentials expire automatically (often within an hour), are issued on demand to a specific workload, and never need to be stored in code or configuration, so a leak has a short useful life and there is nothing long-lived to steal. Long-lived access keys work until someone revokes them and are easily copied into code, laptops and logs. Roles suit cloud workloads such as virtual machines, functions and CI pipelines (via workload identity federation); long-lived keys are sometimes unavoidable for legacy on-premises systems or third-party tools that cannot assume roles, and then they need tight scoping, secure storage and regular rotation.

**3.** The policy, saved as `reports_policy.json`:

```text
{"Version": "2012-10-17", "Statement": [
  {"Effect": "Allow", "Action": "s3:GetObject", "Resource": "arn:aws:s3:::bakery-analytics/reports/*"}
]}
```

`python3 policy_lint.py reports_policy.json` printed `0 finding(s)`. If the function also needs to list the folder, add `s3:ListBucket` on the bucket ARN with a condition restricting the `s3:prefix` to `reports/`.

**4.** Add a check inside the loop, before the resource check:

```python
        if any(a in ("iam:PassRole", "iam:*") for a in actions):
            yield i, "can manage or hand out permissions (" + ", ".join(a for a in actions if a.startswith("iam:")) + ")"
```

Tested on a policy allowing `iam:PassRole` and `ec2:RunInstances`, it printed `statement 0: can manage or hand out permissions (iam:PassRole)` and `1 finding(s)`. Permissions over permissions are dangerous because they enable privilege escalation: an identity that can create policies, attach them, or pass a powerful role to a new server or function it launches can grant itself, or acquire, far more access than it was given.

**5.** Add to the `PATTERNS` dictionary:

```python
    "Slack token": re.compile(r"\bxox[bp]-[A-Za-z0-9-]{10,}\b"),
```

A test file `slackrepo/bot.py` containing `SLACK = "xoxb-EXAMPLE-NOT-A-REAL-TOKEN"` produced `slackrepo/bot.py:1: Slack token` and `1 possible secret(s) found`. Pattern scanners produce false positives because some legitimate strings match the pattern (test fixtures, documentation examples, random identifiers), and the generic rule flags any long quoted value assigned to a variable with a suggestive name. Production scanners reduce noise with entropy checks, allowlists and live validation against the issuing service.

**6.** In order: (1) revoke or deactivate the key immediately, since deleting the commit does not remove it from history and bots harvest public repositories within minutes; (2) review cloud audit logs for any use of the key since the commit, and investigate anything unexpected, such as new resources, users or data access; (3) create a replacement only if still needed, preferably moving to roles or short-lived credentials; (4) remove the secret from the repository history if appropriate and rotate any other secrets in the same file; (5) add pre-commit secret scanning and repository scanning to prevent recurrence; (6) record the incident and lessons learned.

**7.** Run `docker run --rm bakery-app:1.0 apk add curl` and the same command with the hardening flags. Both printed `ERROR: Unable to lock database: Permission denied` and `ERROR: Failed to open apk database: Permission denied`. In the default mode the container runs as the unprivileged `appuser`, and only root can write the package database and system directories. The hardened mode adds a second barrier, the read-only root filesystem, so even a root process could not install anything. With `--user 0` and no read-only flag, the package manager could write to the filesystem; in the test sandbox it then stopped only because it had no package index downloaded, and with network access to the repository the installation would succeed. That is exactly the freedom an attacker with code execution wants, and exactly what the defaults deny.

**8.** (1) Pods can talk to every other pod by default; fix with default-deny network policies. (2) Containers may run as root or privileged unless restricted; fix by enforcing the restricted pod security standard. (3) Service accounts get tokens mounted automatically and are often bound to broad roles; fix with `automountServiceAccountToken: false` where not needed and least-privilege RBAC. Also: secrets are only base64-encoded unless encryption at rest is enabled, and the API server should not be publicly exposed.

## Chapter 9

**1.** (a) Kill chain: weaponisation (preparing infrastructure); ATT&CK: Resource Development. (b) Exploitation; Execution (User Execution). (c) Installation; Persistence (scheduled task). (d) Actions on objectives; Exfiltration (with compression often counted under Collection). (e) Actions on objectives (the kill chain has no separate stage for this); Discovery.

**2.** The attacker logs in with a valid password, so there is no weaponisation or delivery of malware, no exploitation and no installation; the kill chain’s middle stages simply do not apply. And everything the attacker then does in the cloud account (listing resources, creating keys, copying data) is squashed into “actions on objectives”. ATT&CK covers it naturally: Valid Accounts (cloud accounts) for Initial Access and Persistence, Discovery techniques for cloud resources, account manipulation for Persistence, and Exfiltration techniques, each with platform-specific detail for IaaS and SaaS.

**3.** A hash identifies one exact file; the attacker recompiles or changes a byte and the block is useless within minutes. Detecting the behaviour of reading credential memory catches every tool and every variant that does it, including unknown ones, so to evade it the attacker must abandon the technique itself, which is the top of the Pyramid of Pain and costs them far more.

**4.** On the ATT&CK site in December 2026, T1078 Valid Accounts is listed under four tactics: Initial Access, Persistence, Privilege Escalation and Stealth. One technique serves several tactics because the same action achieves different goals depending on context: logging in with stolen credentials can be how an attacker first gets in, how they keep access after malware is removed, how they gain higher privileges (if the account is an administrator), and how they blend in with normal activity.

**5.** This version reuses `TACTICS` and `EVENTS` from `timeline.py`:

```python
from collections import Counter
exec(open("../ch9/timeline.py").read().split("fmt =")[0])     # reuse TACTICS and EVENTS

counts = Counter(e[1] for e in EVENTS)
for tactic in TACTICS:
    if counts[tactic]:
        print(f"{tactic:20} {counts[tactic]}")

print("\nControls in the order they would have acted:")
seen = []
for when, tactic, technique, what, control in EVENTS:          # EVENTS is already in time order
    if control not in seen:
        seen.append(control)
        print(f"  {when}  {control}")
```

Output:

```text
Initial Access       1
Execution            2
Persistence          1
Privilege Escalation 1
Defense Impairment   1
Credential Access    1
Discovery            1
Lateral Movement     1
Command and Control  1
Exfiltration         1
Impact               2

Controls in the order they would have acted:
  2026-03-02 09:12  Email filtering, user reporting
  2026-03-02 09:14  Application allowlisting
  2026-03-02 09:15  EDR behaviour rule
  2026-03-02 09:16  EDR, autorun monitoring
  2026-03-02 09:20  DNS and proxy monitoring
  2026-03-04 22:40  Alert on directory enumeration
  2026-03-04 23:05  Credential Guard, EDR
  2026-03-05 01:10  Separate admin accounts, MFA
  2026-03-05 01:30  Segmentation, admin tiering
  2026-03-07 02:00  Egress monitoring, DLP
  2026-03-08 03:00  Tamper protection, alert on agent loss
  2026-03-08 03:10  Immutable, offline backups
  2026-03-08 03:15  Backups and recovery plan
```

The counts follow the order of `TACTICS`, so they read in matrix order rather than alphabetically.

**6.** The phishing email, execution, persistence and command and control would all succeed, and discovery and credential dumping too, since none of the three controls acts there. The stolen admin credential would fail at login because MFA is required, forcing the attacker to find another route; if they found one (for example a server admin session without MFA) they could reach file servers, but the 80 GB upload at 2 a.m. would trigger the egress monitoring alert, giving the firm about a day’s warning before encryption. If encryption still happened, the immutable backups would survive, so the firm could restore without paying, though the stolen data might still be used for extortion. Three well-chosen controls turn a catastrophe into a serious but survivable incident.

**7.** Attackers rarely skip steps entirely; if the timeline shows no Collection, the attacker almost certainly gathered files somewhere, but nothing recorded file access on the servers. Missing events usually mean missing logs, short retention, or logs the attacker deleted. Improvements: enable file-access auditing (or EDR file telemetry) on file servers holding sensitive data, and forward all endpoint, server and identity logs to a central SIEM with retention of at least a year, out of reach of domain administrators.

**8.** Examples: staff names and roles on the website (reduce detail, use role-based contact addresses); email address format, inferable from public addresses (accept it but rely on MFA and filtering); the technologies in use, from job adverts (describe skills generically); photos showing badges or screens on social media (a photography policy); subdomains in certificate transparency logs revealing test systems (decommission or protect them).

## Chapter 10

**1.** Authority: “This is the university IT team; confirm your password to keep your account” (habit: IT never asks for passwords; check through the official portal). Urgency: “Your student loan payment fails tonight unless you update your bank details” (habit: log in through the official site, never a link). Fear: “Your exam results are withheld pending a fine” (habit: verify with the registry). Social proof: “500 students in your course have already claimed this grant” (habit: check the university’s own announcements). Liking: a friendly message from a classmate’s hijacked account asking you to vote via a link (habit: confirm with the friend another way). Reciprocity: “Free textbook download, just log in with your university account” (habit: never enter credentials on unfamiliar sites; use a password manager, which will not autofill on a fake domain).

**2.** SPF checks that the sending server’s address is authorised by the domain in the envelope sender. DKIM checks a cryptographic signature from the signing domain, proving the message was not altered. DMARC requires that the domain passing SPF or DKIM aligns with the visible From domain, and states what to do on failure. A look-alike domain passes all three because the attacker owns it and can publish valid SPF, DKIM and DMARC records for it; the checks prove the message really came from `rosas-bakery-invoices.example`, not that this domain is the one you trust.

**3.** Changing the Return-Path and SPF domain to `rosasbakery.example`, setting DKIM and DMARC to pass, and removing Reply-To left only two flags:

```text
Subject: URGENT - supplier payment needed today
 - pressure language: urgent, today, overdue, before 5pm, keep this between us, changed banks, can't talk
 - link shows portal.rosasbakery.example but goes to rosasbakery-payments.example
Risk score: 2 red flags
```

A compromised genuine account passes every authentication check, because the message really does come from Rosa’s account. Only content signals remain, and a careful attacker could remove those too (a calm tone, no link, just a request). Technical checks cannot reliably catch BEC from a compromised account; process controls, such as call-back verification of payment changes, can.

**4.** A separate check that can be merged into `phish_check.py`:

```python
"""Addition to phish_check.py: flag risky attachment types."""
import sys
from email import policy
from email.parser import BytesParser

RISKY = {".iso", ".img", ".html", ".htm", ".js", ".exe", ".scr", ".lnk", ".vbs", ".hta", ".one"}
msg = BytesParser(policy=policy.default).parsebytes(open(sys.argv[1], "rb").read())
for part in msg.iter_attachments():
    name = part.get_filename() or ""
    ext = name[name.rfind("."):].lower() if "." in name else ""
    if ext in RISKY:
        print(f"risky attachment: {name}")
```

A test message built with Python’s `email` library, with attachments `Invoice_2291.html` and `menu.pdf`, produced `risky attachment: Invoice_2291.html`. HTML attachments are a common phishing technique because they can contain a complete fake login page that opens locally, bypassing link scanners.

**5.** (a) Infostealer delivered as a trojan. (b) Worm. (c) Wiper disguised as ransomware, as with NotPetya.

**6.** Backups let a victim restore encrypted data without paying, but double extortion adds a second threat: publishing the stolen data. Backups do nothing about that. Additional controls: detecting and blocking large outbound transfers (egress monitoring, DLP), encrypting sensitive data at rest with keys the attacker cannot easily reach, minimising the sensitive data kept at all, segmenting so attackers cannot reach the most sensitive stores, and early detection so the attacker is removed before exfiltration.

**7.** Password spraying tries a few common passwords against many accounts; logs show one source (or a set of sources) failing once or twice for each of many different usernames, slowly, staying under lockout thresholds. Credential stuffing replays specific username and password pairs from breaches; logs show huge volumes of attempts, each username tried with one specific password, often from many rotating addresses, with a small success rate on accounts that reused passwords.

**8.** The attacker sends small requests to open servers (such as DNS or NTP) with the source address forged to be the victim’s. The servers send their larger replies to the victim, multiplying the attacker’s bandwidth by the amplification factor and hiding the attacker’s real address. Ingress filtering (BCP 38) means networks drop outgoing packets whose source address could not legitimately come from inside them, so forged source addresses never reach the internet; without spoofing, reflection and amplification are impossible.

**9.** Example procedure: (1) No payment or change of bank details is ever made on the strength of a call, video call, email or message alone, whoever it appears to come from. (2) Any such request is confirmed by calling the requester back on a number from the company directory, not one supplied in the request. (3) Payments above a set amount need approval from two people through the payment system. (4) Requests for secrecy or extreme urgency are treated as warning signs and reported to security. (5) Staff are explicitly told they will never be criticised for following this procedure, even if the request turns out to be genuine. Because verification uses an independent channel, the quality of the deepfake is irrelevant.

**10.** Prompt injection in customer messages instructing the agent to issue a refund: control with hard limits enforced outside the model (refunds only for real orders, below a set amount, matching the account) and human approval above a threshold. Data poisoning or manipulation of the knowledge base it retrieves policies from: control access to that content, review changes, and track provenance. Abuse of its API credentials or excessive permissions to reach other systems: give the agent least-privilege, scoped credentials and log every action for review.

## Chapter 11

**1.** Inherent risk is the level before any controls; residual risk is what remains after controls are applied. A business leader should accept residual risk because the decision weighs security against business goals, cost and opportunity, which is a business judgement; the security team advises on the size of the risk and options to reduce it, but the person accountable for the business outcome must own the decision.

**2.** Adding risks is a matter of new tuples in `RISKS`. A 5 by 5 matrix of the inherent scores:

```python
exec(open("../ch11/risk_register.py").read().split("def band")[0])   # reuse RISKS
grid = [[0] * 5 for _ in range(5)]
for name, l, i, *_ in RISKS:
    grid[l - 1][i - 1] += 1
print("Likelihood (rows) x impact (columns), inherent risk counts")
print("      " + "  ".join(f"I{i}" for i in range(1, 6)))
for l in range(5, 0, -1):
    print(f"  L{l}  " + "   ".join(str(grid[l - 1][i - 1]) if grid[l - 1][i - 1] else "." for i in range(1, 6)))
```

Output for the six original risks:

```text
Likelihood (rows) x impact (columns), inherent risk counts
      I1  I2  I3  I4  I5
  L5  .   .   .   1   .
  L4  .   .   .   1   1
  L3  .   .   1   .   .
  L2  .   .   1   1   .
  L1  .   .   .   .   .
```

High risks cluster in the top-right corner, which is where attention should go first.

**3.** Before: SLE $150,000 × ARO 2 = ALE $300,000 a year. After: SLE $2,000 × ARO 2 = ALE $4,000 a year (theft is just as likely, but each theft costs only the hardware and handling). Encryption is worth up to $296,000 a year, far more than it costs, which is why disk encryption is universal advice.

**4.** (a) Transfer, since the payment provider handles card data and much of the compliance burden. (b) Avoid. (c) Mitigate. (d) Accept, with a compensating control (isolation) and a time limit.

**5.** Govern: the head teacher and governors approve a security policy and assign responsibility. Identify: keep an inventory of devices, accounts and systems holding student data. Protect: MFA for staff accounts, automatic updates, backups. Detect: monitor sign-in alerts from the email platform and EDR alerts. Respond: an incident plan with contacts for the IT provider, local authority and data protection regulator. Recover: tested restores of the student information system and a communication plan for parents.

**6.** Certification shows that an organisation runs a management system: it identified risks, chose controls, documents them and reviews them, as checked by sampling at audit time. It does not guarantee every control works everywhere all the time, that the risk assessment was ambitious enough, or that new threats are covered; attackers need only one gap, and audits sample. Breaches also come from accepted risks, third parties and novel attacks.

**7.** GDPR (or UK GDPR), since customer personal data is involved: notify the supervisory authority within 72 hours of becoming aware if the breach is likely to result in a risk to people, and notify affected individuals without undue delay if the risk is high. PCI DSS applies if card data was involved, with obligations to the card brands and acquiring bank. NIS2 may apply if the retailer falls into a covered sector and size category; online marketplaces are among the digital providers covered, and NIS2 requires an early warning within 24 hours. Consumer protection and national laws may add further duties, and the retailer should involve its legal advisers and insurer immediately.

**8.** Example answers. (a) Hospital pharmacy: RTO about 1 hour (medication dispensing affects patient safety; manual fallback for minutes only), RPO near zero (lost prescriptions are dangerous), achieved with replication. (b) Payroll: RTO about 2 to 3 days, depending on the pay cycle, RPO 24 hours (a day’s changes can be re-entered). (c) Intranet: RTO about 1 week, RPO about 1 week (inconvenient but not critical). Justify with the business impact of downtime and data loss.

## Chapter 12

**1.** Microsoft 365 / identity sign-in logs (account takeover, password spraying); Microsoft 365 audit logs for mail and files (mass downloads, forwarding rules); EDR on laptops (malware, credential dumping); cloud audit logs for the web application’s platform (key creation, policy changes); web application and web server logs (injection attempts, unusual errors); DNS or secure web gateway logs (command-and-control beacons, connections to malicious domains).

**2.** A SIEM collects, normalises, stores and searches logs and runs detection rules to generate alerts. A SOAR platform takes actions: it runs playbooks that automate investigation and response steps, often triggered by SIEM alerts. Example playbook for a suspected phishing report: extract URLs and attachments, check them against threat intelligence and a sandbox, search for the same message in other mailboxes, delete it everywhere if malicious, block the sender domain, and open a ticket for an analyst to review any users who clicked.

**3.** This version takes the threshold and window as arguments and adds a rule for one account failing from many addresses:

```python
"""detect_spray.py with configurable thresholds and a second rule for distributed guessing."""
import argparse, json
from collections import defaultdict
from datetime import datetime, timedelta

p = argparse.ArgumentParser()
p.add_argument("logfile")
p.add_argument("--threshold", type=int, default=4)
p.add_argument("--window", type=int, default=5, help="minutes")
args = p.parse_args()
WINDOW, THRESHOLD = timedelta(minutes=args.window), args.threshold

events = [json.loads(line) for line in open(args.logfile)]
for e in events:
    e["time"] = datetime.fromisoformat(e["time"].replace("Z", "+00:00"))

by_ip, by_user = defaultdict(list), defaultdict(list)
for e in sorted(events, key=lambda e: e["time"]):
    if e["event"] != "login_failed":
        continue
    by_ip[e["src_ip"]].append((e["time"], e["user"]))
    by_user[e["user"]].append((e["time"], e["src_ip"]))
    users = {u for t, u in by_ip[e["src_ip"]] if e["time"] - t <= WINDOW}
    if len(users) == THRESHOLD:
        print(f"SPRAY: {e['src_ip']} failed for {THRESHOLD} accounts within {args.window} min")
    ips = {ip for t, ip in by_user[e["user"]] if e["time"] - t <= timedelta(minutes=10)}
    if len(ips) == 4:
        print(f"DISTRIBUTED GUESSING: {e['user']} failed from 4 addresses within 10 min")
```

Against the chapter’s `events.jsonl` with `--threshold 3`, it printed `SPRAY: 198.51.100.23 failed for 3 accounts within 5 min`. A second test file with four failures for `rosa` from four different addresses in three minutes printed `DISTRIBUTED GUESSING: rosa failed from 4 addresses within 10 min`. The new rule detects a targeted brute-force or credential-stuffing attack on one account spread across a botnet or proxy network to avoid per-address limits.

**4.** Indicator matches look for exact known-bad artefacts, so almost every match is genuinely bad, but they miss anything new. Behavioural detections look for patterns that attackers share with legitimate activity (administrators also run PowerShell and query the directory), so they inevitably fire on some benign events. Detection engineers manage this by testing rules against real data before deployment, adding context and exclusions for known-good activity, combining several weak signals into one stronger alert, assigning severity carefully, and measuring and tuning false-positive rates continuously.

**5.** Preparation: buying an EDR product. Detection and analysis: confirming an alert is a real intrusion. Containment: isolating an infected laptop. Recovery: restoring a server from backup. Post-incident: writing the lessons-learned report.

**6.** Scenario: at 11 p.m. on Friday the on-call engineer sees ransom notes on file servers. Questions: Who has authority to take systems offline, and how do we reach them tonight if email and chat are encrypted? Which systems do we isolate first, and how do we preserve evidence? Who do we call: insurer, incident response firm, legal adviser, police, regulator, and within what deadlines? Are our backups intact and when did we last test a full restore? What do we tell staff and customers, and who approves the message? Do we have a position on paying a ransom?

**7.** A penetration test examines a defined scope (an application, a network) for as many exploitable weaknesses as possible in a short period, usually with defenders aware; it suits new systems, compliance requirements and periodic assurance. A red team exercise emulates a specific realistic adversary pursuing a goal (for example, reaching payroll data) across people, processes and technology over a longer period, usually without most defenders knowing; it tests detection and response, and suits mature organisations that have already fixed basic vulnerabilities.

## Chapter 13

**1.** Example: “My most important assets are my email account, my bank account and my photos. The most likely threats are phishing and scam calls, reused passwords leaked in breaches, and losing my phone. My top defences are a password manager with passkeys on email and banking, automatic updates with cloud backup, and a rule to call back on known numbers before acting on any urgent request.”

**2.** Answers are personal. A good audit records the MFA method (ideally a passkey or security key, with SMS replaced where possible), checks recovery email and phone are current and yours, removes connected apps you do not recognise or no longer use, and deletes any forwarding or filter rules you did not create, because attackers use these to keep access after a password change.

**3.** Signs: you were not expecting a delivery; the message creates urgency (a fee or redelivery deadline); the link uses a domain that is not the carrier’s real one, or a URL shortener; it asks for payment or card details for a small fee. Instead, open the carrier’s official app or type its website address yourself and enter the tracking number from your original order.

**4.** This is almost certainly a scam: the “fraud team” is the fraudster, and the code is a one-time passcode for a login, payment or new device they are trying to authorise on your account. Banks never ask you to read out such codes. Hang up, do not share the code, then call your bank using the number on your card or in its app to report the call and check your account.

**5.** A good plan fits on a page: who leads (named person and deputy) and how to reach them by phone if email is down; contacts for the IT provider, bank, insurer, police fraud reporting and the data protection regulator; first steps for common incidents (suspicious email clicked, account compromised, laptop lost, ransomware, payment fraud); where backups are and who can restore them; how to record what happened; and who communicates with donors and beneficiaries.

**6.** Answers depend on the organisation. Typical high-priority gaps are missing MFA, no payment verification rule, untested or deletable backups, shared accounts, and staff using personal accounts for business files; prioritise by how likely and damaging each is, as in Chapter 11.

**7.** “Reusing passwords means one leaked password unlocks many of your accounts, and that is how most account takeovers happen. A password manager gives every site a different strong password, so a breach of one site cannot spread, and it refuses to fill passwords into fake look-alike sites. You protect the manager itself with one strong passphrase and MFA, which is far easier than remembering dozens of passwords.”

## Chapter 14

**1.** Example for a SOC analyst: uses networking (Chapter 3), log analysis (Section 6.7) and ATT&CK (Chapter 9); likely needs to develop SIEM query skills. For a cloud security engineer: uses cloud IAM (Chapter 8), cryptography (Chapter 4) and threat modelling (Chapter 2); likely needs to develop infrastructure-as-code skills.

**2.** Answers vary. A typical advert asks for networking fundamentals (Chapter 3), operating systems (Chapter 6), familiarity with SIEM and EDR (Chapters 6 and 12), knowledge of common attacks and frameworks (Chapters 9 to 11), scripting (examples throughout), and communication skills; certifications such as Security+ are often listed.

**3.** Authorisation turns an otherwise criminal act into a legitimate service; without it, testing is unauthorised access under computer misuse laws, whatever your intentions. It must come from someone with authority over the systems being tested. An employee cannot authorise testing of their employer’s cloud provider’s underlying infrastructure, a SaaS application the company uses, or a shared hosting platform, because those systems belong to someone else; providers publish their own testing policies that must be followed.

**4.** Stop immediately. Do not change the number again to see more orders, do not download, keep or share any data you saw, and do not try other attacks to confirm the issue. Note what you did and when. Report it to the company through its vulnerability disclosure channel or `security.txt` contact, or its customer service if there is no channel, describing the issue clearly and minimally. If there is no response after a reasonable time, seek advice (for example from a national CERT) rather than publishing.

**5.** Answers vary by organisation. A typical `security.txt` lists a contact address or web form for vulnerability reports, an expiry date, a link to the organisation’s disclosure policy, preferred languages, an encryption key for sensitive reports, and sometimes acknowledgements or hiring pages.

**6.** Answers vary. For example, on being asked to sign off an unacceptable risk: one side argues the business has the right to accept risk and the security professional’s job is to advise, not decide; the other argues that if the risk endangers customers or breaks the law, signing implies endorsement. A good resolution documents the advice clearly, escalates to the risk owner and, if necessary, higher, refuses to misrepresent the risk, and uses legal or whistleblowing routes only where the law or serious harm is involved.

**7.** Answers are personal; a good plan, like Section 14.9, has concrete monthly goals, a mix of study, practice and certification, real-world experience, and visible evidence such as write-ups and projects.
