# Chapter 4: Cryptography in practice


Cryptography is the mathematics of keeping secrets and proving facts in the presence of adversaries. It protects every web page you load, every message you send and every software update you install. This chapter explains the handful of building blocks practitioners use, shows each one working in a few lines of Python, and spends as much time on how cryptography fails in practice as on how it works, because real breaches almost never come from broken mathematics and almost always from broken use.

## 4.1 What cryptography can and cannot do

Cryptography provides four services, which map onto the properties from Chapter 2:

| Service | Property | Building block |
| --- | --- | --- |
| Keep data secret | Confidentiality | Encryption (symmetric and asymmetric) |
| Detect changes | Integrity | Hash functions, message authentication codes, authenticated encryption |
| Prove who sent something | Authenticity | Message authentication codes, digital signatures, certificates |
| Prevent denial | Non-repudiation | Digital signatures |

It cannot protect data on a compromised endpoint (malware on your laptop reads files after they are decrypted), protect keys that are stored carelessly, or fix a flawed design. A common saying puts it well: cryptography turns a large security problem into a small one, keeping the keys safe. Key management, not algorithms, is where most of the work and most of the failures lie.

One rule above all: **do not invent your own cryptography.** Use well-reviewed algorithms through well-maintained libraries, with their safe defaults. Every example in this chapter does exactly that.

## 4.2 Hash functions

A **cryptographic hash function** takes input of any size and produces a fixed-size output, the **digest** or hash, such that:

- the same input always gives the same digest;
- it is infeasible to find an input that produces a given digest (**preimage resistance**);
- it is infeasible to find two different inputs with the same digest (**collision resistance**);
- a tiny change to the input changes the digest completely (the **avalanche effect**).

Hashing is one-way. There is no key and no way to “decrypt” a hash. That makes it a fingerprint, not a lock.

```python
import hashlib

for text in ["hello", "hello!", "Hello"]:
    digest = hashlib.sha256(text.encode()).hexdigest()
    print(f"{text!r:9} {digest}")

print(hashlib.sha256(b"a" * 1_000_000).hexdigest()[:16], "(1 MB of 'a', first 16 hex digits)")
print("digest length:", hashlib.sha256().digest_size * 8, "bits")
```

Output:

```text
'hello'   2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
'hello!'  ce06092fb948d9ffac7d1a376e404b26b7575bcc11ee05a4615fef4fec3a308b
'Hello'   185f8db32271fe25f561a6fc938b2e264306ec304eda518007d1764826381969
cdc76e5c9914fb92 (1 MB of 'a', first 16 hex digits)
digest length: 256 bits
```

Adding one character or changing one capital letter produces an unrelated digest, and a megabyte of input still yields 256 bits.

The current workhorses are **SHA-256** and the rest of the SHA-2 family, and **SHA-3**. **MD5** and **SHA-1** are broken: researchers have produced practical collisions for both (for SHA-1, the SHAttered attack of 2017 produced two different PDF files with the same hash). They must not be used where an attacker could benefit from a collision, such as certificates or signatures, although you will still see MD5 used as a quick non-security checksum.

The most everyday use of hashing is checking that a file has not changed, for instance after downloading software:

```console
$ echo "Quarterly accounts v3" > report.txt
$ sha256sum report.txt
c01402e0d7fe4a2459d95f611aef9a76c4c99f830a2933f37fedec793ada9012  report.txt
$ sha256sum report.txt > report.txt.sha256
$ sha256sum -c report.txt.sha256
report.txt: OK
$ echo "Quarterly accounts v4" > report.txt
$ sha256sum -c report.txt.sha256
report.txt: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
```

A checksum detects accidental corruption and tampering, but only if you get the expected checksum from a trusted place. If an attacker can replace the download, they can usually replace the checksum on the same web page too. That is why software publishers sign their releases (Section 4.6).

## 4.3 Storing passwords

A system that checks passwords must store something to check them against. Storing the passwords themselves is indefensible: one database leak exposes every user, and since people reuse passwords, every user’s other accounts too. Encrypting them is little better, because the key sits on the same server. The right answer is to store a hash, but not a plain fast hash.

