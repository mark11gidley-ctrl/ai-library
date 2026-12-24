# Chapter 10. Secure Software Development


Applications are where data lives and where attackers increasingly aim: web application attacks, abused APIs and compromised software supply chains feature in a large share of breaches. Defenders who write or deploy code (and most do, even if it is "just" scripts and infrastructure templates) can prevent whole classes of incident by building security into how software is made. This chapter covers secure development frameworks, threat modelling, the most common coding mistakes and their fixes, automated testing in the pipeline and protecting the software supply chain.

## 10.1 Frameworks

The **NIST Secure Software Development Framework** (SSDF, SP 800-218) groups secure development practices into four areas:

| Group | Aim | Examples |
| --- | --- | --- |
| Prepare the Organization (PO) | People, processes and tools are ready | Security requirements, training, secure toolchains |
| Protect the Software (PS) | Code and releases cannot be tampered with | Access control on repositories, signed releases, archived builds |
| Produce Well-Secured Software (PW) | Software has few vulnerabilities | Threat modelling, secure coding, code review, testing, secure defaults |
| Respond to Vulnerabilities (RV) | Find and fix issues after release | Vulnerability disclosure, root-cause analysis, patches |

**OWASP**, the Open Worldwide Application Security Project, publishes free resources used everywhere: the **OWASP Top 10** list of the most critical web application risks (updated every few years), the **Application Security Verification Standard** (ASVS) with detailed testable requirements, the **Cheat Sheet Series** with practical guidance per topic, and **SAMM**, a maturity model for software security programs.

## 10.2 Threat modelling a design

Threat modelling (introduced in Chapter 1) is most valuable early, when changing the design is cheap. A lightweight session takes an hour: draw the system as a data-flow diagram (users, processes, data stores, external systems and the trust boundaries between them), then walk through each element asking what could go wrong using **STRIDE**.

**Worked example.** A team is building an internal web tool that lets IT staff look up users and ping hosts. Data flows from the browser to a Flask application, which queries a database and runs network commands. The session produced:

| STRIDE threat | Where | Example | Mitigation |
| --- | --- | --- | --- |
| Spoofing | Browser to app | Anyone on the network uses the tool | Single sign-on with MFA; restrict to the IT group |
| Tampering | App to database | SQL injection changes or reads data | Parameterised queries; least-privilege database account |
| Repudiation | App | Staff deny looking up a colleague's record | Audit log of every lookup, with user and time |
| Information disclosure | App responses | Error pages leak stack traces and secrets | Generic error pages; secrets in a vault, not code |
| Denial of service | Ping feature | Huge or many requests tie up the server | Rate limiting; timeouts on subprocesses |
| Elevation of privilege | Ping feature | Command injection runs shell commands as the app user | No shell; strict input validation; run as an unprivileged user |

Every row becomes a requirement or a test. The code in Section 10.4 shows several of these mistakes and their fixes.

## 10.3 Common vulnerability classes

Most real-world application vulnerabilities fall into a few classes. The fixes are well known; the hard part is applying them consistently.

| Class | Root cause | Fix |
| --- | --- | --- |
| Injection (SQL, OS command, LDAP, template) | Untrusted input mixed into a command or query | Parameterised queries; argument lists instead of shells; safe templating |
| Broken access control | Missing or wrong authorisation checks, such as changing an ID in a URL to see someone else's record | Check authorisation on the server for every request and object; deny by default |
| Cross-site scripting (XSS) | Untrusted data written into HTML or JavaScript | Context-aware output encoding (templating engines do this by default); Content Security Policy |
| Insecure deserialisation | Parsing untrusted data into objects (`pickle`, unsafe YAML, Java serialisation) | Use data-only formats and safe parsers |
| Server-side request forgery (SSRF) | The server fetches a URL the user controls, reaching internal services or cloud metadata | Allow-list destinations; block internal ranges; use IMDSv2 in the cloud (Chapter 11) |
| Secrets in code | Passwords and keys committed to repositories | Secret managers; scanning; rotate anything that leaked |
| Vulnerable components | Old libraries with known flaws | Dependency scanning and regular updates |
| Security misconfiguration | Debug modes, default credentials, verbose errors, open storage | Secure defaults; configuration review; infrastructure as code with policy checks |

## 10.4 Worked example: finding and fixing bugs with static analysis

Here is the internal tool from Section 10.2 as a developer might first write it. It works, and it contains six classic security bugs:

