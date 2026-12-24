# Chapter 2: How web applications work


Every web vulnerability is a gap between what the developer assumed and what HTTP actually allows. This chapter gives you the model of requests, responses, cookies, origins and architecture that the rest of the book attacks.

## 2.1 The request and the response

A browser and a server talk in HTTP messages. A request names a method, a path and a protocol version, then carries headers and sometimes a body:

```http
POST /login HTTP/1.1
Host: 127.0.0.1:5000
User-Agent: Mozilla/5.0
Content-Type: application/x-www-form-urlencoded
Content-Length: 34
Cookie: theme=dark

username=alice&password=hunter2xyz
```

The server answers with a status line, headers and a body:

```http
HTTP/1.1 200 OK
Content-Type: application/json
Set-Cookie: session=eyJhbGciOi...; HttpOnly; Secure; SameSite=Lax
Content-Length: 12

{"ok": true}
```

Four facts about these messages drive most of web security:

1. **The client controls every byte of the request.** The browser is only one client. Anyone can send any method, path, header, cookie or body with curl, a script or Burp Suite. Hidden form fields, disabled buttons, JavaScript checks and dropdown lists constrain honest users only.
2. **HTTP is stateless.** Each request stands alone. Applications rebuild "who is this?" on every request from a cookie or token, so every request is a chance to get that wrong.
3. **Data and code share channels.** User input travels inside URLs, headers and bodies, then gets pasted into SQL, HTML, shell commands and templates. Injection flaws (Chapters 6 to 8) happen where data is mistaken for code.
4. **Intermediaries change messages.** Proxies, load balancers, CDNs and caches add and interpret headers. Disagreements between them cause their own classes of bugs.

## 2.2 Methods and status codes

`GET` fetches and should not change anything. `POST` submits data. `PUT`, `PATCH` and `DELETE` replace, modify and remove resources in APIs. `OPTIONS` asks what is allowed and is used by CORS preflight checks (Chapter 11). `HEAD` is `GET` without the body.

Status codes are grouped by first digit: `2xx` success, `3xx` redirect, `4xx` client error and `5xx` server error. For a tester, differences between codes are information. A login that answers `401` for a wrong password but `404` for an unknown user lets you list valid usernames. A `500` after you add a quote character hints that your input reached a parser (Chapter 6).

## 2.3 URLs and encoding

A URL has a scheme, host, optional port, path, query and fragment: `https://shop.example:443/search?q=lamp#reviews`. The fragment after `#` never goes to the server; it stays in the browser, which matters for DOM-based XSS (Chapter 8).

Characters with special meaning are percent-encoded: a space becomes `%20`, `'` becomes `%27`, `&` becomes `%26`. You will meet three more encodings constantly:

| Encoding | Example of `<script>` | Where it appears |
| --- | --- | --- |
| URL (percent) | `%3Cscript%3E` | URLs, form bodies |
| HTML entities | `&lt;script&gt;` | HTML output, the main XSS defence |
| Base64 | `PHNjcmlwdD4=` | Tokens, cookies, binary in JSON |

Encoding is not encryption. Base64 hides nothing; decoding it is one click in Burp's Decoder.

## 2.4 Cookies and sessions

A server sets a cookie with `Set-Cookie`, and the browser sends it back with every matching request. Session cookies carry an identifier (or a signed token) that ties requests to a logged-in user. The attributes on the cookie decide how exposed it is:

- `HttpOnly` stops page scripts reading the cookie, which limits what XSS can steal.
- `Secure` sends it only over HTTPS.
- `SameSite=Lax` or `Strict` limits when the browser attaches it to requests started by other sites, a key CSRF defence (Chapter 11). Chrome has treated cookies without a `SameSite` attribute as `Lax` by default since 2020 ([Chromium](https://www.chromium.org/updates/same-site/)), but other browsers differ, so set it explicitly.
- `Domain` and `Path` control which hosts and paths receive it. A cookie scoped to the parent domain is sent to every subdomain, including forgotten ones.
- `Expires` or `Max-Age` controls lifetime.

Some apps use bearer tokens in an `Authorization` header instead of cookies, often JSON Web Tokens (Chapter 10). Tokens are not sent automatically by the browser, which removes CSRF but moves the risk to wherever the token is stored.

## 2.5 The same-origin policy

An origin is the triple of scheme, host and port: `https://shop.example:443`. The browser's same-origin policy lets a page send requests almost anywhere but stops scripts reading responses from a different origin ([MDN: Same-origin policy](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)). That single rule is what stops a malicious page you visit from reading your webmail.

Several features deliberately relax it. Cross-Origin Resource Sharing (CORS) lets a server name other origins that may read its responses. Misconfigured CORS hands that power to attackers (Chapter 11). XSS sidesteps the policy entirely, because the attacker's script runs inside the trusted origin. That is why XSS is so serious.

## 2.6 What a modern application looks like

A typical application today is several programs talking to each other:

1. A **browser** runs a single-page application (React, Angular, Vue) that calls JSON APIs.
2. A **CDN or reverse proxy** terminates TLS, caches responses and forwards requests.
3. One or more **application servers** run the business logic: Node.js, Python, Java, PHP, Go or .NET.
4. **Data stores**: SQL databases, document stores such as MongoDB, caches such as Redis, object storage such as Amazon S3.
5. **Internal services and third-party APIs**: payment, email, identity providers, and, in the cloud, a metadata service that hands out credentials to the server itself (Chapter 12).

Each arrow between those boxes is a trust boundary. Bugs cluster where one component trusts another to have checked something it did not: the API trusts the front end to hide admin buttons, the server trusts a URL to point somewhere public, the cache trusts a header to mean what the application thinks it means.

## 2.7 TLS and HTTP versions

HTTPS wraps HTTP in TLS, which encrypts traffic and proves the server's identity with a certificate. TLS protects data in transit; it does nothing about flaws in the application. To inspect HTTPS traffic in testing, Burp Suite acts as a man in the middle with its own certificate authority, which you install in your test browser only (Chapter 3).

HTTP/2 sends many requests over one connection in binary frames. Testers care about it for two reasons: some flaws appear only when a front-end server translates HTTP/2 into HTTP/1.1 for a back end, and HTTP/2 makes the single-packet technique for race conditions possible (Chapter 15).

## 2.8 Where input enters

Treat every one of these as attacker-controlled: path segments, query parameters, form fields, JSON and XML bodies, file uploads and their names, cookies, the `Host`, `Referer`, `Origin`, `User-Agent` and `X-Forwarded-*` headers, WebSocket messages, and data the application fetches from other systems that someone else can influence. Chapter 5 turns this list into a method for mapping an application.

## 2.9 Exercises

1. Write the raw HTTP request a browser sends when you submit a search form with the value `a&b=c` in a field named `q` using `GET`. What does the server see as parameters if the value is not encoded?
2. Which of `https://shop.example`, `http://shop.example`, `https://api.shop.example` and `https://shop.example:8443` share an origin with `https://shop.example/account`?
3. A login page sets `Set-Cookie: sid=8f2a; Path=/`. List three attributes missing from it and what each would protect against.
4. Draw the components of an application you use every day, as Section 2.6 does, and mark three trust boundaries.