The problem with a fast hash such as SHA-256 is that it is fast. An attacker who steals the hash database can try billions of guesses per second on graphics cards, working through dictionaries of common passwords and every password leaked in past breaches. A second problem is that identical passwords produce identical hashes, so one cracked hash reveals every user with the same password, and attackers can precompute huge tables of hashes for common passwords, called **rainbow tables**.

The solution has two parts. A **salt** is a random value, unique per user, stored alongside the hash and mixed into it, so identical passwords produce different hashes and precomputed tables are useless. A **password hashing function** is deliberately slow and, in modern designs, needs a lot of memory, so each guess is expensive even on specialised hardware. The recommended functions are **Argon2id** (winner of the 2015 Password Hashing Competition), **scrypt**, **bcrypt** and, where standards compliance requires it, **PBKDF2** with a high iteration count. The OWASP Password Storage Cheat Sheet gives current settings for each.

This program shows the difference on one CPU core:

```python
"""Why passwords need a slow, salted hash: compare SHA-256 with Argon2id."""
import hashlib, time
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# 1. A fast hash: how many guesses per second could an attacker try?
start = time.perf_counter()
for i in range(200_000):
    hashlib.sha256(f"guess{i}".encode()).digest()
rate = 200_000 / (time.perf_counter() - start)
print(f"SHA-256: about {rate:,.0f} guesses per second on one CPU core")

# 2. Unsalted hashes: identical passwords give identical hashes
for user, pw in [("ana", "Summer2026!"), ("ben", "Summer2026!")]:
    print(user, hashlib.sha256(pw.encode()).hexdigest()[:24], "...")

# 3. Argon2id: salted, slow and memory-hard
ph = PasswordHasher()          # library defaults follow RFC 9106 guidance
start = time.perf_counter()
h1 = ph.hash("Summer2026!")
elapsed = time.perf_counter() - start
h2 = ph.hash("Summer2026!")
print(f"Argon2id: {elapsed * 1000:.0f} ms per hash, about {1 / elapsed:,.0f} guesses per second")
print("hash 1:", h1)
print("hash 2:", h2)
print("same password, different hashes:", h1 != h2)

print("correct password verifies:", ph.verify(h1, "Summer2026!"))
try:
    ph.verify(h1, "summer2026!")
except VerifyMismatchError:
    print("wrong password rejected")
```

Output (timings, salts and hashes will differ on your machine):

```text
SHA-256: about 1,645,694 guesses per second on one CPU core
ana a5c95e887dbf1c0a49fd01bc ...
ben a5c95e887dbf1c0a49fd01bc ...
Argon2id: 69 ms per hash, about 14 guesses per second
hash 1: $argon2id$v=19$m=65536,t=3,p=4$Fmrdpj9VkuBzcgV2taouDg$z+YcUY/brDMBeAQ7XKUNFG8Zr63ylJsoLbgnwNfzPU8
hash 2: $argon2id$v=19$m=65536,t=3,p=4$X+ZMMi0M/089saqxDawUmA$PBiurCyKZJWT09zch12OcnGj3hasaLwJhFrbx+oId9k
same password, different hashes: True
correct password verifies: True
wrong password rejected
```

One core of a laptop manages about 1.6 million SHA-256 guesses a second, and a graphics card manages thousands of times more. Argon2id cuts the same core to about 14 guesses a second, and its 64 MiB memory requirement (`m=65536` in kibibytes) stops graphics cards running thousands of guesses in parallel cheaply. The stored string records everything needed to verify later: the algorithm, its version, the cost settings, the salt and the hash. That format also lets a system raise the cost settings over the years and rehash each password the next time its owner logs in.

The slow hash buys time; it does not make a weak password strong. `Summer2026!` would still fall quickly to a dictionary attack because it follows a pattern every cracking tool tries early. Chapter 5 covers what makes a password strong and why passkeys are replacing passwords altogether.

## 4.4 Message authentication codes

A hash proves a file matches a known fingerprint, but anyone can compute a hash. To prove a message came from someone who knows a secret, use a **message authentication code (MAC)**: a short tag computed from the message and a secret key. The most widely used is **HMAC**, built on a hash function. Payment processors use HMAC to sign the notifications (webhooks) they send to shops, so a shop can tell a genuine “order paid” message from a forgery.

