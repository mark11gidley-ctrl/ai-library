# Chapter 8: Cloud and container security basics


Most new systems are built in the cloud, on platforms such as Amazon Web Services (AWS), Microsoft Azure and Google Cloud, and packaged in containers. The cloud does not make security someone else’s problem. It changes which problems are yours, makes some old ones disappear, and introduces new ones, above all misconfiguration and identity mistakes that can expose data to the whole internet in a single click. This chapter covers the essentials.

## 8.1 Service models and the shared responsibility model

Cloud services come in three main models:

- **Infrastructure as a service (IaaS)**: virtual machines, networks and storage. You manage everything from the operating system up. Examples: AWS EC2, Azure Virtual Machines, Google Compute Engine.
- **Platform as a service (PaaS)**: the provider runs the operating system and runtime; you deploy code or use managed services such as databases. Examples: managed databases, serverless functions, app hosting platforms.
- **Software as a service (SaaS)**: complete applications delivered over the web. Examples: Microsoft 365, Google Workspace, Salesforce, Slack.

Every provider publishes a **shared responsibility model** that divides security duties between provider and customer. The short version: the provider is responsible for security *of* the cloud; you are responsible for security *in* the cloud.

| Responsibility | IaaS | PaaS | SaaS |
| --- | --- | --- | --- |
| Physical data centres, hardware, hypervisor | Provider | Provider | Provider |
| Operating system patching | **Customer** | Provider | Provider |
| Runtime, middleware | **Customer** | Provider | Provider |
| Application code | **Customer** | **Customer** | Provider |
| Network rules and firewall configuration | **Customer** | Shared | Provider |
| Identity and access: who may do what | **Customer** | **Customer** | **Customer** |
| Data classification, protection and backups | **Customer** | **Customer** | **Customer** |
| Configuration of the service’s security settings | **Customer** | **Customer** | **Customer** |

The bottom three rows never move to the provider. Whatever model you use, you decide who has access, what data goes in, and how the service is configured, and most cloud breaches happen in exactly those rows. Provider infrastructure failures that expose customer data are rare; customer misconfigurations are routine.

## 8.2 Identity is the control plane

In a traditional data centre, an attacker who wanted to delete your servers had to get into the building or the network. In the cloud, everything, from creating servers to deleting backups, is an API call authorised by an identity. Whoever holds a powerful cloud credential effectively owns the environment, from anywhere in the world. Cloud IAM is therefore the most important cloud security control.

The key concepts are similar across providers:

- **Users** for people, ideally federated from the company’s identity provider through SSO rather than created as separate cloud accounts.
- **Roles** (AWS IAM roles, Azure managed identities, Google service accounts) for workloads. A virtual machine, function or build pipeline assumes a role and receives **temporary credentials** that expire automatically, so no long-lived secret needs to be stored.
- **Policies**: documents that grant permissions. An AWS policy lists statements, each with an effect (Allow or Deny), actions (such as `s3:GetObject`), resources and optional conditions.
- **The root or owner account**: the account created when the cloud account was opened, with unlimited power. Lock it with phishing-resistant MFA, remove any access keys, and never use it for daily work.

Over-broad policies are the most common cloud IAM mistake. A developer in a hurry grants `"Action": "*"` and `"Resource": "*"` to make an error go away, and a single leaked key can then do anything. Policy review can be automated. This small linter flags the most dangerous patterns in AWS-style policy documents:

```python
"""Flag risky statements in an AWS-style IAM policy document."""
import json, sys

def findings(policy):
    for i, st in enumerate(policy.get("Statement", [])):
        if st.get("Effect") != "Allow":
            continue
        actions = st.get("Action", [])
        actions = [actions] if isinstance(actions, str) else actions
        resources = st.get("Resource", [])
        resources = [resources] if isinstance(resources, str) else resources
        principal = st.get("Principal")
        if any(a == "*" or a.endswith(":*") for a in actions):
            yield i, "wildcard action: " + ", ".join(a for a in actions if a.endswith("*"))
        if "*" in resources:
            yield i, "applies to every resource ('*')"
        if principal in ("*", {"AWS": "*"}) and "Condition" not in st:
            yield i, "public principal with no condition: anyone on the internet"

policy = json.load(open(sys.argv[1]))
problems = list(findings(policy))
for idx, msg in problems:
    print(f"statement {idx}: {msg}")
print(f"{len(problems)} finding(s)")
```

A risky policy, `bad_policy.json`, grants full storage access everywhere and makes a bucket of customer exports world-readable:

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow", "Action": "s3:*", "Resource": "*"},
    {"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
     "Resource": "arn:aws:s3:::bakery-customer-exports/*"}
  ]
}
```

A least-privilege policy, `good_policy.json`, lets an upload service read and write only one folder of one bucket:

```text
{
  "Version": "2012-10-17",
  "Statement": [
    {"Effect": "Allow",
     "Action": ["s3:GetObject", "s3:PutObject"],
     "Resource": "arn:aws:s3:::bakery-order-uploads/incoming/*"}
  ]
}
```

```console
$ python3 policy_lint.py bad_policy.json
statement 0: wildcard action: s3:*
statement 0: applies to every resource ('*')
statement 1: public principal with no condition: anyone on the internet
3 finding(s)
$ python3 policy_lint.py good_policy.json
0 finding(s)
```

Real tools go much further: AWS IAM Access Analyzer, for example, reasons mathematically about policies to report which resources are reachable from outside your account, and every provider can suggest tighter policies based on which permissions an identity has actually used.

## 8.3 Misconfiguration: the leading cloud risk

The cloud makes it easy to create resources, and equally easy to create them insecurely. The most common and damaging misconfigurations are:

| Misconfiguration | Consequence | Prevention |
| --- | --- | --- |
| Storage bucket or blob container readable by the public | Data exposed to anyone who finds the URL; automated scanners look constantly | Account-level “block public access” settings; deny-by-default policies; alerts on any public resource |
| Security group or firewall rule allowing `0.0.0.0/0` to SSH, RDP or a database | Brute-force attacks and exploitation within minutes | Restrict management ports to known addresses or remove them in favour of managed access services |
| Databases or search clusters exposed with no authentication | Data theft, ransom notes left in the database | Private networking only; authentication always on |
| Logging disabled | No record of what an attacker did | Turn on audit logging for every account and region, stored in a separate, locked-down account |
| Long-lived access keys for people or workloads | Keys leak through code, laptops and logs | SSO for people; roles and temporary credentials for workloads |
| Snapshots and backups shared publicly or with the wrong account | Full copies of disks exposed | Review sharing; encrypt with customer-managed keys |

Because cloud environments change constantly, organisations monitor configuration continuously with **cloud security posture management (CSPM)** tools, which compare every resource against benchmarks such as the CIS Benchmarks for each provider and alert on drift. Providers offer built-in versions, such as AWS Security Hub, Microsoft Defender for Cloud and Google Security Command Center. Broader **cloud-native application protection platforms (CNAPP)** combine posture management with workload, container and identity protection.

The strongest preventive control is to make the secure configuration the only possible one. Organisation-wide guardrails, such as AWS service control policies and Azure Policy, can forbid public buckets, unencrypted storage or disabling logs in every account, whatever an individual administrator tries.

## 8.4 Secrets management

Applications need secrets: database passwords, API keys, signing keys. The classic mistake is putting them in source code, configuration files or container images, where they are copied to every developer laptop, build server and code repository. Attackers run bots that scan public code repositories for credentials, and leaked cloud keys are typically abused within minutes.

The fix has three parts:

1. **Do not have the secret at all** where possible: use roles and temporary credentials, and workload identity federation for build pipelines (Section 5.10).
2. **Store the rest in a secrets manager**, such as AWS Secrets Manager, Azure Key Vault, Google Secret Manager or HashiCorp Vault, which encrypts them, controls and logs access, and can rotate them automatically. Applications fetch secrets at runtime or receive them as environment variables.
3. **Scan for leaks** before they happen, with pre-commit hooks and repository scanning, and rotate any secret that is ever exposed.

Scanning works by looking for patterns that secrets follow. This simple scanner checks a folder:

```python
"""Scan files for things that look like leaked secrets."""
import re, sys, pathlib

