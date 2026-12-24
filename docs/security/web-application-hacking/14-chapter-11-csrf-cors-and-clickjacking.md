# Chapter 11: CSRF, CORS and clickjacking


Browsers attach cookies automatically, load content from many origins, and let pages frame other pages. Three families of flaws abuse that helpfulness to make a victim's browser act for an attacker: cross-site request forgery (CSRF), misconfigured cross-origin resource sharing (CORS), and clickjacking. All three need the victim to visit a page the attacker controls, and all three have clear, mostly header-based fixes.

## 11.1 Cross-site request forgery

In CSRF, a page on the attacker's site makes the victim's browser send a request to a site where the victim is logged in. The browser attaches the victim's session cookie, so the target sees an authenticated request and acts on it. The attacker cannot read the response; they only need the action to happen, such as changing the account's email address, which then lets them reset the password.

Three conditions make a request forgeable: the action matters, the session rides on cookies the browser sends automatically, and every parameter is predictable. A classic proof of concept is a self-submitting form:

```html
<!-- not run: proof-of-concept page for your own lab only -->
<html>
  <body>
    <form action="http://127.0.0.1:5000/account/email" method="POST">
      <input type="hidden" name="email" value="attacker@evil.example">
    </form>
    <script>document.forms[0].submit();</script>
  </body>
</html>
```

## 11.2 How SameSite changed CSRF

