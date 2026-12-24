# Appendix E: Testing record


Every command and program in this book was run before publication, and the outputs shown are copied from those runs.

## Environment

- Ubuntu 24.04 LTS (Linux, x86-64)
- Python 3.13.18 in a virtual environment
- `cryptography` 50.0.1 and `argon2-cffi` 25.1.0
- OpenSSL 3.0.13
- Docker 29.10.2
- nftables, run inside an isolated network namespace

## What was run

- Chapter 3: subnet calculator, local port checker and listener, and the nftables ruleset (syntax-checked with `nft -c` and loaded inside an unprivileged network namespace, so the test machine’s own firewall was untouched).
- Chapter 4: hashing, password hashing with Argon2id, AES-GCM, the ECB pattern demonstration, HMAC, Ed25519 signatures, X25519 key exchange, randomness, envelope encryption, and a private CA built with OpenSSL.
- Chapter 5: password entropy estimates, TOTP (checked against the RFC 6238 test vectors), JWT signing and verification, the k-anonymity hash prefix lookup (prefix computed locally), and RBAC checks.
- Chapter 6: the failed-login log analyser and the file integrity monitor.
- Chapter 7: vulnerable and fixed versions of the SQL injection, XSS escaping, IDOR, SSRF and path traversal examples, and the security-headers server, all on 127.0.0.1.
- Chapter 8: the IAM policy linter, the secrets scanner, and a hardened container built and run with Docker.
- Chapters 9 to 12: the attack timeline, phishing email checker, risk register and password-spray detector.
- Appendix A: every solution program, with the outputs shown.
- Appendix C: the OWASP Juice Shop container, started with the command shown and reached at `http://127.0.0.1:3000` (published on 127.0.0.1 only).

## What was not run, and why

- No request was sent to the Have I Been Pwned API; Section 5.3’s example computes the hash prefix locally and shows what would be sent.
- TOTP codes for the current time differ on every run; the book checks its code against the fixed RFC 6238 test times instead.
- Cloud IAM policies were checked with the book’s own linter on local JSON files, not deployed to real cloud accounts; cloud services named in Chapter 8 are described from their providers’ documentation.
- Windows and macOS features (for example Windows event logs, BitLocker and FileVault) are described, not demonstrated, because the test machine runs Linux.
- Nothing was ever run against a system other than the test machine itself.
