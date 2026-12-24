# Chapter 14: Misconfiguration, components, cryptography and integrity


The earlier chapters covered flaws with a clear payload. This chapter gathers the remaining OWASP Top 10:2025 categories, which are more about how an application is built, configured and run: Security Misconfiguration (A02), Software Supply Chain Failures (A03), Cryptographic Failures (A04), Insecure Design (A06), Software or Data Integrity Failures (A08), Security Logging and Alerting Failures (A09) and Mishandling of Exceptional Conditions (A10). Testers find these by looking carefully at what the application reveals, rather than by injecting.

## 14.1 Security misconfiguration (A02)

Misconfiguration rose to second place in the 2025 list. Typical findings:

- **Debug features in production.** Stack traces with file paths and library versions; framework debug pages; Flask or Django debug mode, whose interactive debugger can run code.
- **Default credentials** on admin panels, databases and dashboards.
- **Exposed files.** `/.git/` folders that let anyone reconstruct the source code, backup files like `config.php.bak`, `.env` files with secrets, directory listings.
- **Open cloud storage.** Buckets or containers readable, or worse writable, by anyone.
- **Missing security headers.** `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff` and frame protection (Chapters 8 and 11).
- **Unneeded features.** Sample apps, status pages such as `/server-status`, verbose `OPTIONS` responses, and HTTP methods the app does not use.

When reporting misconfiguration, show impact. "The `Server` header reveals nginx" is rarely worth a report on its own; "`/.git/` is exposed and I recovered the database password from the source" is critical. Most programs list low-impact items, such as missing headers without a demonstrated exploit, as out of scope or informational.

## 14.2 Software supply chain failures (A03)

Applications are mostly other people's code: frameworks, libraries, front-end packages and container images. A03 broadens the 2021 category Vulnerable and Outdated Components to cover the whole supply chain, including compromised packages and build systems.

As a tester you will mostly see the old-fashioned version: a component with a public vulnerability. Clues to versions come from headers, JavaScript file names (`jquery-1.8.3.min.js`), error pages and default files. A known CVE in a detected version is a lead, not a finding: show that the vulnerable function is reachable and exploitable in this application. Programs receive many reports that only list versions, and most of them close those reports as informational.

For developers, the fixes are a software bill of materials (SBOM), dependency scanning in continuous integration (Dependabot, `npm audit`, `pip-audit`, OWASP Dependency-Check), pinned and verified dependencies, and a habit of applying updates quickly.

## 14.3 Cryptographic failures (A04)

- Sensitive data sent over plain HTTP, or HTTPS without `Strict-Transport-Security`, which leaves the first request open to downgrade.
- Passwords hashed with fast algorithms (Chapter 10) or encrypted reversibly.
- Secrets in front-end code: API keys, signing keys or credentials in JavaScript bundles and mobile apps.
- Predictable "random" values, such as tokens from `Math.random()` or Python's `random` module instead of a cryptographically secure generator.
- Home-made crypto, ECB mode (which leaks patterns), and unauthenticated encryption that lets attackers flip bits in ciphertext.

The fix is to use well-reviewed libraries with safe defaults, TLS everywhere, and a secure random generator for anything security-relevant.

## 14.4 Insecure design (A06)

Some flaws are not bugs in code but missing controls in the design: a password reset that relies on security questions anyone can research, a referral scheme with no limit on self-referral, a checkout that trusts the price sent by the browser. No amount of careful coding fixes a design that never considered abuse. Threat modelling during design, asking "how would someone misuse this?", is the defence. Chapter 15 covers the business logic flaws that insecure design produces.

## 14.5 Software or data integrity failures (A08)

This category covers code and data that the application trusts without checking where it came from: unsigned software updates, CI/CD pipelines anyone can modify, scripts loaded from a CDN without integrity checks, and **insecure deserialization**. Serialization formats such as Python's `pickle`, Java's native serialization, PHP's `unserialize` and .NET's `BinaryFormatter` can reconstruct arbitrary objects. Given attacker-controlled input, they let an attacker tamper with object fields and often run code, because reconstructing certain objects calls methods along the way. Look for Base64 blobs in cookies and parameters that decode to serialized objects: Java's start with `rO0` in Base64, PHP's look like `O:4:"User":2:{...}`, and Python pickles often start with `gA` in Base64 (the `\x80` protocol marker).

