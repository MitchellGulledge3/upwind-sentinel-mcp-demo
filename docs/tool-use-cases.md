# Upwind MCP tools — use-case guide

Each tool wraps one tightly-scoped KQL question. Together they cover the six most common cloud-security conversations an Upwind AE or SE has with a customer.

## 1. `Upwind_Cloud_Risk_Posture_Summary`

**Question:** "Across every cloud asset Upwind sees, what is the posture right now?"

**Who asks:** CISO, cloud security lead, IT director.

**Returns:** Per cloud provider — total assets, critical-risk count, high-risk count, internet-facing count, sensitive-data-at-rest count, sensitive-in-transit count, unprotected (no EDR/CWPP) count, EDR coverage per vendor, average vuln/network/privilege scores, top categories.

**Why it matters:** Executive single-pane view of cloud risk. Replaces "I think we're mostly covered" with "AWS us-east-1 has 89 unprotected internet-facing assets, here are the top 10".

## 2. `Upwind_Internet_Facing_Critical_Risk`

**Question:** "What's exposed to the internet AND critically risky right now?"

**Who asks:** SOC analyst, cloud security engineer, on-call responder.

**Returns:** Per cloud / region / account — exposed asset count, breakdown by critical-network / critical-vuln / critical-detection, unprotected count, max combined risk score, example asset names, resource types, technologies, and public IPs.

**Why it matters:** This is the blast radius an attacker on the public internet would see. Drives the "patch / firewall / take offline" decision in the next 30 minutes, not the next quarter.

## 3. `Upwind_Sensitive_Data_Exposure`

**Question:** "Where is my regulated data sitting next to a critical risk?"

**Who asks:** Compliance officer, data protection officer, CISO.

**Returns:** Per region — sensitive-asset count, also-critical-risk count, also-internet-facing count, also-unprotected count, breakdown by PII/PCI/PHI/Secrets, max vuln score on a sensitive asset, example assets and resource types.

**Why it matters:** Lets you go from "we have a lot of PII" to "47 PCI-bearing S3 buckets are publicly readable and unprotected by Defender." That's an immediate Sev-1 to fix today.

## 4. `Upwind_High_Privilege_Risk_Hunt`

**Question:** "Which cloud identities have the biggest blast radius if compromised?"

**Who asks:** IAM lead, cloud architect, security engineer.

**Returns:** Per cloud account / region — high-privilege asset count, critical-vs-high split, count that are also internet-facing, also-vulnerable, also-network-risky, average and max privilege scores, example reasons (e.g., `AdministratorAccess`, `sts:AssumeRole *`, Owner@subscription), max blast factor.

**Why it matters:** A privileged identity + internet-facing host + an unpatched CVE is the textbook ransomware ingress. This tool surfaces all three on the same asset in one query.

## 5. `Upwind_Vulnerability_Hotspots`

**Question:** "Which clouds and technologies have the worst CVE backlog, and which are exploitable in the wild?"

**Who asks:** Vulnerability manager, patch lead, security engineer.

**Returns:** Per cloud / region / account — vulnerable-asset count, critical+high count, KEV-affected count (CISA Known Exploited), KEV+internet-facing count, total CVEs, max CVEs on a single asset, average vuln score, top vulnerable technologies.

**Why it matters:** Cuts a CVE list of tens of thousands down to the dozens that are *exposed to the internet AND known-exploited*. That's the patch-tonight list.

## 6. `Upwind_Detection_Risk_Triage`

**Question:** "What runtime detections are firing right now, and which should I work first?"

**Who asks:** SOC lead, IR engineer, on-call analyst.

**Returns:** Per cloud / region — total detections, Tier-1 Containment count (critical + sensitive/public), Tier-2 Investigate, Tier-3 Watchlist, count on sensitive assets, count on internet-facing assets, top MITRE tactics, top techniques, top rule names, max/avg detection scores, example assets.

**Why it matters:** A noisy detection feed becomes a tiered playbook. Tier-1 is automatically the subset that is both critical AND on a sensitive or public asset — those are the ones the analyst opens first, every shift.
