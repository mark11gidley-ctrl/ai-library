# Chapter 7: Command, template, XML and NoSQL injection


SQL is not the only interpreter that mistakes data for code. Shells, template engines, XML parsers and document databases all have their own syntax, and each one becomes an injection point when user input is pasted into its instructions. The cure follows the same principle every time: keep code and data in separate channels.

## 7.1 OS command injection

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

## 7.2 Server-side template injection

Template engines such as Jinja2 (Python), Twig (PHP), FreeMarker (Java) and Handlebars (JavaScript) turn templates into HTML. They are safe when the template is fixed and user input is passed in as data. They become dangerous when user input is concatenated into the template source itself, because template syntax can evaluate expressions and, in most engines, reach the underlying language.

The standard probe is a mathematical expression in each engine's syntax: `{{7*7}}`, `${7*7}`, `<%= 7*7 %>`, `#{7*7}`. If the page shows `49`, your input was evaluated. James Kettle's original research on the topic gives a decision tree for telling engines apart; for example, `{{7*'7'}}` produces `7777777` in Jinja2 but `49` in Twig ([PortSwigger research](https://portswigger.net/research/server-side-template-injection)). In Jinja2, template injection typically leads to full code execution through Python's object model. The lab stops at reading the application's configuration, which already exposes its secret key.

## 7.3 XML external entities (XXE)

XML documents can declare entities in a document type definition (DTD). An external entity tells the parser to fetch content from a file or URL and insert it:

```xml
<?xml version="1.0"?>
<!DOCTYPE order [ <!ENTITY xxe SYSTEM "file:///etc/hostname"> ]>
<order><name>&xxe;</name></order>
```

If the parser resolves external entities and the application echoes the value, the attacker reads local files. Pointing the entity at an internal URL turns XXE into server-side request forgery (Chapter 12). Deeply nested internal entities can also exhaust memory, the "billion laughs" denial of service.

XML hides in more places than SOAP APIs: SVG images, Office documents (`.docx` and `.xlsx` are zipped XML), RSS feeds, SAML single sign-on messages and some file importers. Try changing an API's `Content-Type` from JSON to XML too; some frameworks accept both.

Many modern parsers are safe by default. In the versions tested for this book, lxml refused the external entity unless the application explicitly turned resolution on, and Python's standard library parser does not fetch external entities. Older libraries and some Java, .NET and PHP configurations still resolve them, so test anyway.

## 7.4 NoSQL injection

Document databases such as MongoDB take queries as structured objects rather than strings, which removes classic string-breaking injection but creates another problem: operator injection. If an application passes a JSON body straight into a query, an attacker can send an object instead of a string:

```json
{"username": "admin", "password": {"$ne": null}}
```

`{"$ne": null}` means "not equal to null", which matches any password. In PHP and Express applications, the same object can arrive through form encoding as `password[$ne]=x`. Server-side JavaScript operators such as `$where` add code execution risks. The fix is to validate types (a password must be a string) and to avoid passing user-supplied objects into query filters. The Juice Shop has NoSQL challenges in its product review feature.

## 7.5 Lab: three injections and their fixes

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

## 7.6 Practice targets

- **DVWA:** the Command Injection page runs `ping` on your input. At Low, any separator works; at Medium, the source strips `&&` and `;` but not `|`; at High, read the filter carefully for a single character it misses. Impossible validates the input as an IP address.
- **Juice Shop:** includes NoSQL injection challenges around product reviews, and XXE challenges that are not available when Juice Shop runs in a Docker container, for safety ([Juice Shop guide: XXE](https://help.owasp-juice.shop/part2/xxe.html)).
- **Web Security Academy:** topics on OS command injection, XXE injection and NoSQL injection, which start with Apprentice-level labs, and server-side template injection, whose labs start at Practitioner level ([all labs](https://portswigger.net/web-security/all-labs)).

## 7.7 The fixes in general

- **Avoid the interpreter.** Use a library instead of a shell command: Python's `socket.getaddrinfo` instead of `getent`, an image library instead of a command-line tool.
- **If you must run a program, never use a shell.** Pass arguments as a list (`subprocess.run([...])` in Python, `execFile` in Node.js, `ProcessBuilder` in Java) and validate inputs against strict allowlists. Put `--` before user-supplied arguments when the program supports it.
- **Templates are code. Never build them from user input.** Pass input as variables. If users must author templates, use a sandboxed engine and treat it as a high-risk feature.
- **Turn off DTDs** in XML parsers, or use a hardened library such as defusedxml in Python. The OWASP XXE Prevention Cheat Sheet gives settings for Java, .NET, PHP and others ([OWASP cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html)).
- **Validate types** before they reach a NoSQL query, and reject objects where you expect strings.

## 7.8 Exercises

1. In the lab, find two more separators besides `;` that inject a command into `/lookup` in the vulnerable version. Confirm the fixed version rejects them.
2. Explain why the regular expression in the fixed `/lookup` handler alone would not be enough if the code still used `shell=True` with string concatenation. (Hint: think about future changes and other inputs.)
3. Send `{{7*'7'}}` to the vulnerable `/greet` endpoint. What does the result tell you about the engine?
4. Write a JSON login body that would exploit a MongoDB query built as `db.users.findOne({username: req.body.username, password: req.body.password})`. Then write the two lines of validation that stop it.
5. An application accepts `.docx` uploads and extracts the document title. Why is it a candidate for XXE, and how would you test it in your lab?
