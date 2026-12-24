# Chapter 10: Authentication and session flaws


Authentication proves who a user is; session management remembers it across requests. Flaws in either let an attacker become someone else without needing their password. Authentication Failures is A07 in the OWASP Top 10:2025. This chapter covers logins, password resets, multi-factor authentication, session cookies and JSON Web Tokens.

## 10.1 Logins: enumeration, guessing and stuffing

**Username enumeration** happens when the application reveals whether an account exists: different messages ("no such user" versus "wrong password"), different status codes, different response lengths or response times, or a registration form that says "email already taken". Enumeration turns guessing into a targeted attack. Use the same message, status and timing for every failure, and accept that registration flows may need a softer approach, such as emailing the address instead of answering on screen.

**Brute force and credential stuffing.** Attackers guess common passwords, or replay username and password pairs leaked from other sites, because people reuse passwords. Defences work in layers: rate limiting per account and per source, progressive delays, CAPTCHAs after repeated failures, blocking known-breached passwords at registration, and above all multi-factor authentication. NIST's digital identity guidelines require checking new passwords against a blocklist of common and compromised values, forbid composition rules such as mandatory symbols, and favour length: at least 15 characters for a password used on its own ([NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html)).

When you test rate limiting, keep it gentle and use your own account. A few dozen requests show whether a limit exists; thousands of requests against a real service risk locking out real users and breaching program rules.

**Password storage** is not directly testable from outside, but leaked hashes show up in other findings, such as the UNION attack in Chapter 6. Passwords should be stored with a slow, salted algorithm designed for the purpose: Argon2id, scrypt or bcrypt ([OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)). The fast SHA-256 hashes in the Chapter 6 lab are a deliberate shortcut, not a model.

## 10.2 Password reset flows

Password reset is a second login form that often gets less scrutiny than the first. Common flaws:

- **Predictable tokens**, built from the username, a timestamp or a weak random generator.
- **Tokens that never expire** or can be used more than once.
- **Host header poisoning.** The reset email's link is built from the request's `Host` header. An attacker requests a reset for the victim with `Host: attacker.example`, and the victim receives a genuine email whose link sends the token to the attacker's server when clicked.
- **Token leakage** through the `Referer` header when the reset page loads third-party resources, or through logs and analytics.
- **Account matching mistakes**, such as resetting the account for `victim@shop.example` when the request also contains a second email parameter.

## 10.3 Multi-factor authentication

Multi-factor authentication (MFA) is the strongest defence against stolen passwords, but implementations can still fail: the second step is skippable because the session is already marked as logged in after the password; one-time codes can be guessed because attempts are unlimited; the code check happens in front-end JavaScript; or the response to a wrong code can be edited from `"success": false` to `true` in Burp. Phishing-resistant methods such as passkeys (WebAuthn) are stronger than codes sent by text message.

## 10.4 Sessions

A session identifier is as good as a password while it lives. Check that:

- Session IDs are long and random. Burp Sequencer can test a sample.
- The application issues a **new** session ID at login. If it keeps the pre-login one, an attacker who planted a known ID in the victim's browser shares the victim's session afterwards. This is session fixation.
- Logout and password change invalidate the session on the server, not just in the browser.
- Sessions time out after inactivity and have an absolute maximum lifetime.
- Cookies carry `HttpOnly`, `Secure` and an appropriate `SameSite` value (Section 2.4).

## 10.5 JSON Web Tokens