PATTERNS = {
    "AWS access key ID": re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b"),
    "Private key block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "Generic assignment": re.compile(r"(?i)(password|secret|api_key|token)\w*\s*=\s*['\"][^'\"]{8,}['\"]"),
}

hits = 0
for path in pathlib.Path(sys.argv[1]).rglob("*"):
    if not path.is_file():
        continue
    for lineno, line in enumerate(path.read_text(errors="ignore").splitlines(), 1):
        for name, pattern in PATTERNS.items():
            if pattern.search(line):
                hits += 1
                print(f"{path}:{lineno}: {name}")
print(f"{hits} possible secret(s) found")
```

Test it on a small project with one bad file, `repo/deploy.py`, which uses the example key that appears in AWS’s own documentation:

```text
import boto3
# TODO move to env vars
AWS_KEY = "AKIAIOSFODNN7EXAMPLE"
db_password = "Bakery-Prod-2026!"
```

and one good file, `repo/config/settings.py`:

```text
import os
DB_PASSWORD = os.environ["DB_PASSWORD"]   # read at runtime, never committed
```

```console
$ python3 secret_scan.py repo
repo/deploy.py:3: AWS access key ID
repo/deploy.py:4: Generic assignment
2 possible secret(s) found
```

The good file passes because it holds no secret, only an instruction to read one at runtime. Production scanners such as Gitleaks, TruffleHog and the secret scanning built into code hosting platforms know hundreds of credential formats and can check with the issuing service whether a found key is live. Remember that deleting a secret in a later commit does not remove it from the repository’s history; once committed, rotate it.

## 8.5 Cloud networking and logging

Cloud networks follow the principles of Chapter 3 with different names. A **virtual private cloud (VPC)** or virtual network is your isolated network inside the provider. Subnets can be public (with a route to the internet) or private. **Security groups** act as stateful firewalls attached to individual resources, and network access control lists filter traffic at subnet level. Good practice keeps databases and internal services in private subnets with no inbound internet route, exposes only load balancers publicly, uses private endpoints to reach provider services without crossing the internet, and replaces SSH and RDP exposure with managed access services such as AWS Systems Manager Session Manager or Azure Bastion.

Every provider records API activity: **AWS CloudTrail**, **Azure Activity Log** and **Google Cloud Audit Logs**. These logs show who created, changed or deleted what, from where, and they are the foundation of cloud detection and investigation. Turn them on everywhere, send them to a separate security account the production administrators cannot modify, and alert on high-risk events such as root account use, logging being disabled, new access keys, and policies being made public.

## 8.6 Containers

A **container** packages an application with its libraries into an image that runs the same way anywhere, isolated from other containers by kernel features (namespaces and control groups) rather than by a separate operating system as with virtual machines. Containers share the host’s kernel, which makes them light and fast, and also means the isolation is weaker than a virtual machine’s: a kernel vulnerability or a dangerous configuration can let code escape to the host.

Container security has two halves: what goes into the image, and how it runs.

**Build secure images:**

- Start from a small, maintained, pinned base image, so there is less software to be vulnerable.
- Scan images for known vulnerabilities in the build pipeline (tools include Trivy and Grype) and rebuild regularly to pick up patches.
- Never put secrets in images; anyone who can pull the image can extract them from its layers.
- Run as a non-root user.
- Sign images and allow only signed images from trusted registries to run.

Here is a minimal Dockerfile that follows these rules:

```text
# Pin the base image to a specific, minimal version
FROM python:3.13-alpine3.20

