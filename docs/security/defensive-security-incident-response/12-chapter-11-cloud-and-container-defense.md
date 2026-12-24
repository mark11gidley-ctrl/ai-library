# Chapter 11. Cloud and Container Defense


Cloud platforms change the shape of defense. There is no network perimeter you own, every change is an API call, and a single leaked key or misconfigured storage bucket can expose everything. The good news is that the cloud also gives defenders things they rarely had on premises: complete audit logs of every action, configuration you can scan as code, and the ability to rebuild systems from scratch in minutes. This chapter covers the shared responsibility model, identity, logging and detection, configuration scanning, and containers and Kubernetes, with worked examples on AWS-style data. The same ideas apply to Azure and Google Cloud under different names.

The Terraform files and Kubernetes manifests in this chapter were scanned with Checkov 3.4 on the test machine, and the CloudTrail triage script was run on sample records in CloudTrail's format. Nothing was deployed to a real cloud account.

## 11.1 Shared responsibility

The provider secures the cloud itself: data centres, hardware, the hypervisor and the managed services' internals. You secure what you put in it and how you configure it. Where the line falls depends on the service:

| You manage | IaaS (virtual machines) | PaaS (managed databases, functions) | SaaS (email, office suites) |
| --- | --- | --- | --- |
| Data and access to it | Yes | Yes | Yes |
| Identities and permissions | Yes | Yes | Yes |
| Application code and configuration | Yes | Yes | Configuration only |
| Operating system and patching | Yes | No | No |
| Network controls | Yes | Partly | No |

Two rows never move: **your data** and **your identities** are always your responsibility. Most cloud breaches come from those two rows, through stolen credentials, over-permissive access and storage exposed to the internet, not from flaws in the provider.

## 11.2 Identity is the perimeter

In the cloud, whoever holds valid credentials with the right permissions can do anything those permissions allow, from anywhere. Identity controls matter more than network controls.

- **Lock down the root or owner account.** Use it only for the few tasks that require it, protect it with a hardware MFA key, remove any access keys and alert on every use.
- **Use single sign-on** for people, through your identity provider (Chapter 3), with phishing-resistant MFA and short sessions. Avoid individual IAM users with passwords.
- **No long-lived access keys.** Workloads use roles: instance profiles, workload identities and OIDC federation for CI pipelines (Chapter 10) give short-lived credentials automatically. Long-lived keys leak through code, laptops and logs, and are behind a large share of cloud compromises.
- **Least privilege.** Grant specific actions on specific resources. Use the provider's access analysis tools (AWS IAM Access Analyzer, Azure's permission management features, Google's IAM Recommender) to find unused permissions and remove them.
- **Guardrails at the organisation level.** AWS Service Control Policies, Azure Policy and Google Organization Policies can forbid dangerous actions in every account regardless of local permissions: for example, no disabling of CloudTrail, no regions you do not use, no public storage.
- **Separate accounts or subscriptions** for production, development and security tooling, so a compromise in one does not reach the others. Keep logs in a dedicated security account that workload administrators cannot alter.

## 11.3 Logging and detection

Turn on the control-plane audit log everywhere, centrally, from day one:

| Provider | Control-plane audit log | Threat detection service |
| --- | --- | --- |
| AWS | CloudTrail (an organisation trail to a central, protected S3 bucket) | GuardDuty, Security Hub |
| Azure | Activity Log, plus Entra ID sign-in and audit logs | Microsoft Defender for Cloud, Sentinel |
| Google Cloud | Cloud Audit Logs (Admin Activity is always on; enable Data Access logs) | Security Command Center |

Add data-plane logs for what matters most (S3 data events or storage access logs for sensitive buckets, database audit logs), VPC or VNet **flow logs** for network visibility, and DNS query logs. Send everything to your SIEM (Chapter 6) and protect the log store with immutability and separate credentials, because attackers try to stop logging early.

High-value cloud detections:

- Root or owner account activity.
- Logging or detection disabled (`StopLogging`, `DeleteTrail`, GuardDuty detector deleted).
- New users, access keys or login profiles created by anyone other than your provisioning automation.
- Administrator policies attached, or trust policies changed so an outside account can assume a role.
- Storage made public, public access blocks removed, snapshots shared externally.
- Security groups opened to `0.0.0.0/0` on administrative ports.
- API calls from unusual locations, unusual user agents (scripting libraries rather than your tools) or Tor exit nodes.
- Bursts of `AccessDenied` errors, which often mean someone is exploring what a stolen credential can do.