```python
"""HMAC: a keyed hash that proves a message came from someone holding the key."""
import hmac, hashlib

key = b"shared-secret-between-shop-and-processor"
msg = b'{"order": 1042, "amount": "18.50", "status": "paid"}'

tag = hmac.new(key, msg, hashlib.sha256).hexdigest()
print("tag:", tag)

def is_authentic(message, received_tag):
    expected = hmac.new(key, message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, received_tag)   # constant-time comparison

print("genuine message:", is_authentic(msg, tag))
forged = msg.replace(b"18.50", b"0.01")
print("altered amount: ", is_authentic(forged, tag))
```

Output:

```text
tag: be7b2cf43ca507038a73d7c5b99963a36df6b27d86460499250f02c47318d644
genuine message: True
altered amount:  False
```

Note `hmac.compare_digest`. An ordinary `==` comparison stops at the first differing character, so it returns slightly faster for a guess that is wrong early than for one that is wrong late. With enough measurements an attacker can use those tiny timing differences to recover a valid tag one character at a time. A constant-time comparison always takes the same time. This is an example of a **side-channel attack**, which extracts secrets from how a system behaves (time, power, sound, error messages) rather than from what it outputs.

## 4.5 Symmetric encryption

**Symmetric encryption** uses one secret key to encrypt and to decrypt. It is fast and is used for nearly all bulk encryption: disks, files, databases and network traffic once a connection is set up. The standard algorithm is **AES** (Advanced Encryption Standard), chosen by NIST in 2001, with 128- or 256-bit keys. Its main alternative is **ChaCha20**, which is fast on devices without AES hardware support. Both are considered secure; a 128-bit key cannot be found by trying every possibility with any foreseeable technology.

AES on its own encrypts one 16-byte block. To encrypt longer messages it is used in a **mode of operation**, and the choice of mode matters enormously. The simplest mode, **ECB** (electronic codebook), encrypts every block separately with the same key, so identical plaintext blocks give identical ciphertext blocks:

```python
"""Why ECB mode leaks patterns: identical blocks encrypt identically."""
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

key = bytes(range(32))              # a fixed demo key so the output is repeatable
block = b"PAY ROSA 100 GBP"         # exactly 16 bytes, one AES block
plaintext = block * 3

ecb = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
ct = ecb.update(plaintext) + ecb.finalize()
for i in range(0, len(ct), 16):
    print("ECB block", i // 16, ct[i:i + 16].hex())

cbc = Cipher(algorithms.AES(key), modes.CBC(bytes(16))).encryptor()
ct = cbc.update(plaintext) + cbc.finalize()
for i in range(0, len(ct), 16):
    print("CBC block", i // 16, ct[i:i + 16].hex())
```

Output:

```text
ECB block 0 ab8317cc9c6b4340dbc3e335ee8b8a4e
ECB block 1 ab8317cc9c6b4340dbc3e335ee8b8a4e
ECB block 2 ab8317cc9c6b4340dbc3e335ee8b8a4e
CBC block 0 ab8317cc9c6b4340dbc3e335ee8b8a4e
CBC block 1 87658df618b0db0b650892e659cd60f8
CBC block 2 d30ed969a68a464a472d635f8d549476
```

In ECB the repetition shows straight through the encryption. Encrypt a picture in ECB and its outline remains visible; this is the famous “ECB penguin”. CBC mode chains each block to the previous one, so repeats disappear, but notice that its first block equals ECB’s. That is because this demo used an all-zero **initialisation vector (IV)**, the value mixed into the first block. A fixed IV makes the same message encrypt the same way every time, leaking when messages repeat, so real IVs must be random.

The modern answer is **authenticated encryption with associated data (AEAD)**, which encrypts and detects tampering in one step. The standard choices are **AES-GCM** and **ChaCha20-Poly1305**. They take a key, a **nonce** (a number used once) and optional associated data that is authenticated but not encrypted, such as a record ID:

```python
"""Authenticated encryption with AES-256-GCM."""
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag

key = AESGCM.generate_key(bit_length=256)   # 32 random bytes; keep secret
aes = AESGCM(key)

message = b"Transfer 250 GBP to account 12345678"
header = b"invoice-2291"                    # authenticated but not encrypted
nonce = os.urandom(12)                      # must never repeat with the same key

ciphertext = aes.encrypt(nonce, message, header)
print("ciphertext + tag:", len(ciphertext), "bytes for a", len(message), "byte message")
print("decrypted:", aes.decrypt(nonce, ciphertext, header).decode())

# An attacker flips one bit of the ciphertext in transit...
tampered = bytearray(ciphertext)
tampered[10] ^= 0x01
try:
    aes.decrypt(nonce, bytes(tampered), header)
except InvalidTag:
    print("tampered ciphertext rejected")

# ...or changes the header
try:
    aes.decrypt(nonce, ciphertext, b"invoice-2292")
except InvalidTag:
    print("tampered header rejected")
```

Output:

```text
ciphertext + tag: 52 bytes for a 36 byte message
decrypted: Transfer 250 GBP to account 12345678
tampered ciphertext rejected
tampered header rejected
```

The ciphertext is 16 bytes longer than the message: that is the authentication tag. Without authentication, an attacker who cannot read a message can sometimes still change it in useful ways, for instance flipping bits to alter an amount. AEAD makes any change detectable.

GCM has one sharp edge: **never reuse a nonce with the same key**. Doing so lets an attacker recover the XOR of the two plaintexts and forge messages. Random 96-bit nonces are safe for a very large number of messages per key, but systems encrypting billions of messages need counters or key rotation. Misuse-resistant variants such as AES-GCM-SIV exist for cases where nonce uniqueness is hard to guarantee.

## 4.6 Asymmetric cryptography

Symmetric encryption has a chicken-and-egg problem: how do two parties who have never met agree on a secret key over a network someone else is watching? **Asymmetric** (public-key) cryptography, invented in the 1970s, solves it. Each party has a key pair: a **private key** kept secret and a mathematically linked **public key** that can be shared with the world. What one key does, only the other can undo or check.

The main families are **RSA**, based on the difficulty of factoring large numbers (2048-bit keys are the minimum today, 3072 or more for long-term use), and **elliptic-curve cryptography (ECC)**, which gives equivalent security with much smaller keys: a 256-bit curve key is roughly as strong as a 3072-bit RSA key. Widely used curves and schemes include P-256, X25519 for key agreement and Ed25519 for signatures.

Asymmetric cryptography is slow, so it is used for three jobs, and symmetric encryption does the bulk work.

**Key agreement.** Two parties each generate a key pair, exchange public keys, and each combines their own private key with the other’s public key. Both arrive at the same shared secret, which an eavesdropper who saw only the public keys cannot compute. This is the **Diffie-Hellman** idea from 1976, today usually done with elliptic curves:

```python
"""Key agreement with X25519: two parties derive the same secret over an open channel."""
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

alice = X25519PrivateKey.generate()
bob = X25519PrivateKey.generate()

# Each side sends only its PUBLIC key across the network.
alice_shared = alice.exchange(bob.public_key())
bob_shared = bob.exchange(alice.public_key())
print("shared secrets match:", alice_shared == bob_shared)

# Turn the raw shared secret into an encryption key with a key-derivation function.
key = HKDF(algorithm=hashes.SHA256(), length=32, salt=None,
           info=b"demo session key").derive(alice_shared)
print("derived key length:", len(key) * 8, "bits")
```

Output:

```text
shared secrets match: True
derived key length: 256 bits
```

**Digital signatures.** The owner signs data with their private key; anyone can verify the signature with the public key. A valid signature proves the data was signed by the private key’s holder and has not changed since. Signatures protect software updates, code, documents, certificates and many login systems.

```python
"""Digital signatures with Ed25519: sign with the private key, verify with the public key."""
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

private_key = Ed25519PrivateKey.generate()      # the publisher keeps this secret
public_key = private_key.public_key()           # anyone may have this

release = b"bakery-app-2.4.1.zip contents ..."
signature = private_key.sign(release)
print("signature:", len(signature), "bytes")
print("public key:", public_key.public_bytes(
    serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex())

public_key.verify(signature, release)           # raises if invalid
print("genuine release verifies")

try:
    public_key.verify(signature, release + b" plus malware")
except InvalidSignature:
    print("modified release rejected")
```