# Create an unprivileged user instead of running as root
RUN adduser -D -u 10001 appuser
WORKDIR /app
COPY --chown=root:root app.py .

USER appuser
CMD ["python", "app.py"]
```

The application, `app.py`, reports who it runs as and tries to tamper with a system file:

```python
import os
print("running as uid", os.getuid())
try:
    open("/etc/hacked", "w").write("x")
    print("wrote to /etc: filesystem is writable")
except OSError as e:
    print("cannot write to /etc:", e.strerror)
```

**Run containers with least privilege.** Compare three ways of running the same image:

```console
$ docker build -q -t bakery-app:1.0 .
$ docker run --rm bakery-app:1.0
running as uid 10001
cannot write to /etc: Permission denied
$ docker run --rm --user 0 bakery-app:1.0
running as uid 0
wrote to /etc: filesystem is writable
$ docker run --rm --read-only --cap-drop ALL --security-opt no-new-privileges bakery-app:1.0
running as uid 10001
cannot write to /etc: Read-only file system
```

The default run uses the image’s unprivileged user. Overriding it with `--user 0` shows what happens with the root default most images still use: a compromised application could modify the container’s files. The hardened run adds a read-only root filesystem, drops all Linux capabilities and blocks privilege escalation through setuid programs (Section 6.2). Never run containers with `--privileged` or mount the Docker socket into them, because either gives the container control of the host.

## 8.7 Kubernetes and serverless in brief

**Kubernetes** orchestrates containers across clusters of machines, and it has a large attack surface of its own. Its API server is the control plane, so it must not be exposed to the internet without strong authentication. Its **role-based access control** must follow least privilege, especially for service accounts used by workloads. **Network policies** should restrict which pods may talk to which, since by default every pod can reach every other. **Pod security standards** should forbid privileged containers and running as root. Secrets stored in Kubernetes are only base64-encoded by default (Section 4.11) unless encryption at rest is enabled. Managed Kubernetes services handle some of this, but configuration is still the customer’s job.

**Serverless** functions (AWS Lambda, Azure Functions, Google Cloud Functions) remove server management entirely: you supply code, and the provider runs it on demand. The provider patches the operating system, and functions are short-lived, which removes some attacks. What remains is the application’s own security (injection works just as well against a function) and above all its permissions: give each function its own narrowly scoped role, because a function with an administrator role is an administrator key waiting to be abused through any bug in its code.

## 8.8 SaaS security

Organisations use dozens or hundreds of SaaS applications, each holding company data. The customer’s share of responsibility is identity, configuration and data, and attackers exploit all three. In 2024, for example, attackers used credentials stolen by information-stealing malware to log in to customer accounts on a major cloud data platform and extract data from many organisations; the accounts lacked MFA, and some credentials were years old. The platform itself was not breached; its customers’ logins were.

The essentials for SaaS:

- put every SaaS application behind SSO with phishing-resistant MFA, and disable local logins that bypass it;
- review sharing settings, especially public links and external sharing;
- control which third-party applications users can connect with OAuth (Section 5.6), since a malicious app with mailbox access needs no password;
- keep an inventory of SaaS in use, including shadow IT discovered through network or expense data;
- export audit logs to your own monitoring.

**SaaS security posture management (SSPM)** tools automate configuration checks across many SaaS applications.

## 8.9 Infrastructure as code

Modern cloud environments are increasingly defined in code, using tools such as Terraform, OpenTofu, AWS CloudFormation and Pulumi. **Infrastructure as code (IaC)** is a large security win: configurations are reviewed like code, versioned, repeatable and testable. Scanners such as Checkov and Trivy can check IaC templates for misconfigurations, such as a public bucket or an open security group, before anything is deployed, shifting cloud security left in exactly the way Section 7.13 described for application code. IaC also helps recovery: an environment destroyed by an attacker can be rebuilt from its definitions, as long as those definitions and the state files that track them are themselves protected, since they often contain sensitive details.

## 8.10 Worked example: securing a new cloud account

The bakery is moving its order system to a new AWS account. Before any application is deployed, a short baseline is applied. The same steps translate directly to Azure and Google Cloud.

| Step | Action | Principle |
| --- | --- | --- |
| 1 | Secure the root user: phishing-resistant MFA, no access keys, contact details current; then stop using it | Protect the most powerful identity |
| 2 | Connect the company identity provider; staff log in through SSO with MFA and receive roles, not long-lived keys | Identity as the control plane |
| 3 | Create separate accounts for production, development and security logging, governed by an organisation with guardrail policies | Segmentation and least common mechanism |
| 4 | Enable account-wide blocking of public storage access and default encryption | Secure by default |
| 5 | Turn on CloudTrail in all regions, delivered to the locked logging account; enable the threat detection service | Accounting; detection |
| 6 | Enable the posture management service against the CIS AWS Foundations Benchmark and fix findings | Continuous configuration checking |
| 7 | Design the network: databases in private subnets, only a load balancer public, no SSH from the internet | Minimal attack surface |
| 8 | Give the application its own role with permissions for only its bucket and database, checked with the policy linter and Access Analyzer | Least privilege |
| 9 | Store the database password in Secrets Manager with rotation; add secret scanning to the code repository | No secrets in code |
| 10 | Define everything in Terraform, scanned with Checkov in the pipeline | Infrastructure as code; shift left |
| 11 | Back up the database to a separate account with deletion protection, and test a restore | Recovery from compromise |
| 12 | Set billing alerts | Unexpected spend often signals stolen credentials used for cryptocurrency mining |

That last step surprises many people, but a sudden jump in compute spending is one of the most common signs of a compromised cloud account.

## Exercises

1. For each of these incidents, say whether the provider or the customer was responsible under the shared responsibility model: (a) an unpatched operating system on a virtual machine; (b) a public storage bucket; (c) a failed power supply in the provider’s data centre; (d) a SaaS user who shared a confidential folder publicly.
2. Explain why temporary credentials from roles are safer than long-lived access keys, and name a situation where each is used.
3. Write a least-privilege policy for a function that only needs to read objects under `reports/` in a bucket called `bakery-analytics`. Check it with `policy_lint.py`.
4. Extend `policy_lint.py` to flag statements that allow `iam:PassRole` or `iam:*`, and explain why permissions to manage permissions are especially dangerous.
5. Add a pattern to `secret_scan.py` for Slack tokens (which start with `xoxb-` or `xoxp-`), and create a test file to prove it works. Why does a pattern-based scanner produce false positives?
6. A developer accidentally commits an access key to a public repository and deletes it in the next commit five minutes later. List what must happen next, in order.
7. Run the container from Section 8.6 and try to install a package with `apk add curl` in the default and hardened modes. Explain the results.
8. Describe three ways Kubernetes defaults differ from a least-privilege configuration, and the setting that fixes each.

## Key takeaways

- The provider secures the cloud; you secure what you put in it. Identity, configuration and data are always the customer’s job.
- Cloud identity is the control plane: federate people through SSO, give workloads roles with temporary credentials, and keep policies least-privilege.
- Misconfiguration is the leading cloud risk; prevent it with guardrails and secure defaults, and detect it with continuous posture management.
- Keep secrets out of code and images; use secrets managers, scan for leaks and rotate anything exposed.
- Turn on cloud audit logs everywhere and protect them in a separate account.
- Build minimal, scanned, signed container images that run as non-root with read-only filesystems and no extra capabilities.
- Infrastructure as code makes cloud configuration reviewable, testable and recoverable.
