# Chapter 12: Server-side request forgery


Server-side request forgery (SSRF) makes the server send a request to a destination the attacker chooses. Because the request comes from inside the network, it can reach things the attacker cannot: internal admin panels, databases with no password, and the cloud metadata service that hands out the server's own credentials. The OWASP Top 10:2025 counts SSRF under Broken Access Control, and the OWASP API Security Top 10 lists it as API7:2023.

## 12.1 Where it hides

Any feature that fetches a URL on the user's behalf is a candidate:

- link previews and "import from URL" features;
- webhooks, where users register a URL the server will call;
- image or avatar upload by URL;
- PDF and screenshot generators that render user-supplied HTML, which can contain `<img>` or `<iframe>` tags pointing anywhere;
- XML parsers resolving external entities (Chapter 7) and SVG processing;
- integrations that accept a server address, such as "connect your own SMTP server".

Also look for less obvious inputs: a `Referer` header that an analytics back end fetches, or a hostname in a JSON field that a microservice calls.

## 12.2 What an attacker reaches

1. **Loopback and internal services.** `http://127.0.0.1:8080/admin`, `http://10.0.0.5:9200/` (an internal search cluster), or Redis on port 6379. Services that assume "only trusted machines can reach me" often have no authentication at all.
2. **Cloud metadata services** at the link-local address `169.254.169.254`. On a cloud server, this endpoint describes the instance and can issue temporary credentials for its role. Version 2 of the AWS Instance Metadata Service requires a session token obtained with a `PUT` request and a special header, which ordinary SSRF through a `GET`-only fetcher cannot supply ([AWS documentation](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-service.html)). Google Cloud and Azure require a custom request header for the same reason.
3. **Port and network mapping.** Even when responses are not shown, timing and error differences reveal which internal hosts and ports exist.
4. **Other protocols.** Some fetchers accept `file://`, `gopher://` or `dict://` URLs, which can read local files or speak raw protocols to internal services.

In **blind SSRF** the response never comes back to you. You confirm it by pointing the server at a host you control and watching for the connection; Burp Collaborator provides such a host for Professional users, and in a lab you can run a listener yourself.

## 12.3 Why filters fail

Blocklists of strings like `localhost` and `127.0.0.1` fail because one address has many spellings, and because the name you check is not always where the request goes:

- **Alternative encodings.** `127.0.0.1` can be written `2130706433` (decimal), `0x7f000001` (hex), `0177.0.0.1` (octal), `127.1` or `[::ffff:127.0.0.1]`.
- **DNS names that resolve internally.** Any domain whose DNS record points to `127.0.0.1` passes a string check.
- **Redirects.** The server fetches a harmless public URL that answers with a `302` redirect to an internal address.
- **DNS rebinding.** The domain resolves to a public IP when the application checks it and to an internal IP a moment later when it connects.
- **URL parser disagreements.** `http://public.example@127.0.0.1/` contains user information before the `@`, and different libraries split such URLs differently.

## 12.4 Lab: a link preview that fetches anything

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

## 12.5 Practice targets

- **Juice Shop:** has an SSRF challenge, rated hard, that requires finding a feature where the server fetches a URL you supply.
- **Web Security Academy:** the SSRF topic starts with basic attacks against the local server and other back-end systems, then filter bypasses (blocklists, allowlists, open redirects) and blind SSRF ([SSRF labs](https://portswigger.net/web-security/ssrf)).

## 12.6 The fix: allowlists and network design

1. **Allowlist destinations when you can.** A webhook feature for a known set of partners, or an image fetcher for your own CDN, should accept only those hosts.
2. **When arbitrary URLs are a feature, validate the resolved address.** Allow only `http` and `https`, resolve the name, reject any non-public address (loopback, private, link-local, multicast, reserved, and their IPv6 equivalents), connect to the checked address, and do not follow redirects without checking each hop.
3. **Isolate the fetcher.** Run URL-fetching code in a network zone with egress rules that cannot reach internal services or the metadata address. This defence holds even when the validation code has a bug.
4. **Harden cloud metadata.** Require IMDSv2 on AWS, and give instances only the permissions they need.
5. **Do not return raw responses.** A link preview needs a title and an image URL, not the full body of whatever was fetched.

The OWASP SSRF Prevention Cheat Sheet walks through both the allowlist and the validation cases ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)).

## 12.7 Exercises

1. Add three more URLs to the lab's blocked-URL test that point at loopback or private space in forms not already listed. Confirm the fixed `check_url` rejects them.
2. Write a tiny server in your lab that answers every request with a `302` redirect to the internal service from the test. Show that the vulnerable endpoint follows it and the fixed one does not.
3. Explain DNS rebinding to a developer and why connecting to the checked IP defeats it.
4. A PDF invoice generator renders HTML that includes the customer's company name. How could that lead to SSRF, and how would you test it safely in a lab?
5. Why does network-level egress filtering protect an application even if `check_url` has a bug?