A JSON Web Token (JWT) has three Base64url parts separated by dots: a header (`{"alg": "HS256", "typ": "JWT"}`), a payload of claims (`{"sub": "alice", "role": "user", "exp": 1798000000}`) and a signature ([RFC 7519](https://www.rfc-editor.org/rfc/rfc7519)). Anyone can read the payload; the signature is what stops anyone changing it. Every classic JWT attack is a way to make the server accept a payload the attacker changed:

1. **No verification at all.** The server decodes the token but never checks the signature. Change `role` to `admin` and it is accepted.
2. **`alg: none`.** The attacker sets the algorithm to `none` and drops the signature. Libraries that honour the token's own header accept it.
3. **Weak HMAC keys.** HS256 tokens signed with a guessable secret can be cracked offline: the attacker has a valid token and tries candidate keys until one reproduces the signature. Tools such as hashcat do this at billions of guesses per second.
4. **Algorithm confusion.** A server expecting RS256 (an RSA public and private key pair) is sent an HS256 token signed using the server's public key as the HMAC secret. Libraries that let the token choose the algorithm verify it with the public key and accept it.
5. **Header injection.** The `kid`, `jku` and `jwk` header parameters tell the server where to find the verification key. If the server trusts them, the attacker supplies their own key.

RFC 8725, the JWT best current practices, says to verify every token, pin the expected algorithms, and use strong keys ([RFC 8725](https://www.rfc-editor.org/rfc/rfc8725)).

## 10.6 Lab: forged tokens, a cracked key and a poisoned reset link

The Chapter 10 lab issues a JWT in a cookie at login and offers a password reset. The vulnerable version gets almost everything in this chapter wrong.

```python
"""Chapter 10 lab: JSON Web Token mistakes, weak reset tokens and brute force."""
import hashlib
import hmac
import secrets
import time

import jwt
from flask import Flask, abort, jsonify, make_response, request

WEAK_KEY = "secret1"                      # VULNERABLE: guessable signing key
STRONG_KEY = secrets.token_bytes(32)       # FIX: 256 random bits, kept out of the code
PASSWORDS = {"alice": "correct horse battery staple"}
CANONICAL_ORIGIN = "https://shop.example"  # FIX: links are built from config, not headers
MAX_FAILURES = 5


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    key = STRONG_KEY if secure else WEAK_KEY
    failures: dict[str, int] = {}
    reset_tokens: dict[str, tuple[str, float]] = {}  # token hash -> (user, expiry)
    app.config["outbox"] = []                         # emails the lab would send

    @app.post("/login")
    def login():
        user = request.form.get("username", "")
        password = request.form.get("password", "")
        if secure and failures.get(user, 0) >= MAX_FAILURES:
            # FIX: throttle per account (real systems also throttle per IP and
            # add delays or CAPTCHAs rather than locking the owner out for good).
            return jsonify(error="too many attempts, try later"), 429
        expected = PASSWORDS.get(user)
        if expected is None or not hmac.compare_digest(expected, password):
            failures[user] = failures.get(user, 0) + 1
            return jsonify(error="invalid username or password"), 401
        failures.pop(user, None)
        token = jwt.encode({"sub": user, "role": "user", "exp": int(time.time()) + 900},
                           key, algorithm="HS256")
        resp = make_response(jsonify(ok=True))
        if secure:
            resp.set_cookie("session", token, httponly=True, secure=True, samesite="Lax")
        else:
            resp.set_cookie("session", token)  # VULNERABLE: readable by scripts, sent over HTTP
        return resp

    @app.get("/api/whoami")
    def whoami():
        token = request.cookies.get("session", "")
        try:
            if secure:
                # FIX: verify the signature with one pinned algorithm.
                claims = jwt.decode(token, key, algorithms=["HS256"])
            else:
                # VULNERABLE: decodes without checking the signature at all.
                claims = jwt.decode(token, options={"verify_signature": False})
        except jwt.PyJWTError:
            abort(401)
        return jsonify(user=claims["sub"], role=claims["role"])

    @app.post("/forgot")
    def forgot():
        user = request.form.get("username", "")
        if user not in PASSWORDS:
            return jsonify(ok=True)  # same answer either way: no account enumeration
        if secure:
            token = secrets.token_urlsafe(32)
            digest = hashlib.sha256(token.encode()).hexdigest()
            reset_tokens[digest] = (user, time.time() + 900)  # store a hash, expire in 15 min
            origin = CANONICAL_ORIGIN
        else:
            # VULNERABLE: predictable token, never expires, and the link uses the
            # attacker-controllable Host header.
            token = hashlib.md5(f"{user}{int(time.time())}".encode()).hexdigest()
            reset_tokens[token] = (user, float("inf"))
            origin = "https://" + request.host
        app.config["outbox"].append(f"To {user}: reset at {origin}/reset?token={token}")
        return jsonify(ok=True)

    @app.post("/reset")
    def reset():
        token = request.form.get("token", "")
        lookup = hashlib.sha256(token.encode()).hexdigest() if secure else token
        entry = reset_tokens.pop(lookup, None)  # single use
        if entry is None or entry[1] < time.time():
            return jsonify(error="invalid or expired token"), 400
        PASSWORDS[entry[0]] = request.form["new_password"]
        return jsonify(ok=True)

    return app
```

```python
import hashlib
import time

import jwt
import pytest

from labs import auth
from labs.auth import create_app


@pytest.fixture(autouse=True)
def reset_passwords():
    saved = dict(auth.PASSWORDS)
    yield
    auth.PASSWORDS.clear()
    auth.PASSWORDS.update(saved)


def login(client, password="correct horse battery staple"):
    return client.post("/login", data={"username": "alice", "password": password})


def forged_token(key="anything", alg="HS256"):
    return jwt.encode({"sub": "alice", "role": "admin", "exp": int(time.time()) + 60}, key, algorithm=alg)


def test_unverified_jwt_accepts_a_forged_admin_token():
    vulnerable = create_app(secure=False).test_client()
    vulnerable.set_cookie("session", forged_token(key="attacker-chosen-key-123456789012"))
    assert vulnerable.get("/api/whoami").get_json()["role"] == "admin"

    fixed = create_app(secure=True).test_client()
    fixed.set_cookie("session", forged_token(key="attacker-chosen-key-123456789012"))
    assert fixed.get("/api/whoami").status_code == 401


def test_alg_none_token_is_rejected_by_the_fix():
    none_token = jwt.encode({"sub": "alice", "role": "admin"}, None, algorithm="none")
    vulnerable = create_app(secure=False).test_client()
    vulnerable.set_cookie("session", none_token)
    assert vulnerable.get("/api/whoami").get_json()["role"] == "admin"

    fixed = create_app(secure=True).test_client()
    fixed.set_cookie("session", none_token)
    assert fixed.get("/api/whoami").status_code == 401


def crack_hs256(token, wordlist):
    """Offline dictionary attack on an HS256 key: try each word as the key."""
    for word in wordlist:
        try:
            jwt.decode(token, word, algorithms=["HS256"])
            return word
        except jwt.InvalidSignatureError:
            continue
    return None


def test_weak_signing_key_falls_to_a_dictionary():
    vulnerable = create_app(secure=False).test_client()
    login(vulnerable)
    token = vulnerable.get_cookie("session").value
    assert crack_hs256(token, ["password", "123456", "secret", "secret1"]) == "secret1"

    fixed = create_app(secure=True).test_client()
    login(fixed)
    assert crack_hs256(fixed.get_cookie("session").value, ["password", "secret", "secret1"]) is None


def test_cookie_flags():
    fixed = create_app(secure=True).test_client()
    header = login(fixed).headers["Set-Cookie"]
    assert "HttpOnly" in header and "Secure" in header and "SameSite=Lax" in header
    vulnerable = create_app(secure=False).test_client()
    assert "HttpOnly" not in login(vulnerable).headers["Set-Cookie"]


def test_brute_force_is_throttled_only_in_the_fix():
    vulnerable = create_app(secure=False).test_client()
    codes = [login(vulnerable, f"guess{i}").status_code for i in range(20)]
    assert set(codes) == {401}
    assert login(vulnerable).status_code == 200  # guess 21 still allowed

    fixed = create_app(secure=True).test_client()
    codes = [login(fixed, f"guess{i}").status_code for i in range(6)]
    assert codes[:5] == [401] * 5 and codes[5] == 429


def test_host_header_poisoning_sends_the_reset_link_to_the_attacker():
    vulnerable = create_app(secure=False)
    vulnerable.test_client().post("/forgot", data={"username": "alice"},
                                  headers={"Host": "attacker.example"})
    assert "https://attacker.example/reset?token=" in vulnerable.config["outbox"][0]

    fixed = create_app(secure=True)
    fixed.test_client().post("/forgot", data={"username": "alice"},
                             headers={"Host": "attacker.example"})
    assert fixed.config["outbox"][0].startswith("To alice: reset at https://shop.example/reset?token=")


def test_predictable_reset_token_can_be_computed():
    app = create_app(secure=False)
    client = app.test_client()
    started = int(time.time())
    client.post("/forgot", data={"username": "alice"})
    # The attacker never sees the email but tries every second around the request.
    for t in range(started - 2, started + 3):
        guess = hashlib.md5(f"alice{t}".encode()).hexdigest()
        resp = client.post("/reset", data={"token": guess, "new_password": "pwned"})
        if resp.status_code == 200:
            break
    assert auth.PASSWORDS["alice"] == "pwned"


def test_secure_reset_tokens_are_single_use():
    app = create_app(secure=True)
    client = app.test_client()
    client.post("/forgot", data={"username": "alice"})
    token = app.config["outbox"][0].split("token=")[1]
    assert client.post("/reset", data={"token": token, "new_password": "new-pass-1"}).status_code == 200
    assert client.post("/reset", data={"token": token, "new_password": "again"}).status_code == 400
```

Reading the tests in order:

1. **Unverified token.** The vulnerable `/api/whoami` decodes with `verify_signature` turned off, so a token signed with any key, here one the attacker chose, is accepted with `role: admin`.
2. **`alg: none`.** An unsigned token works against the vulnerable version for the same reason. The fixed version passes `algorithms=["HS256"]`, so the token cannot pick its own algorithm.
3. **Weak key.** `crack_hs256` tries each word in a tiny list as the HMAC key until one verifies. `secret1` falls on the fourth guess. PyJWT itself emits an `InsecureKeyLengthWarning` when you use a key that short, a hint worth listening to. The fixed version's 32 random bytes cannot be guessed.
4. **Cookie flags.** The fixed cookie is `HttpOnly`, `Secure` and `SameSite=Lax`.
5. **Brute force.** The vulnerable login lets an attacker guess forever; the fixed one answers `429 Too Many Requests` after five failures for that account.
6. **Host header poisoning.** The vulnerable reset link uses the request's `Host`, so the victim's email points to `attacker.example`. The fixed version builds links from a configured origin.
7. **Predictable reset token.** The vulnerable token is `md5(username + unix time)`. An attacker who requests a reset for Alice can compute the token by trying the few seconds around the request, then set Alice's password without ever seeing her email.
8. **Single use.** The fixed token works once, expires after 15 minutes, and is stored only as a hash, so a database leak does not expose live tokens.

## 10.7 Practice targets

- **Juice Shop:** includes challenges for logging in with a weak admin password, abusing the password reset security questions, and forging JWTs, both unsigned and signed with a weak or misused key. Look at the token in your browser's local storage after login.
- **DVWA:** the Brute Force page (see Section 4.4) and the Weak Session IDs page, which generates session values you can predict at each level before Impossible.
- **Web Security Academy:** the authentication topic (username enumeration, broken brute-force protection, 2FA logic flaws, password reset poisoning) and the JWT topic, which needs the JWT Editor extension ([authentication labs](https://portswigger.net/web-security/authentication), [JWT labs](https://portswigger.net/web-security/jwt)).

## 10.8 The fixes in summary

- Generic login and reset messages, rate limits per account and source, breached-password checks, and MFA.
- Slow, salted password hashing with Argon2id, scrypt or bcrypt.
- Reset tokens from a cryptographically secure generator (`secrets` in Python), single use, short-lived, stored hashed, and sent in links built from configuration.
- New session ID at login, server-side invalidation at logout, inactivity and absolute timeouts, and correct cookie flags.
- For JWTs: always verify, pin algorithms, use long random keys or asymmetric keys, never trust key-location headers from the token, keep expiry short, and consider whether a plain server-side session would be simpler. The OWASP Authentication and Session Management cheat sheets cover the rest ([OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)).

## 10.9 Exercises

1. Decode the JWT the lab issues (copy it from the cookie and paste it into Burp's Decoder or a JWT editor). Which claims does it contain, and which would an attacker most want to change?
2. The lab's login compares passwords with `hmac.compare_digest` rather than `==`. What timing problem does that avoid?
3. Write a test showing that the fixed lab rejects a token signed with the correct key but with the `exp` claim in the past.
4. Describe, step by step, how an attacker would use the host header poisoning flaw against a real user, and why the victim might click the link.
5. Explain algorithm confusion to a developer in three sentences, and name the one line of code that prevents it in PyJWT.
