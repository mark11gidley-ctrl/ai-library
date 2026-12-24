# Appendix B: Glossary


**AAA** — Authentication, authorisation and accounting: proving who you are, deciding what you may do, and recording what you did.

**ABAC** — Attribute-based access control: access decisions computed from attributes of the user, resource, action and context.

**AEAD** — Authenticated encryption with associated data, such as AES-GCM or ChaCha20-Poly1305: encryption that also detects tampering.

**AES** — Advanced Encryption Standard, the dominant symmetric block cipher (128-bit blocks, 128/192/256-bit keys).

**ALE** — Annualised loss expectancy: single loss expectancy multiplied by annual rate of occurrence.

**APT** — Advanced persistent threat: a well-resourced, patient attacker, usually state-linked.

**ARP** — Address Resolution Protocol, which maps IPv4 addresses to MAC addresses on a local network; spoofing it enables interception.

**ASLR** — Address space layout randomisation: placing code and data at unpredictable memory addresses to frustrate exploits.

**Asymmetric cryptography** — Cryptography using a key pair: a public key that can be shared and a private key that must be kept secret.

**ATT&CK** — MITRE’s knowledge base of adversary tactics, techniques and procedures observed in real attacks.

**Attack surface** — Everything an attacker could try to interact with: services, interfaces, people, suppliers.

**BEC** — Business email compromise: fraud using a real or impersonated business email account, usually to redirect payments.

**Botnet** — A network of compromised devices controlled by one operator.

**CA** — Certificate authority: an organisation that signs certificates binding public keys to identities.

**CIA triad** — Confidentiality, integrity and availability, the three core properties security protects.

**CIDR** — Classless inter-domain routing notation for networks, such as 192.168.1.0/24.

**CIS Controls** — A prioritised set of safeguards from the Center for Internet Security; version 8.1 has 18 controls.

**CSPM** — Cloud security posture management: tools that continuously check cloud configurations against policy.

**CSRF** — Cross-site request forgery: tricking a logged-in user’s browser into sending an unwanted request.

**CVD** — Coordinated vulnerability disclosure: reporting a flaw privately and giving the owner time to fix it before publication.

**CVE** — Common Vulnerabilities and Exposures: a public identifier for a specific vulnerability.

**CVSS** — Common Vulnerability Scoring System: a 0–10 severity score for vulnerabilities.

**DDoS** — Distributed denial of service: overwhelming a service with traffic from many sources.

**Defence in depth** — Layering independent controls so that one failure does not lead to compromise.

**DKIM** — DomainKeys Identified Mail: a cryptographic signature on email from the signing domain.

**DLP** — Data loss prevention: tools and processes that detect and block sensitive data leaving the organisation.

**DMARC** — Domain-based Message Authentication, Reporting and Conformance: a policy tying SPF and DKIM to the visible From domain.

**DNS** — Domain Name System: translates names into IP addresses and other records.

**EDR** — Endpoint detection and response: agents that record endpoint activity, detect malicious behaviour and allow response actions.

**Envelope encryption** — Encrypting data with a data key, then encrypting that data key with a master key held in a key management service.

**EPSS** — Exploit Prediction Scoring System: the estimated probability that a vulnerability will be exploited in the next 30 days.

**Exploit** — Code or a technique that takes advantage of a vulnerability.

**FIDO2** — Standards (WebAuthn and CTAP) for phishing-resistant authentication with public-key credentials, including passkeys.

**FIM** — File integrity monitoring: detecting changes to important files by comparing hashes or attributes against a baseline.

**Firewall** — A device or software that allows or blocks traffic according to rules.

**Hash function** — A function producing a fixed-size digest from any input, designed so that collisions and preimages are infeasible to find.

**HMAC** — Hash-based message authentication code: a keyed hash proving integrity and authenticity.

**IAM** — Identity and access management: the policies and systems controlling who can access what.

**IDOR** — Insecure direct object reference: accessing another user’s data by changing an identifier the server does not check.

**Incident** — An event that actually or potentially harms the confidentiality, integrity or availability of systems or data.

**Indicator of compromise (IOC)** — An artefact such as a hash, IP address or domain associated with malicious activity.

**ISMS** — Information security management system: the managed set of policies and processes certified under ISO/IEC 27001.

**JWT** — JSON Web Token: a signed token carrying claims, widely used for API authentication.