## 11.4 Worked example: triaging a leaked access key

A developer accidentally committed the access key of the `ci-deployer` IAM user to a public repository. CloudTrail records every API call. A typical record looks like this:

```json
{
  "eventVersion": "1.10",
  "userIdentity": {
    "type": "IAMUser",
    "principalId": "AIDAEXAMPLECIDEPLOY01",
    "arn": "arn:aws:iam::111122223333:user/ci-deployer",
    "accountId": "111122223333",
    "userName": "ci-deployer",
    "accessKeyId": "AKIAIOSFODNN7EXAMPLE"
  },
  "eventTime": "2026-12-22T11:52:13Z",
  "eventSource": "iam.amazonaws.com",
  "eventName": "CreateUser",
  "awsRegion": "us-east-1",
  "sourceIPAddress": "185.220.101.47",
  "userAgent": "python-requests/2.32.3",
  "requestParameters": {
    "userName": "support-backup"
  },
  "responseElements": null,
  "eventType": "AwsApiCall",
  "recipientAccountId": "111122223333"
}
```

This script reads CloudTrail files, flags the high-risk patterns from Section 11.3 and prints a timeline:

```python
#!/usr/bin/env python3
"""cloudtrail_triage.py: flag high-risk AWS CloudTrail events and print a timeline.

Usage: python3 cloudtrail_triage.py cloudtrail.json [more files...]
Each file holds {"Records": [...]} as CloudTrail delivers it to S3.
"""
import json
import sys
from collections import Counter

EVASION = {"StopLogging", "DeleteTrail", "UpdateTrail", "PutEventSelectors",
           "DeleteFlowLogs", "DeleteDetector", "DisableSecurityHub"}
PERSISTENCE = {"CreateUser", "CreateLoginProfile", "CreateAccessKey", "UpdateAssumeRolePolicy"}
EXPOSURE = {"DeleteBucketPublicAccessBlock", "PutBucketPolicy", "PutBucketAcl",
            "ModifySnapshotAttribute", "ModifyDBSnapshotAttribute"}


def who(r):
    ui = r["userIdentity"]
    return "ROOT" if ui["type"] == "Root" else ui.get("userName") or ui.get("arn", "?")


def findings(r):
    name, req = r["eventName"], r.get("requestParameters") or {}
    if r["userIdentity"]["type"] == "Root":
        yield "HIGH", "root account used"
    if name == "ConsoleLogin" and (r.get("additionalEventData") or {}).get("MFAUsed") == "No" \
            and (r.get("responseElements") or {}).get("ConsoleLogin") == "Success":
        yield "MEDIUM", "console login without MFA"
    if name in EVASION:
        yield "CRITICAL", f"logging or detection disabled ({name})"
    if name in PERSISTENCE:
        target = req.get("userName", "")
        yield "HIGH", f"{name} for {target or 'self'}"
    if name in ("AttachUserPolicy", "AttachRolePolicy", "PutUserPolicy") and \
            "AdministratorAccess" in json.dumps(req):
        yield "CRITICAL", "administrator policy attached"
    if name == "AuthorizeSecurityGroupIngress" and "0.0.0.0/0" in json.dumps(req):
        yield "HIGH", "security group opened to the internet"
    if name in EXPOSURE:
        yield "HIGH", f"possible data exposure ({name})"


def main(paths):
    records = []
    for p in paths:
        with open(p) as f:
            records += json.load(f)["Records"]
    records.sort(key=lambda r: r["eventTime"])

    denied = Counter((who(r), r["sourceIPAddress"]) for r in records if r.get("errorCode") == "AccessDenied")
    for (user, ip), n in denied.items():
        if n >= 3:
            print(f"NOTE     {user} from {ip}: {n} AccessDenied errors (reconnaissance or a broken tool?)")
    print()
    for r in records:
        for level, text in findings(r):
            print(f"{r['eventTime']}  {level:<9}{who(r):<15}{r['sourceIPAddress']:<16}{text}")


if __name__ == "__main__":
    main(sys.argv[1:])
```

