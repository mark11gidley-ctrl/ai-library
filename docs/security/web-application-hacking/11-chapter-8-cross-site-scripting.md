# Chapter 8: Cross-site scripting


Cross-site scripting (XSS) lets an attacker run their own JavaScript in another user's browser, inside the trusted website's origin. Because the script runs as the site, it can read the page, act as the victim, and steal anything the page can reach. Injection in the OWASP Top 10:2025 includes XSS. The fix is to encode output for the context it lands in, backed by a Content Security Policy.

## 8.1 Three ways XSS arrives

- **Reflected XSS.** The payload travels in the request, usually a URL parameter, and the server echoes it into the response. The attacker must get the victim to open a crafted link.
- **Stored XSS.** The payload is saved, in a comment, a profile name or a support ticket, and served to everyone who views it. It needs no link and can hit administrators who open the stored item.
- **DOM-based XSS.** The flaw lives entirely in front-end JavaScript, which reads attacker-controlled data from a source such as `location.hash` and writes it into a dangerous sink such as `innerHTML`. The server may never see the payload at all.

## 8.2 What an attacker can do with it

Popping an `alert()` box only proves that script runs. Real impact comes from what that script can do as the victim: read anything on the page, including personal data and anti-CSRF tokens; send authenticated requests to change the victim's email, password or payment details; capture keystrokes on a login form; or read the session cookie if it lacks `HttpOnly`. On a page that administrators view, stored XSS can lead to full account takeover of an admin. When you report XSS, describe the impact in these terms rather than "an alert box appears".

## 8.3 Context is everything

Where your input lands determines what breaks out of it, so testing starts with finding the context:

1. Send a harmless unique string, a canary such as `zq7xk`, and search the response for it (Burp's response search, or **Ctrl+F** in the raw view).
2. For each place it appears, note the context and test which special characters survive unencoded.

| Context | Example of where input lands | Characters that break out | Example payload for a lab |
| --- | --- | --- | --- |
| HTML body | `<p>You searched for: INPUT</p>` | `<` `>` | `<img src=x onerror=alert(1)>` |
| Quoted attribute | `<input value="INPUT">` | `"` | `" autofocus onfocus="alert(1)` |
| JavaScript string | `<script>var q = 'INPUT';</script>` | `'` `\` `</script>` | `';alert(1);//` |
| URL attribute | `<a href="INPUT">` | a `javascript:` scheme | `javascript:alert(1)` |

A payload that fails in one context may work in another, and a filter that strips `<script>` may leave `<img onerror>` alone. PortSwigger's XSS cheat sheet lists event handlers and tags by browser support ([XSS cheat sheet](https://portswigger.net/web-security/cross-site-scripting/cheat-sheet)).

## 8.4 DOM XSS: sources and sinks

In DOM XSS you read the JavaScript rather than the server's responses. Look for data flowing from a **source** an attacker controls into a **sink** that interprets HTML or code:

- Sources: `location.search`, `location.hash`, `document.referrer`, `postMessage` data, values from `localStorage`.
- Sinks: `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`, `eval`, `setTimeout` with a string, jQuery's `$()` and `.html()`, and framework escape hatches such as React's `dangerouslySetInnerHTML` and Angular's `bypassSecurityTrustHtml`.

```javascript
// not run: browser-only illustration of a DOM XSS flaw
// URL: https://shop.example/search#<img src=x onerror=alert(1)>
const term = decodeURIComponent(location.hash.slice(1));
document.getElementById("results-title").innerHTML = "Results for " + term;   // VULNERABLE
document.getElementById("results-title").textContent = "Results for " + term; // FIX
```

Burp's built-in browser includes DOM Invader, which traces sources to sinks for you.

## 8.5 Lab: reflected and stored XSS

The Chapter 8 lab is a tiny guestbook with a search box and comments. The vulnerable version builds HTML with f-strings; the fixed version uses a Jinja template, which escapes variables automatically, and adds a Content Security Policy.

```python
"""Chapter 8 lab: reflected and stored cross-site scripting."""
from flask import Flask, make_response, redirect, render_template_string, request

PAGE = """<!doctype html>
<title>Guestbook</title>
<form action="/search"><input name="q" value="{{ q }}"><button>Search</button></form>
<p>You searched for: {{ q }}</p>
<ul>{% for c in comments %}<li>{{ c }}</li>{% endfor %}</ul>
"""


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    comments: list[str] = []

    def render(q: str):
        if secure:
            # FIX 1: Jinja's autoescaping turns < > & " ' into HTML entities.
            html = render_template_string(PAGE, q=q, comments=comments)
            resp = make_response(html)
            # FIX 2 (defence in depth): a strict Content Security Policy.
            resp.headers["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self'; object-src 'none'; "
                "base-uri 'none'; frame-ancestors 'none'")
            return resp
        # VULNERABLE: HTML built by string concatenation, no encoding.
        items = "".join(f"<li>{c}</li>" for c in comments)
        html = ("<!doctype html><title>Guestbook</title>"
                f'<form action="/search"><input name="q" value="{q}"><button>Search</button></form>'
                f"<p>You searched for: {q}</p><ul>{items}</ul>")
        return make_response(html)

    @app.get("/search")
    def search():
        return render(request.args.get("q", ""))

    @app.post("/comment")
    def comment():
        comments.append(request.form.get("text", ""))
        return redirect("/search")

    return app
```

```python
from labs.xss import create_app

PAYLOAD = "<script>alert(document.domain)</script>"


def test_reflected_xss_in_html_body():
    vulnerable = create_app(secure=False).test_client()
    assert PAYLOAD.encode() in vulnerable.get("/search", query_string={"q": PAYLOAD}).data

    fixed = create_app(secure=True).test_client()
    body = fixed.get("/search", query_string={"q": PAYLOAD}).data
    assert PAYLOAD.encode() not in body
    assert b"&lt;script&gt;alert(document.domain)&lt;/script&gt;" in body


def test_attribute_context_breakout():
    attr = '" autofocus onfocus="alert(1)'
    vulnerable = create_app(secure=False).test_client()
    assert b'value="" autofocus onfocus="alert(1)"' in vulnerable.get("/search", query_string={"q": attr}).data

    fixed = create_app(secure=True).test_client()
    body = fixed.get("/search", query_string={"q": attr}).data
    assert b"onfocus=\"alert" not in body
    assert b"&#34; autofocus onfocus=&#34;alert(1)" in body


def test_stored_xss_persists_for_every_visitor():
    vulnerable = create_app(secure=False).test_client()
    vulnerable.post("/comment", data={"text": "<img src=x onerror=alert(1)>"})
    # A different visitor (a fresh client with no cookies) loads the page.
    other_visitor = vulnerable.application.test_client()
    assert b"<img src=x onerror=alert(1)>" in other_visitor.get("/search").data

    fixed = create_app(secure=True).test_client()
    fixed.post("/comment", data={"text": "<img src=x onerror=alert(1)>"})
    assert b"&lt;img src=x onerror=alert(1)&gt;" in fixed.get("/search").data


def test_fixed_version_sends_csp():
    resp = create_app(secure=True).test_client().get("/search")
    assert "script-src 'self'" in resp.headers["Content-Security-Policy"]
```

The tests cover the main cases:

1. **HTML body.** The `<script>` payload comes back intact in the vulnerable page and as `&lt;script&gt;` in the fixed one.
2. **Attribute breakout.** The search box re-displays your query in its `value` attribute. A double quote closes the attribute and `autofocus onfocus` runs script without the user clicking anything. Jinja encodes `"` as `&#34;`, so the quote cannot close the attribute.
3. **Stored XSS.** A comment containing `<img src=x onerror=alert(1)>` is served to a different client later, showing how one stored payload hits every visitor.
4. **CSP.** The fixed version sends a policy that allows scripts only from the site's own origin and bans inline handlers. Even if an encoding bug slipped through, the browser would refuse to run an injected `onerror` attribute.

Run `python run_lab.py xss`, open `http://127.0.0.1:5000/search?q=<img src=x onerror=alert(document.domain)>` in Burp's browser and watch the alert. Then run it with `--secure` and repeat.

## 8.6 Practice targets

- **Juice Shop:** the "DOM XSS" challenge gives you its payload, `` <iframe src="javascript:alert(`xss`)"> ``, and asks you to find where the search feature puts it into the page. Later challenges involve stored XSS through the API, bypassing input sanitisation, and a CSP.
- **DVWA:** XSS (Reflected), XSS (Stored) and XSS (DOM) pages. At Medium, the reflected page removes `<script>` but nothing else; at High it uses a regular expression against `<script` with any letters in between. Both fall to an event handler on another tag. The CSP Bypass page shows how a policy that allows a third-party host can be abused.
- **Web Security Academy:** the cross-site scripting topic covers every context in Section 8.3, DOM XSS with DOM Invader, exploitation (stealing cookies, capturing passwords) and CSP bypasses ([XSS labs](https://portswigger.net/web-security/cross-site-scripting)).

## 8.7 The fix: encode on output, then add layers

1. **Encode for the context, at the point of output.** HTML-entity encode in HTML, attribute-encode in attributes, JavaScript-escape inside scripts, and validate URLs to allow only `http:` and `https:` schemes. Do it when you write the page, not when you store input, because the same data may later be used in a different context.
2. **Use frameworks that escape by default** and avoid their escape hatches. Jinja2 in Flask, Django templates, Razor, Thymeleaf, React, Angular and Vue all encode by default. Most XSS in modern apps comes from code that deliberately bypasses this.
3. **Sanitise when you must accept HTML.** For rich-text fields, run user HTML through a maintained sanitiser such as DOMPurify that removes scripts and event handlers, and keep it up to date.
4. **Use safe DOM APIs** in front-end code: `textContent` instead of `innerHTML`, `setAttribute` for known-safe attributes, no `eval`.
5. **Deploy a strict Content Security Policy.** A nonce-based or hash-based policy that blocks inline scripts turns most XSS into a non-event ([MDN: CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)). Trusted Types, where supported, make dangerous DOM sinks reject plain strings.
6. **Set `HttpOnly` on session cookies.** It does not stop XSS, but it stops the script stealing the cookie itself.

The OWASP Cross Site Scripting Prevention Cheat Sheet gives the encoding rules for each context ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)).

## 8.8 Exercises

1. Add a third context to the vulnerable lab: echo `q` inside `<script>var q = '...';</script>`. Write a payload that runs `alert(1)`, then fix it with `json.dumps` plus escaping of `</`.
2. The fixed lab's CSP contains `script-src 'self'`. Explain why the stored `<img onerror>` payload would not run under it even if escaping failed.
3. A developer filters input by removing the string `<script>`. Give two payloads that still execute in the HTML body context.
4. For the DOM example in Section 8.4, which source and sink are involved, and why does `textContent` fix it?
5. Why is "encode on input before storing" worse than "encode on output"? Give an example where it breaks.