```python
"""app_vulnerable.py: a small internal tool with typical security bugs (do not deploy)."""
import sqlite3
import subprocess

import yaml
from flask import Flask, request

app = Flask(__name__)
DB_PASSWORD = "Winter2026!"                      # hard-coded secret


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    conn = sqlite3.connect("users.db")
    # SQL built by string formatting: SQL injection
    rows = conn.execute(f"SELECT id, email FROM users WHERE name = '{name}'").fetchall()
    return {"users": rows}


@app.route("/ping")
def ping():
    host = request.args.get("host", "")
    # User input passed to a shell: command injection
    out = subprocess.run(f"ping -c 1 {host}", shell=True, capture_output=True, text=True)
    return out.stdout


@app.route("/import", methods=["POST"])
def import_config():
    # yaml.load without a safe loader can construct arbitrary Python objects
    config = yaml.load(request.data, Loader=yaml.Loader)
    return {"keys": list(config)}


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)          # debug mode exposes an interactive console
```

**Bandit** is a free static analysis tool for Python that finds common security mistakes. Run with a compact output template:

```text
$ bandit -q app_vulnerable.py -f custom --msg-template "{line:>3} {severity:<6} {test_id} {msg}"
  3 LOW    B404 Consider possible security implications associated with the subprocess module.
  9 LOW    B105 Possible hardcoded password: 'Winter2026!'
 17 MEDIUM B608 Possible SQL injection vector through string-based query construction.
 25 HIGH   B602 subprocess call with shell=True identified, security issue.
 32 MEDIUM B506 Use of unsafe yaml load. Allows instantiation of arbitrary objects. Consider yaml.safe_load().
 37 HIGH   B201 A Flask app appears to be run with debug=True, which exposes the Werkzeug debugger and allows the execution of arbitrary code.
 37 MEDIUM B104 Possible binding to all interfaces.
```

Bandit found every bug: the hard-coded password (B105), the SQL built with an f-string (B608), the shell command containing user input (B602), the unsafe YAML load (B506), Flask's debug mode (B201, which exposes an interactive Python console to anyone who can trigger an error) and binding to all interfaces (B104). Here is the fixed version:

```python
"""app_fixed.py: the same tool with the bugs fixed."""
import ipaddress
import os
import sqlite3
import subprocess

import yaml
from flask import Flask, abort, request

app = Flask(__name__)
DB_PASSWORD = os.environ["DB_PASSWORD"]          # secret comes from the environment or a vault


@app.route("/user")
def get_user():
    name = request.args.get("name", "")
    conn = sqlite3.connect("users.db")
    # Parameterised query: the database treats name as data, never as SQL
    rows = conn.execute("SELECT id, email FROM users WHERE name = ?", (name,)).fetchall()
    return {"users": rows}


@app.route("/ping")
def ping():
    try:
        host = str(ipaddress.ip_address(request.args.get("host", "")))   # allow IP addresses only
    except ValueError:
        abort(400)
    # Argument list, no shell: nothing in host can be interpreted as a command
    out = subprocess.run(["ping", "-c", "1", host], capture_output=True, text=True, timeout=5)
    return out.stdout


@app.route("/import", methods=["POST"])
def import_config():
    config = yaml.safe_load(request.data)        # builds only plain data types
    if not isinstance(config, dict):
        abort(400)
    return {"keys": list(config)}


if __name__ == "__main__":
    app.run(host="127.0.0.1")
```

The fixes follow the table in Section 10.3: a parameterised query, an argument list with no shell plus validation that the input is an IP address, `yaml.safe_load`, the secret from the environment, no debug mode and a local-only bind. Running Bandit again:

```text
$ bandit -q app_fixed.py -f custom --msg-template "{line:>3} {severity:<6} {test_id} {msg}"
  5 LOW    B404 Consider possible security implications associated with the subprocess module.
 30 LOW    B607 Starting a process with a partial executable path
 30 LOW    B603 subprocess call - check for execution of untrusted input.
```

Three low-severity notices remain. They are reminders, not bugs: any use of `subprocess` (B404, B603) deserves review, and B607 suggests using the full path `/usr/bin/ping` so a modified `PATH` cannot substitute another program. Triage tool output like this: fix what is real, and record a reasoned decision for the rest (Bandit accepts a `# nosec B603` comment with a justification). Set the pipeline to fail on medium severity and above, so reminders do not block work but real bugs do:

```text
$ bandit -r src/ --severity-level medium -q    # src/ holds app_fixed.py
$ echo $?
0
$ bandit -r src/ --severity-level medium -q    # after adding app_vulnerable.py
$ echo $?
1
```

Static analysis (SAST) finds many bugs cheaply but not all: it cannot see broken access control logic, business logic flaws or most issues that depend on configuration. Combine it with code review, **dynamic testing** (DAST) of the running application with tools such as OWASP ZAP, and periodic penetration tests (the companion book *Web Application Hacking and Bug Bounty* covers the attacker's view).

## 10.5 Dependencies and software composition analysis

Modern applications are mostly other people's code: a small web service can pull in dozens of libraries, each with its own dependencies. **Software composition analysis** (SCA) compares your dependencies with vulnerability databases. For Python, `pip-audit` checks requirements against the Python Packaging Advisory Database and OSV. We audited a requirements file pinned to versions from a few years ago:

```text
$ cat requirements.txt
flask==2.2.2
requests==2.25.1
jinja2==3.1.2
pyyaml==6.0.1
$ pip-audit -r requirements.txt --no-deps --progress-spinner off
Found 38 known vulnerabilities in 5 packages
Name     Version ID              Fix Versions
-------- ------- --------------- ------------
flask    2.2.2   PYSEC-2023-62   2.2.5,2.3.2
...
```

(Two warnings suggesting hashed requirements are omitted.) Even with `--no-deps`, this version of pip-audit resolved and audited the whole dependency tree. The raw report lists some advisories more than once. Summarising the JSON output (`-f json`) by package shows the unique advisories and the newest fix version needed:

```text
$ jq -r '.dependencies[] | select(.vulns|length>0) | [.name, .version, ([.vulns[].id]|unique|length), ([.vulns[].fix_versions[]] | unique | sort_by(split(".")|map(tonumber)) | last)] | @tsv' audit.json
flask	2.2.2	2	3.1.3
idna	2.10	2	3.15
jinja2	3.1.2	5	3.1.6
requests	2.25.1	4	2.33.0
urllib3	1.26.20	7	2.8.0
```

Two things stand out. First, `idna` and `urllib3` were never listed in the requirements file; they are **transitive dependencies** pulled in by `requests`, and they carry half the advisories. You are responsible for code you did not choose directly. Second, the fix is usually just upgrading. With current versions (checked on the test machine in December 2026), the audit is clean:

```text
$ pip-audit -r requirements-fixed.txt --no-deps --progress-spinner off
No known vulnerabilities found
```

Practical rules for dependencies:

- **Pin versions with a lock file** (`requirements.txt` generated by `pip-compile` with hashes, `package-lock.json`, `poetry.lock`, `go.sum`) so builds are reproducible and a compromised new release cannot slip in silently.
- **Update regularly** with automated tools such as Dependabot or Renovate, which open pull requests for new versions; small frequent updates are far easier than a big jump every two years.
- **Prioritise by reachability and exploitation.** Not every vulnerable function is called by your code; tools increasingly report reachability. Apply the prioritisation ideas from Chapter 9.
- **Choose dependencies carefully.** Prefer maintained, widely used projects; check for recent releases, security policies and maintainers.

## 10.6 Software supply chain security

Attackers have learned that compromising one widely used component or build system reaches thousands of victims at once. Notable patterns include malicious packages with names close to popular ones (**typosquatting**), packages published under an internal library's name on a public registry so build tools pick them up (**dependency confusion**), hijacked maintainer accounts publishing poisoned versions, and compromised build pipelines injecting code into signed releases.

Defenses:

- **Software bill of materials (SBOM).** A machine-readable list of every component in a release, in **SPDX** or **CycloneDX** format. When the next critical library vulnerability is announced, an SBOM turns "are we affected?" into a search. Generate SBOMs in the build and keep them with each release.
- **SLSA** (Supply-chain Levels for Software Artifacts) defines levels of build integrity, centred on **provenance**: signed, verifiable records of how and from what source an artifact was built.
- **Signing.** Sign releases and container images, and verify signatures before deployment. **Sigstore** (with its `cosign` tool) makes signing practical by tying signatures to identities rather than long-lived keys.
- **Private registries and scoping.** Pull dependencies through an internal proxy registry, reserve your internal package names on public registries or use scoped names, and configure build tools to resolve internal names only internally.

## 10.7 Securing the pipeline

The CI/CD pipeline can read your code, holds deployment credentials and produces what runs in production. Treat it as a critical system:

- **Protect branches**: require reviews and passing checks before merging to the main branch; nobody pushes directly.
- **Least privilege for pipeline tokens.** Give the workflow token read-only permissions by default and grant more per job only where needed.
- **No long-lived cloud keys in the pipeline.** Use OpenID Connect (OIDC) federation so the pipeline receives short-lived credentials for one deployment.
- **Pin third-party actions and images** to immutable digests or commit SHAs, not tags, which their owners (or an attacker who takes over their account) can move.
- **Be careful with untrusted input.** Pull requests from forks, issue titles and branch names are attacker-controlled; never interpolate them into shell commands in workflows.

A minimal security workflow for the example project runs the three checks from this chapter on every pull request:

```yaml
# .github/workflows/security.yml: security checks on every pull request
name: security
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read            # least privilege for the workflow token

jobs:
  checks:
    runs-on: ubuntu-24.04
    steps:
      # In production, pin each action to a full commit SHA rather than a tag.
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0     # full history, so the secret scan sees every commit

      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"

      - name: Install scanners
        run: pip install bandit pip-audit

      - name: Static analysis (fail on medium or higher)
        run: bandit -r src/ --severity-level medium

      - name: Dependency audit
        run: pip-audit -r requirements.txt

      - name: Secret scan
        uses: gitleaks/gitleaks-action@v2
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
```

The YAML was validated with a parser; the workflow itself needs a GitHub repository to run. Note the `permissions: contents: read` line, which limits what a compromised step could do with the token, and the comment about pinning.

## 10.8 Secrets

Leaked credentials are one of the most common causes of cloud breaches. Keep secrets out of code entirely:

- Store them in a **secret manager** (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, Google Secret Manager, or the CI platform's secret store) and inject them at run time.
- **Scan for secrets** in every commit and in repository history with tools such as Gitleaks, TruffleHog or the platform's built-in push protection, which blocks the push before the secret lands.
- When a secret leaks, **rotate it first**, then clean up. Deleting the commit does not help: forks, clones, caches and attackers' scrapers may already have it. Automated scanners find secrets in public repositories within minutes of a push.

## 10.9 Responding to vulnerabilities in your software

Someone will eventually find a bug in your software. Make it easy for them to tell you:

- Publish a **vulnerability disclosure policy** that says how to report, what you promise (acknowledgement time, no legal action for good-faith research) and what is in scope.
- Add a **`security.txt`** file (RFC 9116) at `/.well-known/security.txt` on your websites with a contact address and a link to the policy.
- Fix, release and communicate: publish advisories, request CVE IDs where appropriate, and credit reporters.
- Do a **root-cause analysis** for serious bugs: why did the design, code review and tests miss it, and which practice will catch the next one?

## Key points

- Use the SSDF and OWASP resources as the backbone of a secure development program.
- Threat-model designs early with data-flow diagrams and STRIDE; each threat becomes a requirement or test.
- Parameterised queries, no shells, safe parsers, server-side authorisation and output encoding prevent most common vulnerability classes.
- Run SAST, SCA and secret scanning in CI, failing builds on real issues; add code review, DAST and penetration tests.
- Pin and update dependencies, including transitive ones; generate SBOMs; sign and verify artifacts.
- Secure the pipeline itself: protected branches, least-privilege tokens, OIDC instead of stored keys, pinned actions.
- Publish a disclosure policy and `security.txt`, and treat leaked secrets as compromised until rotated.

## Exercises

1. **(E)** Which STRIDE category does each threat belong to: an attacker changes the price of an item in a request; a user denies placing an order; an error page shows a database password?
2. **(E)** Why does deleting a commit that contained an API key not fix the leak?
3. **(M)** Add a `/file` endpoint to `app_fixed.py` that returns the contents of a report from a `reports/` folder given a `name` parameter, without allowing path traversal (`../../etc/passwd`). Run Bandit on it and write two tests: one that reads a valid report and one that proves traversal is blocked.
4. **(M)** Generate a CycloneDX SBOM for a small Python project using `pip-audit -f cyclonedx-json` or the `cyclonedx-py` tool, and identify which components are direct and which are transitive dependencies.
5. **(M)** Review the workflow in Section 10.7 and list three changes you would make before using it in production, with reasons.
6. **(H)** Run a one-hour threat modelling session (alone or with colleagues) on a real or lab application: draw the data-flow diagram, list at least eight threats with STRIDE, and rank them by risk with a mitigation for each.