Running it on a day of sample records from the account:

```text
$ python3 cloudtrail_triage.py cloudtrail_sample.json
NOTE     ci-deployer from 185.220.101.47: 4 AccessDenied errors (reconnaissance or a broken tool?)

2026-12-22T09:30:05Z  MEDIUM   j.chen         203.0.113.200   console login without MFA
2026-12-22T11:52:13Z  HIGH     ci-deployer    185.220.101.47  CreateUser for support-backup
2026-12-22T11:52:40Z  CRITICAL ci-deployer    185.220.101.47  administrator policy attached
2026-12-22T11:53:02Z  HIGH     ci-deployer    185.220.101.47  CreateAccessKey for support-backup
2026-12-22T11:58:30Z  HIGH     support-backup 185.220.101.47  security group opened to the internet
2026-12-22T12:01:44Z  HIGH     support-backup 185.220.101.47  possible data exposure (DeleteBucketPublicAccessBlock)
2026-12-22T12:05:09Z  CRITICAL support-backup 185.220.101.47  logging or detection disabled (StopLogging)
2026-12-22T13:10:00Z  HIGH     ROOT           198.51.100.10   root account used
```

The story reads straight off the timeline:

1. From 11:40, `ci-deployer`'s key was used from `185.220.101.47` with a Python scripting user agent, not from the CI system's internal address. The caller tried listing buckets, users, secrets, databases and keys, and was denied several times. That is a stolen credential being explored.
2. At 11:52, the attacker created a new user, `support-backup`, gave it `AdministratorAccess` and created an access key for it. The CI user's permissions were too broad: a deployment identity should never be able to create users. The attacker now has persistence that survives rotating the leaked key.
3. Using the new user, they opened SSH to the internet, removed the public access block on the finance reports bucket and finally stopped CloudTrail logging.

Two other lines need attention but are not part of the attack: `j.chen` signed in to the console without MFA (an identity control gap to fix), and the root account was used at 13:10 from the office IP address, which should be checked with the account owner.

**Response** (Chapter 13 covers the process in depth): deactivate both access keys and the attacker's user (deactivate rather than delete at first, to preserve evidence), restart logging, restore the bucket's public access block and check its access logs for downloads, revert the security group, search CloudTrail across all regions for anything else either identity did, and only then rotate and rebuild. Finally fix the root cause: remove IAM permissions from the CI identity and move CI to OIDC so there is no long-lived key to leak.

## 11.5 Configuration as code and posture management

Most cloud environments are built with infrastructure as code (Terraform, CloudFormation, Bicep, Pulumi). That lets you check security before anything is deployed. **Checkov**, an open-source scanner, tests Terraform, CloudFormation, Kubernetes and other formats against hundreds of policies.

Here is a quick first draft of three resources: a storage bucket for finance reports, a security group for admin access and an IAM policy for an application:

```text
# A quick first draft: works, but insecure
resource "aws_s3_bucket" "reports" {
  bucket = "acme-finance-reports"
}

resource "aws_security_group" "admin" {
  name        = "admin-access"
  description = "Admin access"
  ingress {
    description = "SSH from anywhere"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_iam_policy" "app" {
  name = "app-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "*"
      Resource = "*"
    }]
  })
}
```

```text
$ checkov -d insecure --framework terraform --compact --quiet
Passed checks: 9, Failed checks: 18, Skipped checks: 0
CKV_AWS_24: "Ensure no security groups allow ingress from 0.0.0.0:0 to port 22"
CKV_AWS_286: "Ensure IAM policies does not allow privilege escalation"
CKV_AWS_290: "Ensure IAM policies does not allow write access without constraints"
CKV_AWS_288: "Ensure IAM policies does not allow data exfiltration"
CKV_AWS_62: "Ensure IAM policies that allow full "*-*" administrative privileges are not created"
CKV_AWS_289: "Ensure IAM policies does not allow permissions management / resource exposure without constraints"
CKV_AWS_287: "Ensure IAM policies does not allow credentials exposure"
CKV_AWS_63: "Ensure no IAM policies documents allow "*" as a statement's actions"
CKV_AWS_355: "Ensure no IAM policies documents allow "*" as a statement's resource for restrictable actions"
CKV2_AWS_6: "Ensure that S3 bucket has a Public Access block"
CKV2_AWS_62: "Ensure S3 buckets should have event notifications enabled"
CKV2_AWS_5: "Ensure that Security Groups are attached to another resource"
CKV_AWS_18: "Ensure the S3 bucket has access logging enabled"
CKV2_AWS_61: "Ensure that an S3 bucket has a lifecycle configuration"
CKV2_AWS_40: "Ensure AWS IAM policy does not allow full IAM privileges"
CKV_AWS_144: "Ensure that S3 bucket has cross-region replication enabled"
CKV_AWS_21: "Ensure all data stored in the S3 bucket have versioning enabled"
CKV_AWS_145: "Ensure that S3 buckets are encrypted with KMS by default"
```