**KDF** — Key derivation function, such as Argon2id or PBKDF2, which turns a password into a key or a slow-to-crack hash.

**KEV** — CISA’s Known Exploited Vulnerabilities catalogue.

**Kill chain** — Lockheed Martin’s seven-stage model of an intrusion, from reconnaissance to actions on objectives.

**Lateral movement** — An attacker moving from one compromised system to others in the same environment.

**Least privilege** — Giving each user and process only the access it needs, for only as long as it needs it.

**Malware** — Malicious software, including viruses, worms, trojans, ransomware, infostealers and wipers.

**MFA** — Multi-factor authentication: requiring two or more different kinds of evidence of identity.

**MITM** — Machine-in-the-middle (or man-in-the-middle): an attacker intercepting and possibly altering traffic between two parties.

**NAT** — Network address translation: rewriting addresses as traffic crosses a router, typically so many private addresses share one public address.

**NIST CSF** — The NIST Cybersecurity Framework; version 2.0 has six functions: Govern, Identify, Protect, Detect, Respond, Recover.

**Nonce** — A number used once; reusing a nonce with the same key breaks many encryption modes, including GCM.

**OWASP** — The Open Worldwide Application Security Project, publisher of the Top 10 web application risks.

**PAM** — Privileged access management: controls on administrator accounts such as vaulting, just-in-time access and session recording.

**Passkey** — A FIDO2 credential stored on a device or synced by a password manager, used instead of a password and resistant to phishing.

**Patch** — A software update that fixes a vulnerability or bug.

**Phishing** — Deceptive messages that trick people into revealing credentials, running malware or making payments.

**PKI** — Public key infrastructure: the CAs, certificates and processes that make public keys trustworthy.

**Post-quantum cryptography (PQC)** — Algorithms believed secure against quantum computers, such as ML-KEM (FIPS 203) and ML-DSA (FIPS 204).

**Ransomware** — Malware that encrypts data and demands payment, often combined with data theft and extortion.

**RBAC** — Role-based access control: permissions granted to roles, and roles assigned to users.

**Risk** — The combination of the likelihood of a threat exploiting a vulnerability and the impact if it does.

**RPO / RTO** — Recovery point objective (how much data loss is tolerable) and recovery time objective (how long an outage is tolerable).

**Salt** — A random value stored with a password hash so that identical passwords produce different hashes.

**SBOM** — Software bill of materials: a list of the components and versions inside a piece of software.

**Segmentation** — Dividing a network into zones with controlled traffic between them.

**SIEM** — Security information and event management: a platform that collects, stores, searches and correlates logs.

**Sigma** — A generic, vendor-neutral format for writing log detection rules.

**SOAR** — Security orchestration, automation and response: platforms that run playbooks automating investigation and response.

**SOC** — Security operations centre: the team that monitors, triages and responds to alerts.

**Social engineering** — Manipulating people into weakening security, using levers such as authority, urgency and fear.

**SPF** — Sender Policy Framework: a DNS record listing the servers allowed to send email for a domain.

**SQL injection** — Inserting attacker-controlled input into a database query so that it is executed as code.

**SSRF** — Server-side request forgery: making a server send requests to destinations the attacker chooses, often internal ones.

**STRIDE** — A threat-modelling mnemonic: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege.

**Supply-chain attack** — Compromising a target through a supplier, dependency or update mechanism it trusts.

**Symmetric cryptography** — Cryptography in which the same secret key encrypts and decrypts.

**TCP** — Transmission Control Protocol: reliable, ordered, connection-oriented transport, set up with a three-way handshake.

**Threat** — Anything that could cause harm by exploiting a vulnerability: an actor, an event or a circumstance.

**Threat model** — A structured description of what you are protecting, from whom, how it could be attacked and what you will do about it.

**TLS** — Transport Layer Security: the protocol that encrypts and authenticates connections such as HTTPS; version 1.3 is current.

**TOTP** — Time-based one-time password (RFC 6238): six-digit codes computed from a shared secret and the current time.

**Vulnerability** — A weakness that a threat could exploit.

**XSS** — Cross-site scripting: injecting script into a page so that it runs in other users’ browsers.

**Zero-day** — A vulnerability exploited before a fix is available.

**Zero trust** — An architecture in which no request is trusted because of network location; every access is authenticated, authorised and continuously evaluated.