## 14.6 Logging and alerting failures (A09)

Testers cannot usually see logs, but the absence of logging and alerting is why breaches go unnoticed for months. Applications should log authentication events, access control failures, input validation failures and high-value transactions, with enough context to investigate, and should alert someone when patterns look like an attack. Logs must not contain passwords, tokens or full card numbers, and user input written to logs must be encoded so attackers cannot forge log lines with injected newlines.

## 14.7 Mishandling of exceptional conditions (A10)

New in 2025, this category covers what happens when things go wrong: errors that leak internal details, and logic that **fails open**, granting access or approving an action when a check throws an exception instead of returning an answer. Testers provoke exceptional conditions by sending missing fields, wrong types, huge values, malformed JSON and unexpected encodings, then watching for stack traces, inconsistent states and decisions that should have been refused.

## 14.8 Lab: a pickled cookie and a check that fails open

The Chapter 14 lab stores user preferences in a cookie, first as a pickled Python object and then as signed JSON, and approves orders using a risk check that can throw an exception.

```python
"""Chapter 14 lab: untrusted deserialization, tampered cookies and failing open."""
import base64
import json
import pickle

from flask import Flask, abort, jsonify, make_response, request
from itsdangerous import BadSignature, URLSafeSerializer

SECRET = "lab-signing-key-change-me-in-real-apps-0123456789"


class Prefs:
    def __init__(self, theme="light", is_admin=False):
        self.theme = theme
        self.is_admin = is_admin


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    signer = URLSafeSerializer(SECRET, salt="prefs")
    audit_log: list[str] = []
    app.config["audit_log"] = audit_log

    @app.get("/prefs/save")
    def save():
        resp = make_response(jsonify(ok=True))
        if secure:
            # FIX: plain JSON data, signed so any change is detected.
            resp.set_cookie("prefs", signer.dumps({"theme": "dark"}))
        else:
            # VULNERABLE: a pickled object the client can replace.
            resp.set_cookie("prefs", base64.b64encode(pickle.dumps(Prefs("dark"))).decode())
        return resp

    @app.get("/prefs")
    def load():
        raw = request.cookies.get("prefs", "")
        if secure:
            try:
                data = signer.loads(raw)
            except BadSignature:
                audit_log.append("tampered prefs cookie rejected")
                abort(400)
            return jsonify(theme=data["theme"], is_admin=False)
        # VULNERABLE: pickle.loads on client data. Besides tampering with fields,
        # a crafted pickle can make the server call any function it likes.
        prefs = pickle.loads(base64.b64decode(raw))
        return jsonify(theme=prefs.theme, is_admin=prefs.is_admin)

    def risk_score(order: dict) -> int:
        # Stands in for a call to a fraud service that sometimes fails.
        if order.get("country") is None:
            raise KeyError("country")
        return 90 if order["total"] > 1000 else 10

    @app.post("/orders/approve")
    def approve():
        order = request.get_json(force=True)
        try:
            approved = risk_score(order) < 50
        except Exception as exc:
            if secure:
                # FIX: fail closed, log the event, show the user nothing internal.
                audit_log.append(f"risk check failed: {type(exc).__name__}")
                return jsonify(approved=False, error="could not verify order"), 503
            # VULNERABLE: fail open, and leak internals in the error.
            return jsonify(approved=True, debug=repr(exc))
        return jsonify(approved=approved)

    return app
```