The scanner caught the three serious problems (SSH open to the world, an IAM policy granting every action on every resource, and a bucket without a public access block or encryption) and a set of operational recommendations. The fixed version blocks public access, encrypts with a customer-managed key that rotates, enables versioning, restricts SSH to the VPN range and grants the application exactly two actions on its own prefix:

```text
# The same resources with secure settings
resource "aws_s3_bucket" "reports" {
  bucket = "acme-finance-reports"
}

resource "aws_s3_bucket_public_access_block" "reports" {
  bucket                  = aws_s3_bucket.reports.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "reports" {
  bucket = aws_s3_bucket.reports.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.reports.arn
    }
  }
}

resource "aws_s3_bucket_versioning" "reports" {
  bucket = aws_s3_bucket.reports.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_kms_key" "reports" {
  description         = "Key for finance reports"
  enable_key_rotation = true
}

resource "aws_security_group" "admin" {
  name        = "admin-access"
  description = "SSH from the corporate VPN range only"
  ingress {
    description = "SSH from VPN"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["10.8.0.0/16"]
  }
}

resource "aws_iam_policy" "app" {
  name = "app-policy"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid      = "ReadWriteOwnReports"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject"]
      Resource = "${aws_s3_bucket.reports.arn}/app/*"
    }]
  })
}
```

```text
$ checkov -d secure --framework terraform --compact --quiet
Passed checks: 29, Failed checks: 6, Skipped checks: 0
CKV2_AWS_62: "Ensure S3 buckets should have event notifications enabled"
CKV_AWS_18: "Ensure the S3 bucket has access logging enabled"
CKV2_AWS_5: "Ensure that Security Groups are attached to another resource"
CKV2_AWS_64: "Ensure KMS key Policy is defined"
CKV2_AWS_61: "Ensure that an S3 bucket has a lifecycle configuration"
CKV_AWS_144: "Ensure that S3 bucket has cross-region replication enabled"
```

The six remaining findings are decisions rather than mistakes. Access logging on a finance bucket is worth adding; cross-region replication may or may not be justified; the security group is unattached only because this example has no instances. Record each decision: Checkov accepts an inline `#checkov:skip=CKV_AWS_144:Reason` comment, which keeps the reason next to the code. Run the scan in CI so insecure changes are caught in review.

For what is already deployed, use **cloud security posture management** (CSPM): the providers' own tools (AWS Security Hub, Microsoft Defender for Cloud, Google Security Command Center) or third-party products continuously check live configuration against benchmarks such as the CIS Foundations Benchmarks for each cloud.

## 11.6 Compute and network

- **Instance metadata.** Cloud VMs expose credentials through a metadata service at `169.254.169.254`. Server-side request forgery bugs (Chapter 10) let attackers steal them. On AWS, require **IMDSv2**, which needs a session token obtained with a PUT request and stops most SSRF attacks; other providers require a special header.
- **Security groups** are stateful host firewalls managed centrally. Deny by default, allow only what each tier needs, reference other security groups instead of IP ranges inside the VPC, and never allow administrative ports from `0.0.0.0/0`. Use a bastion with SSO or the provider's session manager instead of open SSH.
- **Private by default.** Put databases and internal services in private subnets with no public IPs, and use private endpoints for provider services so traffic does not cross the internet.
- **Patch and rebuild.** Build images from hardened, patched templates and replace instances rather than patching them in place where you can.

## 11.7 Containers