The `SameSite` cookie attribute controls whether the browser sends a cookie on requests that start from another site. With `SameSite=Strict` it never does; with `Lax` it does only for top-level navigations using safe methods such as `GET`; with `None` (which requires `Secure`) it always does. Chrome began treating cookies with no `SameSite` attribute as `Lax` in 2020, which blocked the form above for many sites overnight ([Chromium](https://www.chromium.org/updates/same-site/)). Chrome kept one temporary exception: a cookie with no `SameSite` attribute that is less than two minutes old is still sent on top-level cross-site `POST` requests.

CSRF is not dead, though. Look for:

- Cookies explicitly set with `SameSite=None`, common where sites embed each other or use third-party sign-in.
- State-changing `GET` requests, which `Lax` still allows from a link.
- Browsers or embedded web views that do not apply the `Lax` default.
- Same-site attacks: `SameSite` treats all subdomains of a registrable domain as the same site, so an XSS flaw on `blog.shop.example` can forge requests to `shop.example`.
- Broken token checks: a token validated only when present (delete the parameter), a token not tied to the user's session (use your own), or a check only on `POST` (switch to `GET`).

## 11.3 CORS misconfiguration

The same-origin policy stops scripts reading other origins' responses. CORS lets a server relax that by answering with headers such as `Access-Control-Allow-Origin: https://partner.example` and, if cookies should be included, `Access-Control-Allow-Credentials: true` ([MDN: CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)). If a server answers with the attacker's origin and allows credentials, a script on the attacker's page can read the victim's private data:

```javascript
// not run: proof-of-concept script for your own lab only
fetch("http://127.0.0.1:5000/api/account", { credentials: "include" })
  .then((r) => r.json())
  .then((data) => console.log("read from the victim's session:", data));
```

Test by sending requests with an `Origin` header in Repeater and reading the response headers. Common mistakes:

- **Reflecting any origin.** The server copies the request's `Origin` into `Access-Control-Allow-Origin`.
- **Trusting `null`.** Sandboxed iframes and some redirects send `Origin: null`, which an attacker can produce at will.
- **Broken matching.** A check that the origin *ends with* `shop.example` accepts `evilshop.example`; one that it *starts with* `https://shop.example` accepts `https://shop.example.evil.example`.
- **Trusting every subdomain**, so any XSS on any subdomain can read the API.

A wildcard `Access-Control-Allow-Origin: *` cannot be combined with credentials; browsers refuse. That is why vulnerable servers reflect the origin instead.

## 11.4 Clickjacking

Clickjacking frames the target site invisibly inside the attacker's page and positions a button the victim is tricked into clicking, such as "Delete account" hidden under "Claim your prize". It works when the target lets other origins frame it. The fix is a response header that forbids framing: `Content-Security-Policy: frame-ancestors 'none'` (or `'self'`), with `X-Frame-Options: DENY` for older browsers.

## 11.5 Lab: forged email change, leaky CORS and framing

The Chapter 11 lab has a session login, an email-change form, and a JSON endpoint that returns account data, including an API key.

```python
"""Chapter 11 lab: cross-site request forgery, CORS misconfiguration, clickjacking."""
import hmac
import secrets

from flask import Flask, abort, jsonify, make_response, request, session

TRUSTED_ORIGINS = {"https://shop.example", "https://admin.shop.example"}


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    app.secret_key = secrets.token_bytes(32)
    app.config.update(SESSION_COOKIE_SAMESITE="Lax" if secure else None,
                      SESSION_COOKIE_HTTPONLY=True)
    emails = {"alice": "alice@shop.example"}

    @app.post("/login")
    def login():
        session["user"] = request.form["username"]
        session["csrf"] = secrets.token_urlsafe(32)
        return jsonify(csrf=session["csrf"])

    @app.post("/account/email")
    def change_email():
        if "user" not in session:
            abort(401)
        if secure:
            # FIX: a per-session secret token that a cross-site page cannot read.
            sent = request.form.get("csrf", "")
            if not hmac.compare_digest(sent, session.get("csrf", "")):
                abort(403)
        emails[session["user"]] = request.form["email"]
        return jsonify(email=emails[session["user"]])

    @app.get("/api/account")
    def account():
        if "user" not in session:
            abort(401)
        resp = make_response(jsonify(user=session["user"], email=emails[session["user"]],
                                     api_key="lab-api-key-1234"))
        origin = request.headers.get("Origin")
        if origin:
            if not secure:
                # VULNERABLE: reflects any origin and allows credentials.
                resp.headers["Access-Control-Allow-Origin"] = origin
                resp.headers["Access-Control-Allow-Credentials"] = "true"
            elif origin in TRUSTED_ORIGINS:
                # FIX: an exact-match allowlist of trusted origins.
                resp.headers["Access-Control-Allow-Origin"] = origin
                resp.headers["Access-Control-Allow-Credentials"] = "true"
        resp.headers["Vary"] = "Origin"  # the answer depends on Origin, so say so on every response
        return resp

    @app.after_request
    def frame_protection(resp):
        if secure:
            # FIX for clickjacking: forbid other sites from framing our pages.
            resp.headers["Content-Security-Policy"] = "frame-ancestors 'none'"
            resp.headers["X-Frame-Options"] = "DENY"
        return resp

    return app
```

```python
from labs.csrf_cors import create_app


def logged_in(secure):
    client = create_app(secure).test_client()
    token = client.post("/login", data={"username": "alice"}).get_json()["csrf"]
    return client, token


def test_csrf_changes_email_without_a_token():
    # The forged form on the attacker's page has no way to know the token.
    vulnerable, _ = logged_in(False)
    resp = vulnerable.post("/account/email", data={"email": "attacker@evil.example"})
    assert resp.get_json()["email"] == "attacker@evil.example"

    fixed, token = logged_in(True)
    assert fixed.post("/account/email", data={"email": "attacker@evil.example"}).status_code == 403
    ok = fixed.post("/account/email", data={"email": "new@shop.example", "csrf": token})
    assert ok.get_json()["email"] == "new@shop.example"


def test_fixed_session_cookie_is_samesite_lax():
    client = create_app(True).test_client()
    header = client.post("/login", data={"username": "alice"}).headers["Set-Cookie"]
    assert "SameSite=Lax" in header


def test_cors_reflection_lets_any_site_read_private_data():
    vulnerable, _ = logged_in(False)
    resp = vulnerable.get("/api/account", headers={"Origin": "https://evil.example"})
    assert resp.headers["Access-Control-Allow-Origin"] == "https://evil.example"
    assert resp.headers["Access-Control-Allow-Credentials"] == "true"

    fixed, _ = logged_in(True)
    resp = fixed.get("/api/account", headers={"Origin": "https://evil.example"})
    assert "Access-Control-Allow-Origin" not in resp.headers
    resp = fixed.get("/api/account", headers={"Origin": "https://shop.example"})
    assert resp.headers["Access-Control-Allow-Origin"] == "https://shop.example"


def test_frame_protection_headers():
    fixed = create_app(True).test_client()
    resp = fixed.post("/login", data={"username": "alice"})
    assert resp.headers["X-Frame-Options"] == "DENY"
    assert "frame-ancestors 'none'" in resp.headers["Content-Security-Policy"]
    vulnerable = create_app(False).test_client()
    assert "X-Frame-Options" not in vulnerable.post("/login", data={"username": "alice"}).headers


def test_vary_origin_is_sent_even_without_an_origin_header():
    fixed, _ = logged_in(True)
    # Flask adds "Cookie" too, because the response depends on the session.
    assert "Origin" in fixed.get("/api/account").headers["Vary"]
```

1. **CSRF.** A request without a token changes the email in the vulnerable version. The forged form cannot include the token because the attacker's page cannot read it. The fixed version demands a per-session token, compared in constant time, and sets `SameSite=Lax` on the session cookie as a second layer.
2. **CORS.** The vulnerable endpoint reflects `https://evil.example` and allows credentials, so the `fetch` in Section 11.3 would read Alice's API key from any website she visits. The fixed version allows only exact matches from a fixed list. The endpoint sends `Vary: Origin` on every response so caches never serve one origin's answer to another; Flask adds `Cookie` to the same header because the response depends on the session. The last test checks it.
3. **Framing.** The fixed version sends both anti-framing headers on every response.

## 11.6 Practice targets

- **DVWA:** the CSRF page changes the admin's password with a `GET` request at Low. Build a page in your lab that triggers it. Higher levels check the `Referer` header and then require a token; at High, combine it with the XSS pages.
- **Web Security Academy:** the CSRF topic covers token-validation flaws, `SameSite` bypasses and `Referer` checks; the CORS topic covers origin reflection, trusted `null` and trusted insecure subdomains; the clickjacking topic covers framed forms and multi-step attacks ([CSRF labs](https://portswigger.net/web-security/csrf), [CORS labs](https://portswigger.net/web-security/cors), [clickjacking labs](https://portswigger.net/web-security/clickjacking)).

## 11.7 The fixes in summary

- **CSRF:** use your framework's built-in CSRF protection (synchronizer tokens tied to the session), set `SameSite=Lax` or `Strict` on session cookies, never change state with `GET`, and consider rejecting cross-site requests using the `Origin` header or the `Sec-Fetch-Site` fetch-metadata header. The OWASP CSRF Prevention Cheat Sheet details each option ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)).
- **CORS:** allow only an exact, fixed list of origins, never reflect, never trust `null`, send `Vary: Origin`, and do not enable credentials unless you need them.
- **Clickjacking:** send `frame-ancestors` in the CSP, plus `X-Frame-Options`, on every response.

## 11.8 Exercises

1. Save the HTML in Section 11.1 as a file, open it in your test browser while logged in to the vulnerable lab (`python run_lab.py csrf_cors`), and confirm the email changes. Then repeat against `--secure`. (You will need to log in first with `curl` or Repeater and copy the session cookie into the browser. The vulnerable lab sets no `SameSite` attribute, so Chromium-based browsers, including Burp's, treat the cookie as `Lax`: submit the page within two minutes of setting the cookie, or use Firefox.)
2. Write a CORS origin check in Python that accepts `https://shop.example` and any `https://<name>.shop.example` subdomain, and rejects the two broken-matching examples in Section 11.3. (Trusting every subdomain is safe only if every subdomain is trusted and free of XSS; Section 11.3 lists it as a common mistake for that reason.)
3. Why does the fixed lab compare CSRF tokens with `hmac.compare_digest`?
4. A site's session cookie has `SameSite=Lax` and its "delete account" action is `GET /account/delete?confirm=yes`. Is it vulnerable to CSRF? Explain.
5. Build a clickjacking proof of concept page that frames the vulnerable lab's `/api/account` page at 50% opacity, and confirm the fixed version refuses to be framed. (The lab has no clickable form, so this only shows whether framing is allowed.)