```python
import base64
import pickle

from labs.integrity import Prefs, create_app


def test_pickled_cookie_can_be_tampered_with():
    vulnerable = create_app(secure=False).test_client()
    forged = base64.b64encode(pickle.dumps(Prefs("dark", is_admin=True))).decode()
    vulnerable.set_cookie("prefs", forged)
    assert vulnerable.get("/prefs").get_json()["is_admin"] is True


class CallsAFunction:
    """Shows why pickle is dangerous: unpickling calls whatever __reduce__ names.
    Here it is the harmless built-in `sorted`; an attacker would name something worse."""
    def __reduce__(self):
        return (sorted, ("cba",))


def test_unpickling_calls_attacker_chosen_functions():
    assert pickle.loads(pickle.dumps(CallsAFunction())) == ["a", "b", "c"]


def test_signed_json_cookie_rejects_changes():
    app = create_app(secure=True)
    client = app.test_client()
    client.get("/prefs/save")
    assert client.get("/prefs").get_json() == {"theme": "dark", "is_admin": False}
    good = client.get_cookie("prefs").value
    client.set_cookie("prefs", good[:-2] + ("AA" if not good.endswith("AA") else "BB"))
    assert client.get("/prefs").status_code == 400
    assert app.config["audit_log"] == ["tampered prefs cookie rejected"]


def test_fail_open_approves_a_broken_order():
    order = {"total": 5000}  # missing country makes the risk check throw
    vulnerable = create_app(secure=False).test_client()
    resp = vulnerable.post("/orders/approve", json=order).get_json()
    assert resp["approved"] is True and "KeyError" in resp["debug"]

    app = create_app(secure=True)
    resp = app.test_client().post("/orders/approve", json=order)
    assert resp.status_code == 503 and resp.get_json()["approved"] is False
    assert "debug" not in resp.get_json()
    assert app.config["audit_log"] == ["risk check failed: KeyError"]
    assert app.test_client().post("/orders/approve",
                                  json={"total": 50, "country": "GB"}).get_json()["approved"] is True
```

1. **Tampering with a pickled cookie.** The attacker pickles their own `Prefs` object with `is_admin=True`, Base64-encodes it, and the vulnerable server believes it.
2. **Why pickle means code execution.** `CallsAFunction` shows the mechanism with a harmless built-in: unpickling calls whatever function the object's `__reduce__` method names, with arguments the attacker chooses. A real attacker names a function that runs a command, which is why Python's documentation warns never to unpickle untrusted data ([Python pickle documentation](https://docs.python.org/3/library/pickle.html)). The lab deliberately goes no further than that demonstration.
3. **Signed JSON.** The fixed version stores plain JSON signed with `itsdangerous`, the library Flask itself uses for session cookies. Changing one character breaks the signature, the request is refused, and the event is logged.
4. **Failing open.** An order without a country makes the risk check throw `KeyError`. The vulnerable handler catches the exception and approves the order anyway, then leaks the exception in a `debug` field. The fixed handler fails closed with a `503`, records the failure in its audit log, and shows the user nothing internal.

## 14.9 Practice targets

- **Juice Shop:** challenges include finding a confidential document and a developer backup on an exposed file listing, provoking an error that reveals the stack, accessing an exposed metrics endpoint, and identifying a vulnerable library from the application's own files.
- **DVWA:** the PHP info page and the Setup page reveal configuration details, and the Cryptography module (in recent versions) covers weak encoding and encryption.
- **Web Security Academy:** the information disclosure topic and the insecure deserialization topic, which covers serialized object tampering in PHP, Java and Ruby ([information disclosure labs](https://portswigger.net/web-security/information-disclosure), [deserialization labs](https://portswigger.net/web-security/deserialization)).

## 14.10 Exercises

1. Write a checklist of ten misconfiguration checks you would run against a new web application in your lab, and the tool or request for each.
2. Decode the Base64 value in the vulnerable lab's `prefs` cookie after calling `/prefs/save`. What in the decoded bytes tells you it is a Python pickle?
3. Rewrite the fixed `approve` handler so that it also rejects orders where `total` is not a positive number, before calling the risk check.
4. Why is "the app uses jQuery 1.8.3" not, on its own, a valid bug bounty report? What would make it one?
5. List four events a shop application should log for security, and one piece of data it must never log.