Containers share the host's kernel, so a container is a process with isolation, not a virtual machine. Secure them in layers:

- **Images**: start from minimal base images (distroless, Alpine or slim variants), scan them for vulnerabilities in CI and in the registry (Trivy, Grype and the registries' built-in scanners), sign them, and rebuild regularly to pick up fixes.
- **Build**: no secrets in images (they persist in layers), run as a non-root user (`USER 10001`), and keep only what the application needs.
- **Run**: no privileged containers, drop all Linux capabilities and add back only what is needed, read-only root filesystem, resource limits, and the default seccomp profile.

## 11.8 Kubernetes

Kubernetes adds a powerful control plane that must itself be secured:

- **API server access**: private endpoints, SSO for people, RBAC with least privilege, no `cluster-admin` for applications or day-to-day users.
- **Pod Security Standards**: the built-in Pod Security Admission controller enforces the *baseline* or *restricted* profile per namespace (label the namespace with `pod-security.kubernetes.io/enforce: restricted`). Use restricted for application namespaces.
- **Network policies**: by default every pod can talk to every other pod. Apply a default-deny policy per namespace and allow only required flows. Your network plugin must support NetworkPolicy.
- **Secrets**: enable encryption at rest for Kubernetes secrets, or use an external secret store; restrict who can read secrets through RBAC.
- **Admission control**: policy engines such as Kyverno or OPA Gatekeeper reject non-compliant workloads (unsigned images, `latest` tags, privileged pods) at deployment.
- **Audit logs and runtime detection**: enable Kubernetes audit logging and send it to the SIEM, and use a runtime tool such as Falco to detect shells spawned in containers, unexpected network connections and writes to sensitive paths.

**Worked example.** This deployment is typical of a first attempt:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: reports-api
  namespace: finance
spec:
  replicas: 2
  selector:
    matchLabels: {app: reports-api}
  template:
    metadata:
      labels: {app: reports-api}
    spec:
      containers:
        - name: api
          image: registry.example.com/reports-api:latest
          securityContext:
            privileged: true
          ports:
            - containerPort: 8080
```

```text
$ checkov -d k8s-insecure --framework kubernetes --compact --quiet
Passed checks: 70, Failed checks: 19, Skipped checks: 0
CKV_K8S_12: "Memory requests should be set"
CKV_K8S_9: "Readiness Probe Should be Configured"
CKV_K8S_14: "Image Tag should be fixed - not latest or blank"
CKV_K8S_10: "CPU requests should be set"
CKV_K8S_11: "CPU limits should be set"
CKV_K8S_43: "Image should use digest"
CKV_K8S_37: "Minimize the admission of containers with capabilities assigned"
CKV_K8S_28: "Minimize the admission of containers with the NET_RAW capability"
CKV_K8S_16: "Container should not be privileged"
CKV_K8S_23: "Minimize the admission of root containers"
CKV_K8S_38: "Ensure that Service Account Tokens are only mounted where necessary"
CKV_K8S_40: "Containers should run as a high UID to avoid host conflict"
CKV_K8S_29: "Apply security context to your pods and containers"
CKV_K8S_20: "Containers should not run with allowPrivilegeEscalation"
CKV_K8S_13: "Memory limits should be set"
CKV_K8S_22: "Use read-only filesystem for containers where possible"
CKV_K8S_8: "Liveness Probe Should be Configured"
CKV_K8S_31: "Ensure that the seccomp profile is set to docker/default or runtime/default"
CKV2_K8S_6: "Minimize the admission of pods which lack an associated NetworkPolicy"
```

Nineteen failures, the worst being a privileged container (which can take over the node), root execution, a mutable `latest` tag and no network policy. The hardened version addresses each one and adds a default-deny network policy plus a policy allowing only the traffic the API needs (from the ingress controller, to the database, and DNS):

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: reports-api
  namespace: finance
spec:
  replicas: 2
  selector:
    matchLabels: {app: reports-api}
  template:
    metadata:
      labels: {app: reports-api}
    spec:
      automountServiceAccountToken: false     # the app does not call the Kubernetes API
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
        - name: api
          # Pin by digest so the image cannot change under you
          image: registry.example.com/reports-api@sha256:4f9c2a1e8b7d6c5f4e3d2c1b0a9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c3b2a1f
          imagePullPolicy: Always
          ports:
            - containerPort: 8080
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: {drop: ["ALL"]}
          resources:
            requests: {cpu: 100m, memory: 128Mi}
            limits: {cpu: 500m, memory: 256Mi}
          livenessProbe:
            httpGet: {path: /healthz, port: 8080}
          readinessProbe:
            httpGet: {path: /ready, port: 8080}
---
# Default deny: pods in this namespace accept no traffic unless another policy allows it
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: finance
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
---
# Allow only the ingress controller to reach the API, and the API only to reach the database
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: reports-api
  namespace: finance
spec:
  podSelector:
    matchLabels: {app: reports-api}
  policyTypes: [Ingress, Egress]
  ingress:
    - from:
        - namespaceSelector:
            matchLabels: {kubernetes.io/metadata.name: ingress-nginx}
      ports: [{port: 8080, protocol: TCP}]
  egress:
    - to:
        - podSelector:
            matchLabels: {app: reports-db}
      ports: [{port: 5432, protocol: TCP}]
    - to:
        - namespaceSelector:
            matchLabels: {kubernetes.io/metadata.name: kube-system}
          podSelector:
            matchLabels: {k8s-app: kube-dns}
      ports: [{port: 53, protocol: UDP}, {port: 53, protocol: TCP}]
```

```text
$ checkov -d k8s-secure --framework kubernetes --compact --quiet
Passed checks: 89, Failed checks: 0, Skipped checks: 0
```

The image digest in the example is a placeholder; use the real digest your build produces. The application must also be written to tolerate a read-only filesystem (write temporary files to a mounted `emptyDir` volume) and to run as a non-root user, which is easiest to build in from the start.

## 11.9 Responding to cloud incidents

Cloud incidents move fast, because attackers automate. Prepare in advance:

- Know how to **disable a credential** quickly in each provider, and who has the rights to do it.
- **Preserve evidence**: deactivate rather than delete keys and users at first; snapshot disks of affected instances before terminating them; export relevant logs to protected storage.
- **Check every region**: attackers often launch resources (for example cryptocurrency miners) in regions you never use. Organisation-level guardrails that block unused regions prevent this.
- **Look for persistence**: new users, keys, roles with external trust, Lambda functions, scheduled jobs and modified policies.
- **Mind the bill**: cost anomaly alerts are a surprisingly good intrusion detector.

## Key points

- You always own your data and your identities; most cloud breaches come from credentials, permissions and exposed storage.
- Lock down root, use SSO and roles instead of long-lived keys, grant least privilege and enforce organisation-level guardrails.
- Turn on control-plane audit logs centrally and immutably, plus targeted data-plane and flow logs, and alert on the high-value events.
- Scan infrastructure as code in CI and live configuration with CSPM; record decisions for findings you accept.
- Require IMDSv2, keep services private and never expose admin ports to the internet.
- For containers and Kubernetes: minimal signed images, non-root and unprivileged pods, restricted Pod Security, default-deny network policies, RBAC, admission control and runtime detection.

## Exercises

1. **(E)** In the shared responsibility model, who is responsible for patching the operating system of a managed database service, and who is responsible for the database's user permissions?
2. **(E)** Why does deactivating, rather than deleting, a compromised access key help an investigation?
3. **(M)** Extend `cloudtrail_triage.py` to flag `AssumeRole` calls where the caller's account ID differs from the role's account, and `UpdateAssumeRolePolicy` changes that add a principal from another account. Create test records for each.
4. **(M)** Write a Service Control Policy (JSON) that denies `cloudtrail:StopLogging`, `cloudtrail:DeleteTrail` and `guardduty:DeleteDetector` for everyone except a named security role. Explain why this belongs at the organisation level rather than in each account.
5. **(M)** Add an access-logging configuration to `secure/main.tf` for the reports bucket (logging to a separate log bucket), and add a `checkov:skip` comment with a reason for the cross-region replication finding. Re-run Checkov and show the result.
6. **(H)** In a free-tier or sandbox cloud account, create a CloudTrail trail, perform the attacker's steps from Section 11.4 yourself with a test user, then find them with the triage script and write a short incident timeline. Delete everything afterwards.
