# Appendix E: How the code was checked


## Environment

All code ran on 2026-12-23 on Linux (kernel 6.18, glibc 2.39) with Python 3.13.18 and SQLite 3.45.1, in a fresh virtual environment with these packages: Flask 3.1.3, Werkzeug 3.1.9, Jinja2 3.1.6, MarkupSafe 3.0.4, itsdangerous 2.2.0, PyJWT 2.15.1, lxml 6.2.1, defusedxml 0.7.1, requests 2.34.2 and pytest 9.2.0. The `getent` command used by the Chapter 7 lab is part of glibc on Linux; on macOS or Windows, run that lab inside a Linux virtual machine or container.

## What ran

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

## What did not run

- Shell commands that need Burp Suite running as a proxy, or Docker images of Juice Shop and DVWA, are marked `# not run`. The virtual-environment setup commands in Section 3.2 were run, in the form shown, to create the test environment. The Docker commands come from each project's official documentation, cited where they appear.
- JavaScript, HTML and GraphQL examples that need a browser or a third-party API are marked `not run`.
- Short fragments in other languages (Node.js, Java, PHP) in Section 6.7 are marked `not run`; they show the standard parameterized-query API of each platform.
- Blocks in `http`, `sql`, `xml`, `text`, `markdown` and `json` format are illustrations of messages, queries and reports, not programs.

## Practice-target walkthroughs

Descriptions of Juice Shop, DVWA and Web Security Academy exercises are based on each project's own documentation and were not replayed against running instances while this book was written. Training apps change between releases; if a detail differs, the project's current documentation wins.