Output (your key will differ):

```text
signature: 64 bytes
public key: 3a4121a6872cc53e3b359d1773c8ef2db54e0139ec653b669a87e4ed195ed882
genuine release verifies
modified release rejected
```

**Encrypting to someone.** You can encrypt with a recipient’s public key so only their private key decrypts. In practice this is done as **hybrid encryption**: generate a random symmetric key, encrypt the data with it, and encrypt only that small key with the recipient’s public key. Encrypted email (PGP, S/MIME) and many file-encryption tools work this way.

The weakness of public-key cryptography is the question of whose key you have. If an attacker can swap their public key for your bank’s, they can sit in the middle of every conversation. Certificates exist to answer that question.

## 4.7 Randomness

Keys, salts, nonces, session tokens and password-reset links must be unpredictable. Ordinary random-number generators, built for simulations and games, are not:

```python
import random, secrets

random.seed(2026)                        # the random module is predictable...
print("random module:", [random.randint(0, 9) for _ in range(8)])
random.seed(2026)                        # ...the same seed gives the same "random" numbers
print("same seed:    ", [random.randint(0, 9) for _ in range(8)])

print("secrets token:", len(secrets.token_urlsafe(32)), "characters, 256 bits of randomness")
```

Output:

```text
random module: [1, 5, 8, 8, 1, 3, 9, 9]
same seed:     [1, 5, 8, 8, 1, 3, 9, 9]
secrets token: 43 characters, 256 bits of randomness
```

An attacker who can guess or recover the seed, or who sees enough outputs (Python’s `random` can be reconstructed from 624 consecutive 32-bit outputs), can predict every future value. Always use a **cryptographically secure pseudo-random number generator (CSPRNG)**: `secrets` in Python, `crypto.getRandomValues` in JavaScript, `/dev/urandom` or `getrandom()` on Linux.

## 4.8 Certificates and public key infrastructure

A **digital certificate** binds a public key to an identity, such as a domain name, and is signed by a **certificate authority (CA)** that vouches for the binding. The standard format is **X.509**. Your operating system and browser ship with a list of trusted **root CAs**. Roots sign intermediate CAs, which sign the certificates websites use, forming a **chain of trust**. When you connect to a site, your browser checks that:

1. the certificate chains up to a trusted root, with every signature valid;
2. the name you typed appears in the certificate’s **Subject Alternative Name** field;
3. the current date is within the certificate’s validity period;
4. the certificate has not been revoked;
5. the certificate is allowed for this purpose (server authentication).

Any failure produces a browser warning, and that warning means exactly what it says: you may be talking to an impostor. Clicking through it removes the protection TLS exists to provide.

The whole system is called **public key infrastructure (PKI)**. You can see its pieces by building a tiny private one with OpenSSL. This is how organisations issue certificates for internal systems and labs; public websites get theirs from public CAs.

```console
$ openssl req -x509 -newkey ed25519 -nodes -keyout ca.key -out ca.crt -days 3650 -subj "/CN=Bakery Lab Root CA"
$ openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout server.key -out server.csr -subj "/CN=shop.bakery.test"
$ printf "subjectAltName=DNS:shop.bakery.test,DNS:localhost\nextendedKeyUsage=serverAuth\n" > ext.cnf
$ openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -out server.crt -days 90 -extfile ext.cnf
Certificate request self-signature ok
subject=CN = shop.bakery.test
$ openssl x509 -in server.crt -noout -subject -issuer -dates -ext subjectAltName
subject=CN = shop.bakery.test
issuer=CN = Bakery Lab Root CA
notBefore=Dec 23 02:14:43 2026 GMT
notAfter=Mar 23 02:14:43 2027 GMT
X509v3 Subject Alternative Name: 
    DNS:shop.bakery.test, DNS:localhost
$ openssl verify -CAfile ca.crt server.crt
server.crt: OK
```

