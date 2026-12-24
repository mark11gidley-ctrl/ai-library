# Chapter 3: Building your lab


A good lab lets you attack freely without risk to anyone else. This chapter sets up four targets (the book's own labs, OWASP Juice Shop, DVWA and the Web Security Academy) and the browser and proxy you will use against them.

## 3.1 Isolate first

Run vulnerable software inside a virtual machine or containers, never directly on a machine that holds your personal accounts. Three habits keep a lab safe:

1. **Bind to loopback.** Services you start should listen on `127.0.0.1`, not `0.0.0.0`. A service on `0.0.0.0` is reachable by anyone on your network, including a café's Wi-Fi.
2. **Use a separate browser profile** for testing. Your test browser trusts Burp's certificate authority and holds test accounts; your everyday browser should do neither.
3. **Snapshot the VM** before big changes, so you can roll back.

Any recent Linux, macOS or Windows machine works. A Linux VM (for example Kali Linux or Ubuntu in VirtualBox, VMware or UTM) with 4 GB of RAM and Docker installed is the most common setup.

## 3.2 The book's practice labs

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

## 3.3 OWASP Juice Shop

Juice Shop is OWASP's deliberately insecure online shop, written in Node.js, TypeScript and Angular, with over a hundred challenges and a hidden score board that tracks your progress ([OWASP Juice Shop](https://owasp.org/www-project-juice-shop/)). The official instructions run it with Docker on port 3000 ([Running OWASP Juice Shop](https://help.owasp-juice.shop/part1/running.html)). Add `127.0.0.1:` to the port mapping so only your machine can reach it:

```bash
# not run: needs Docker and network access
docker pull bkimminich/juice-shop
docker run --rm -p 127.0.0.1:3000:3000 bkimminich/juice-shop
```

Browse to `http://localhost:3000`. Juice Shop resets its database every time it starts, so you can break it as often as you like. One instance is meant for one user. Its companion book, *Pwning OWASP Juice Shop*, explains every challenge and keeps full solutions in an appendix ([companion guide](https://help.owasp-juice.shop/)). Try each challenge before you read the answer; struggling is where the learning happens.

## 3.4 DVWA

Damn Vulnerable Web Application is a PHP and MySQL app with one page per vulnerability class and selectable security levels, so you can see the same flaw with weak, partial and correct defences ([DVWA on GitHub](https://github.com/digininja/DVWA)). The project ships a Docker Compose file that binds to `127.0.0.1:4280` by default:

```bash
# not run: needs Docker and network access
git clone https://github.com/digininja/DVWA.git
cd DVWA
docker compose up -d
```

Browse to `http://localhost:4280`, log in as `admin` with password `password`, click **Setup / Reset DB**, then log in again. Use the **DVWA Security** page to choose a level. Start at Low, then read the page's source (each module has a **View Source** button) at Medium and High to see why each partial defence fails, and finish at Impossible to see the fix.

## 3.5 PortSwigger Web Security Academy

The Web Security Academy is PortSwigger's free online training, with written material and hundreds of hosted labs grouped by topic and graded Apprentice, Practitioner and Expert ([Web Security Academy](https://portswigger.net/web-security)). Each lab gives you a private, temporary target and a clear goal, and is solved when you reach it. It is the best structured practice available for the topics in Part II, and many professionals work through every lab. You need a free account.

## 3.6 Burp Suite

Burp Suite is the standard tool for manual web testing. It sits between your browser and the target as an intercepting proxy, records every request, and lets you modify and replay them. The free Community Edition includes the proxy with history, Repeater, Decoder, Sequencer, Comparer and a demo version of Intruder; Professional adds the vulnerability scanner, the full Intruder, Burp Collaborator for out-of-band testing, search, and the ability to save projects ([Burp Suite Community Edition](https://portswigger.net/burp/communitydownload)). Everything in this book works with Community Edition. ZAP (formerly OWASP ZAP) is a capable free and open-source alternative ([ZAP](https://www.zaproxy.org/)).

The simplest setup is Burp's built-in browser, which is preconfigured to use the proxy and to trust Burp's certificate:

1. Install Burp Suite Community Edition and start a temporary project with default settings.
2. Go to **Proxy > Intercept** and click **Open browser**.
3. Browse to your lab. Requests appear in **Proxy > HTTP history**.

If you prefer your own browser, point a dedicated profile at the proxy listener, which defaults to `127.0.0.1:8080`, visit `http://burpsuite` to download Burp's CA certificate, and install it in that profile only. Browsers skip the proxy for loopback addresses by default, and every lab in this book is on `127.0.0.1`: in Firefox, set `network.proxy.allow_hijacking_localhost` to `true` in `about:config`; in Chrome, add `<-loopback>` to the proxy bypass list. Burp's built-in browser already handles this.

## 3.7 Command-line clients

You will often reproduce a request outside Burp, both to understand it and to put a clean reproduction in a report. `curl` can send traffic through Burp with `-x`, and `-k` skips certificate checks for Burp's interception certificate (needed only for `https://` targets):

```bash
# not run: needs Burp Suite listening on 127.0.0.1:8080
curl -x http://127.0.0.1:8080 -k "http://127.0.0.1:5000/products?category=Gifts"
curl -s -X POST http://127.0.0.1:5000/login -d "username=alice&password=alice-pass-2026"
```

Python's `requests` library does the same with `proxies={"http": "http://127.0.0.1:8080", "https": "http://127.0.0.1:8080"}`. The tests in this book use Flask's built-in test client instead, which sends requests straight to the app without a network, so they run fast and offline.

## 3.8 Exercises

1. Set up the book's labs and run the test suite. All tests should pass. Then run `python run_lab.py xss` and load `http://127.0.0.1:5000/search?q=hello` through Burp's browser. Find the request in HTTP history.
2. Start Juice Shop and find its score board without reading any solution. (Hint: look at what the front-end JavaScript knows about routes.)
3. Start DVWA, set the level to Low, and read the source of the Command Injection page. Predict what happens if you enter `127.0.0.1; whoami`, then try it.
4. Explain why the Docker command in Section 3.3 adds `127.0.0.1:` to the port mapping, and what could happen without it on a shared network.
