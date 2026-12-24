# Appendix B: Web testing checklist


Use this as a reminder, not a script. Every item applies only to systems you are authorized to test, within the scope and rules you have been given. WSTG identifiers point to the matching section of the OWASP Web Security Testing Guide v4.2.

## Before testing

- [ ] Written authorization or program policy read in full; scope, exclusions and banned techniques noted (Chapters 1 and 17)
- [ ] Burp scope set and in-scope filter on (Chapter 4)
- [ ] At least two test accounts per role created
- [ ] Rate limits and identifying headers required by the program configured

## Mapping (WSTG-INFO)

- [ ] Features, roles and entry points listed (Chapter 5)
- [ ] JavaScript bundles searched for routes and API paths
- [ ] `robots.txt`, `sitemap.xml`, `/.well-known/security.txt` and API documentation checked
- [ ] Technology stack fingerprinted

## Injection (WSTG-INPV)

- [ ] SQL: quotes, boolean pairs and time delays in every parameter that may reach a database (Chapter 6)
- [ ] OS commands: separators and time delays where the app may call system tools (Chapter 7)
- [ ] Templates: `{{7*7}}` and other engines' syntax in reflected fields (Chapter 7)
- [ ] XML: external entities in XML bodies, SVG and Office uploads (Chapter 7)
- [ ] NoSQL: operator objects in JSON and form parameters (Chapter 7)

## Cross-site scripting (WSTG-INPV, WSTG-CLNT)

- [ ] Canary string traced to every output context (Chapter 8)
- [ ] Context-specific payloads tested; stored inputs checked where others view them
- [ ] Front-end JavaScript reviewed for DOM sources reaching sinks
- [ ] Content Security Policy present and strict

## Access control (WSTG-ATHZ)

- [ ] Every request replayed with a lower-privileged and an anonymous session (Chapter 9)
- [ ] Object IDs swapped between accounts in paths, queries, bodies and headers
- [ ] Hidden admin and older API paths tried directly
- [ ] Extra fields (`role`, `isAdmin`, `balance`) sent in create and update requests
- [ ] File paths tested for traversal (Chapter 13)

## Authentication and sessions (WSTG-ATHN, WSTG-SESS)

- [ ] Login, registration and reset responses compared for user enumeration (Chapter 10)
- [ ] Gentle check for rate limiting on login, reset and MFA code entry
- [ ] Reset tokens checked for predictability, expiry, single use and `Host` header use
- [ ] Session ID changes at login; logout and password change end sessions
- [ ] Cookie flags: `HttpOnly`, `Secure`, `SameSite`
- [ ] JWTs: signature verified, `alg` pinned, key strength, `exp` enforced

## Cross-site and cross-origin (WSTG-SESS, WSTG-CLNT)

- [ ] State-changing requests checked for CSRF tokens and `SameSite` cookies (Chapter 11)
- [ ] `Origin` header varied to test CORS responses
- [ ] Framing protection on sensitive pages

## Server-side requests and files

- [ ] Every URL-taking feature tested for SSRF against a lab listener (Chapter 12)
- [ ] Upload features tested for type, name, path and size handling (Chapter 13)
- [ ] Archive imports tested for zip slip

## Configuration, components and errors (WSTG-CONF, WSTG-ERRH, WSTG-CRYP)

- [ ] Exposed files, debug pages, default credentials and directory listings (Chapter 14)
- [ ] Security headers and TLS settings
- [ ] Component versions noted and only reported with proven impact
- [ ] Malformed input and missing fields sent to find error leaks and fail-open logic
- [ ] Serialized objects in cookies or parameters identified

## Logic and APIs (WSTG-BUSL, WSTG-APIT)

- [ ] Prices, quantities, discounts and workflow steps manipulated (Chapter 15)
- [ ] Limit-overrun races tested with small parallel batches on your own accounts
- [ ] API responses inspected for excess fields; page sizes and resource limits tested (Chapter 16)
- [ ] GraphQL introspection, per-field authorization and batching checked

## Reporting

- [ ] One report per flaw, with reproduction steps, raw requests, impact and fix (Chapter 18)
- [ ] Data accessed listed; saved data deleted after resolution
