# Sample tool runs

The terminal demo, in mock mode, produces this kind of output for each tool. Once LogSeeder populates `UpwindLogsAssetsDemo_CL` and the publish script lands the collection, the same prompts return live KQL results in the same shape.

## Upwind_Cloud_Risk_Posture_Summary

```text
Upwind cloud risk posture: 4,217 assets across AWS + Azure + GCP.
- Critical risk: 184 | High risk: 612
- Internet-facing: 947 (22.5%)
- Holding sensitive data at rest: 723 | in transit: 411
- Unprotected by any EDR/CWPP: 89 (CRITICAL)
- Defender for Cloud covers 2,841 (67.4%) | CrowdStrike covers 1,287 (30.5%)
- Worst region: aws/us-east-1 (1,089 assets, 73 critical-risk)
```

## Upwind_Internet_Facing_Critical_Risk

```text
Internet-facing critical risk: 213 exposed assets with critical or high risk.
- aws/us-east-1/acct-prd-001: 47 exposed, max combined risk 271/300
    • prd-api-gateway-01 (EC2): Critical net + CVE-2024-3094, no Defender
    • s3-customer-exports-prd: Public bucket, contains PII
- 26 of the 213 are unprotected by ANY agent
```

## Upwind_Sensitive_Data_Exposure

```text
Sensitive data exposure: 1,134 assets hold sensitive data.
- Sensitive + critical/high risk: 287
- Sensitive + internet-facing: 142
- Sensitive + unprotected by EDR: 41 (Tier-0 emergency)
- PII 612 | PCI 218 | PHI 134 | Secrets 71
- Worst case: s3-payments-archive-prd — PCI + PII + public + no Defender + KEV
```

## Upwind_High_Privilege_Risk_Hunt

```text
High-privilege risk: 318 cloud assets with critical or high IAM blast radius.
- Critical: 94 | High: 224
- Critically-privileged AND internet-facing: 31 (worst category)
- aws/acct-prd-001: 41 (incl. ec2-role-prd-ci with iam:* and s3:* across accounts)
- Common reasons: AdministratorAccess, iam:PassRole *, sts:AssumeRole *
```

## Upwind_Vulnerability_Hotspots

```text
Vulnerability hotspots: 782 vulnerable assets, 4,891 unique CVEs.
- KEV-affected: 156 | KEV + internet-facing: 47 (patch-tonight list)
- Max CVEs on one asset: 312 (legacy-jenkins-prd, EOL OS)
- Top vulnerable technologies: Apache Log4j, OpenSSL, Spring, NGINX, Tomcat
```

## Upwind_Detection_Risk_Triage

```text
Detection-risk triage: 421 active detections.
- Tier-1 Containment: 38 — ENGAGE INCIDENT RESPONSE
- Tier-2 Investigate: 142 | Tier-3 Watchlist: 241
- On sensitive assets: 87 | On internet-facing: 134
- Top tactics: Credential Access, Exfiltration, Persistence
- Top rules: 'Suspicious AssumeRole from new ASN', 'Outbound to known C2 IP',
  'Container privilege escalation', 'Mass S3 enumeration'
```