The first command creates a root CA with a self-signed certificate. The second creates the server’s key pair and a **certificate signing request (CSR)**, which carries the public key and requested name. The third has the CA sign it, adding the names and purpose. The private keys (`ca.key`, `server.key`) never leave the machine that created them; protecting the CA key is the most important job in any PKI, because whoever holds it can issue certificates for anything.

Several developments have made the public web PKI safer. **Let’s Encrypt**, launched in 2015, issues free certificates automatically through the ACME protocol, which removed cost as an excuse for unencrypted sites. **Certificate Transparency** requires public CAs to log every certificate they issue in public, append-only logs, so domain owners can spot certificates issued for their domains without permission. And certificate lifetimes are shrinking so that mistakes and stolen keys expire sooner: under a CA/Browser Forum decision of April 2025, the maximum lifetime for public TLS certificates fell to 200 days from 15 March 2026 and will reach 47 days in March 2029, which makes automated renewal essential ([CA/Browser Forum Ballot SC081v3](https://cabforum.org/2025/04/11/ballot-sc081v3-introduce-schedule-of-reducing-validity-and-data-reuse-periods/)). Revocation, the mechanism for cancelling a certificate early, has always worked poorly on the web, which is one reason short lifetimes are favoured.

## 4.9 TLS: putting it all together

**Transport Layer Security (TLS)** is the protocol behind HTTPS and most other encrypted network traffic. Its current version, **TLS 1.3** (RFC 8446, 2018), combines every building block in this chapter. A simplified handshake:

1. The client sends a hello with the cipher suites it supports and a key-agreement public key (typically X25519).
2. The server replies with its own key-agreement public key. Both sides now compute a shared secret, and everything after this point is encrypted.
3. The server sends its certificate chain and a signature over the handshake, made with the certificate’s private key, proving it owns the certificate.
4. The client validates the certificate chain and name, and checks the signature.
5. Both sides derive symmetric session keys and switch to AEAD encryption (AES-GCM or ChaCha20-Poly1305) for the application data.

Because the key agreement uses fresh, temporary keys for every connection, TLS 1.3 provides **forward secrecy**: if the server’s long-term private key is stolen later, past recorded sessions still cannot be decrypted. TLS 1.3 also removed the weak options that had caused trouble in older versions. TLS 1.0 and 1.1 are deprecated, and SSL, its predecessor, is long dead, though people still say “SSL certificate”.

You can watch a TLS 1.3 handshake on your own machine with the lab certificates from Section 4.8. Start a test server in one terminal:

```console
$ openssl s_server -accept 127.0.0.1:8443 -cert server.crt -key server.key -www -quiet
```

Then connect to it from another:

```console
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief -CAfile ca.crt -verify_hostname localhost
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN = shop.bakery.test
Hash used: SHA256
Signature type: ECDSA
Verification: OK
Verified peername: localhost
Server Temp Key: X25519, 253 bits
DONE
```

Every line maps to a step: TLS 1.3, AES-256-GCM for the data, an ECDSA signature from the server’s P-256 key, a verified chain and name, and a temporary X25519 key for forward secrecy. (The output also included a harmless notice, `Can't use SSL_get_servername`, from the test server; it is omitted here.)

Now see what happens when validation fails. Asking for the wrong name, or connecting without trusting the lab CA:

```console
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief -CAfile ca.crt -verify_hostname wrong.example
depth=0 CN = shop.bakery.test
verify error:num=62:hostname mismatch
CONNECTION ESTABLISHED
...
$ echo | openssl s_client -connect 127.0.0.1:8443 -brief
depth=0 CN = shop.bakery.test
verify error:num=20:unable to get local issuer certificate
...
```

`s_client` is a diagnostic tool, so it reports the error and carries on. A browser, or any correctly written program, stops at this point. A shocking amount of real software does not, because a developer once disabled certificate verification to get past a test error and the setting shipped. Disabling verification turns TLS into encryption with an unknown party, which is exactly what a man-in-the-middle needs.

Two more web mechanisms complete the picture. **HTTP Strict Transport Security (HSTS)** is a response header telling browsers to use only HTTPS for a site for a set period, which defeats attacks that downgrade a first plain-HTTP visit. And modern sites should redirect all HTTP requests to HTTPS.

## 4.10 Encryption at rest and key management

Encryption in transit protects data moving across networks. **Encryption at rest** protects stored data: full-disk encryption (BitLocker on Windows, FileVault on macOS, LUKS on Linux) protects lost or stolen devices; database and storage encryption protect against stolen backups and disks. Encryption at rest does not protect against an attacker who has compromised the running system, because the system decrypts data for anyone it believes is authorised. It protects the media, not the application.

Keys need a full **lifecycle**: secure generation, distribution, storage, use, rotation, revocation and destruction. Large organisations keep master keys in a **hardware security module (HSM)**, a tamper-resistant device that performs cryptographic operations without ever revealing the keys, or in a cloud **key management service (KMS)** built on HSMs. Applications rarely encrypt data directly with a master key. Instead they use **envelope encryption**: each item is encrypted with its own data key, and the data key is encrypted (“wrapped”) with the master key and stored next to the data.

```python
"""Envelope encryption: encrypt data with a data key, encrypt the data key with a master key."""
import os, json, base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

b64 = lambda b: base64.b64encode(b).decode()

# In production the master key lives in a key management service or HSM and never leaves it.
master_key = AESGCM.generate_key(bit_length=256)

def encrypt_backup(data: bytes) -> dict:
    data_key = AESGCM.generate_key(bit_length=256)          # fresh key per backup
    n1, n2 = os.urandom(12), os.urandom(12)
    return {
        "ciphertext": b64(n1 + AESGCM(data_key).encrypt(n1, data, b"backup-v1")),
        "wrapped_key": b64(n2 + AESGCM(master_key).encrypt(n2, data_key, b"key-v1")),
    }

def decrypt_backup(blob: dict) -> bytes:
    wk = base64.b64decode(blob["wrapped_key"])
    data_key = AESGCM(master_key).decrypt(wk[:12], wk[12:], b"key-v1")
    ct = base64.b64decode(blob["ciphertext"])
    return AESGCM(data_key).decrypt(ct[:12], ct[12:], b"backup-v1")

customers = b"name,email\nAda,ada@example.com\nGrace,grace@example.com\n"
blob = encrypt_backup(customers)
print("stored fields:", list(blob))
print("wrapped key is", len(base64.b64decode(blob["wrapped_key"])), "bytes")
print(decrypt_backup(blob).decode(), end="")
```

Output:

```text
stored fields: ['ciphertext', 'wrapped_key']
wrapped key is 60 bytes
name,email
Ada,ada@example.com
Grace,grace@example.com
```

The wrapped key is 60 bytes: a 12-byte nonce, the 32-byte data key and a 16-byte tag. Envelope encryption has three practical benefits. The master key never touches the data, so it can stay inside the HSM. Rotating the master key means rewrapping small data keys rather than re-encrypting terabytes. And access to the master key, which every decryption needs, can be controlled and logged in one place. Cloud storage services do exactly this behind the scenes when you enable encryption with a customer-managed key.

## 4.11 How cryptography fails in practice

The mathematics is rarely the weak point. These mistakes are.

| Mistake | Why it is dangerous | Do this instead |
| --- | --- | --- |
| Treating encoding as encryption | Base64 and hex are reversible by anyone: `cGFzc3dvcmQ9U3VuZmxvd2VyNDI=` decodes instantly to `password=Sunflower42` | Use real encryption with a key |
| Inventing an algorithm or protocol | Amateur designs fall to known attacks | Use standard algorithms through a reputable library |
| Hard-coding keys in source code | Code is copied, shared and pushed to public repositories, where bots harvest secrets within minutes | Keep keys in a secrets manager or KMS; scan repositories for secrets |
| Storing passwords with a fast or unsalted hash | Billions of guesses per second | Argon2id, scrypt, bcrypt or PBKDF2 with strong settings |
| Reusing a nonce with AES-GCM | Breaks confidentiality and integrity | Random 96-bit nonces or counters; rotate keys |
| Using ECB mode or encryption without authentication | Leaks patterns; allows tampering | AEAD: AES-GCM or ChaCha20-Poly1305 |
| Using `random` for tokens or keys | Predictable | A CSPRNG such as Python’s `secrets` |
| Disabling certificate verification | Enables man-in-the-middle attacks | Fix the certificate, or trust a specific internal CA properly |
| Comparing secrets with `==` | Timing side channels | Constant-time comparison |
| Keeping MD5, SHA-1, TLS 1.0 or small RSA keys “for compatibility” | Known practical attacks | Maintain an inventory of cryptography in use and upgrade it |

That last row has a name: **crypto agility**, the ability to swap algorithms without rebuilding systems. It matters now because of quantum computing.

## 4.12 Post-quantum cryptography

A sufficiently large quantum computer running Shor’s algorithm would break RSA and elliptic-curve cryptography, which protect almost all key exchange and signatures today. Nobody has built one that large, and estimates of when someone might vary widely. The concern is urgent anyway because of **harvest now, decrypt later**: an adversary can record encrypted traffic today and decrypt it once a capable machine exists, so data that must stay secret for many years is already at risk. Symmetric algorithms and hashes are much less affected; doubling key sizes (AES-256) is enough.

After an eight-year public competition, NIST published the first three post-quantum standards on 13 August 2024: **FIPS 203 (ML-KEM)** for key establishment, based on the CRYSTALS-Kyber algorithm, and **FIPS 204 (ML-DSA)** and **FIPS 205 (SLH-DSA)** for digital signatures, based on CRYSTALS-Dilithium and SPHINCS+ ([NIST announcement](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards)). Deployment is already under way: major browsers and content-delivery networks negotiate a **hybrid** key exchange combining X25519 with ML-KEM, so a connection is safe if either algorithm holds. For most organisations the practical tasks are to inventory where cryptography is used, prioritise data with long secrecy requirements, and make sure vendors have post-quantum plans.

## Exercises

1. Explain the difference between hashing, encryption and encoding, with one appropriate use of each.
2. A colleague proposes storing passwords as SHA-256 hashes “because SHA-256 is unbroken”. Explain what is wrong with the reasoning and what to use instead.
3. Modify `passwords.py` to use `PasswordHasher(time_cost=6, memory_cost=131072)`. Measure the time per hash and explain the trade-off for a website with many logins per second.
4. A shop receives a webhook claiming an order is paid. Describe exactly what the shop must check, using HMAC, before shipping the goods, and why the comparison must be constant-time.
5. Using the `AESGCM` example, show by experiment that decrypting with a different key raises `InvalidTag`. Then explain why reusing a nonce is dangerous even though decryption still works.
6. Alice wants to send Bob a large file that only Bob can read, and Bob wants to be sure it came from Alice. Using the building blocks in Section 4.6, describe the steps and which keys are used at each.
7. Build the lab PKI from Section 4.8 yourself, then issue a second server certificate for `api.bakery.test` valid for 30 days. Confirm `openssl verify` accepts it, and show that a certificate signed by a different CA you create is rejected.
8. List the five checks a browser makes on a certificate, and for each describe an attack it prevents.
9. Why does TLS 1.3 provide forward secrecy, and why does that matter if a server’s private key is stolen?
10. A company stores 15-year medical records encrypted with RSA-2048 key exchange in transit. Explain the harvest-now-decrypt-later concern and recommend two actions.

## Key takeaways

- Hashes fingerprint data; MACs and signatures prove origin; encryption hides content. Know which one a problem needs.
- Store passwords only with salted, slow, memory-hard functions such as Argon2id.
- Use authenticated encryption (AES-GCM, ChaCha20-Poly1305), never ECB, and never reuse a nonce.
- Public-key cryptography solves key distribution and enables signatures; certificates and PKI tie public keys to identities.
- TLS 1.3 combines key agreement, certificates, signatures and AEAD, with forward secrecy. Never disable certificate verification.
- Most cryptographic failures are misuse: home-made schemes, hard-coded keys, weak randomness and outdated algorithms.
- Quantum computing threatens today’s public-key algorithms; NIST’s post-quantum standards are being deployed now, often in hybrid form.
