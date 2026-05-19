from __future__ import annotations

"""Mock MCP client used when the terminal demo runs without Azure connectivity."""

import json
from typing import Any

from .client import MCPTool, MCPToolResult


class MockSentinelMCPClient:
    """Return deterministic MCP-like results for offline presenter practice."""

    def __init__(self) -> None:
        ws = {"type": "object", "properties": {"workspaceId": {"type": "string"}}}
        self.tools = [
            MCPTool(name="Upwind_Cloud_Risk_Posture_Summary",
                    description="Executive cloud risk posture across AWS/Azure/GCP: asset counts, critical+high risk, internet-facing, sensitive data, unprotected, by cloud provider.",
                    input_schema=ws),
            MCPTool(name="Upwind_Internet_Facing_Critical_Risk",
                    description="Find internet-exposed cloud assets with critical or high network/vulnerability/detection risk. Surfaces blast-radius for an attacker on the public internet.",
                    input_schema=ws),
            MCPTool(name="Upwind_Sensitive_Data_Exposure",
                    description="Cross-reference sensitive data (PII, PCI, PHI, secrets) at rest or in transit with critical/high asset risk. Surfaces the worst regulatory exposure first.",
                    input_schema=ws),
            MCPTool(name="Upwind_High_Privilege_Risk_Hunt",
                    description="Hunt cloud assets with high-privilege IAM blast radius (admin/* roles, cross-account trust, over-permissive policies). Joins privilege risk with internet exposure and vulnerability.",
                    input_schema=ws),
            MCPTool(name="Upwind_Vulnerability_Hotspots",
                    description="Vulnerability hotspots by cloud account, region, and technology. Highlights KEV-affected assets and internet-facing CVE counts.",
                    input_schema=ws),
            MCPTool(name="Upwind_Detection_Risk_Triage",
                    description="Triage active runtime detections (process, network, anomaly) by severity tier, MITRE tactic, and whether the asset is internet-facing or holds sensitive data.",
                    input_schema=ws),
        ]

    async def connect(self) -> None:
        return None

    async def close(self) -> None:
        return None

    async def list_tools(self) -> list[MCPTool]:
        return self.tools

    async def call_tool(self, tool_name: str, arguments: dict[str, Any] | None = None) -> MCPToolResult:
        args = arguments or {}
        workspace = args.get("workspaceId") or "mock-workspace"
        text = {
            "Upwind_Cloud_Risk_Posture_Summary": (
                f"Upwind cloud risk posture for {workspace}: 4,217 assets across AWS + Azure + GCP.\n"
                "- Critical risk: 184 | High risk: 612\n"
                "- Internet-facing: 947 (22.5%)\n"
                "- Holding sensitive data at rest: 723 | in transit: 411\n"
                "- Unprotected by any EDR/CWPP: 89 (CRITICAL — no Defender, no CrowdStrike, no agent)\n"
                "- Defender for Cloud covers 2,841 (67.4%) | CrowdStrike covers 1,287 (30.5%)\n"
                "- Worst cloud provider: AWS — 2,103 assets, avg vuln score 47/100\n"
                "- Worst region: us-east-1 (1,089 assets, 73 critical-risk)\n"
                "- Top categories: Compute, Storage, IAM, Database, Container\n"
                "- Recommended action: pivot into `Upwind_Internet_Facing_Critical_Risk` to ID the 89 unprotected + public assets first"
            ),
            "Upwind_Internet_Facing_Critical_Risk": (
                f"Internet-facing critical risk for {workspace}: 213 exposed assets with critical or high risk.\n"
                "- aws/us-east-1/acct-prd-001: 47 exposed assets, max combined risk score 271/300\n"
                "    • prd-api-gateway-01 (EC2): Critical network risk, exploitable CVE-2024-3094, no Defender\n"
                "    • prd-jenkins-controller (EC2): Critical vuln risk (Log4Shell still unpatched), public 0.0.0.0/0 on 8080\n"
                "    • s3-customer-exports-prd: Public bucket, contains PII\n"
                "- azure/eastus/sub-prod: 38 exposed assets — 12 critical network, 9 critical vulnerability\n"
                "    • prd-vm-bastion-01 (VM): SSH open to internet, weak crypto\n"
                "- gcp/us-central1/proj-prod-data: 22 exposed — 8 storage buckets with public read\n"
                "- 26 of these 213 are unprotected by ANY agent\n"
                "- Top resource types: EC2, S3, AKS Ingress, GCS, Cloud Run\n"
                "- Recommended action: pull asset list into Defender for Cloud, push CrowdStrike sensor to the 26 unprotected, open a JIRA per critical asset"
            ),
            "Upwind_Sensitive_Data_Exposure": (
                f"Sensitive data exposure for {workspace}: 1,134 assets hold sensitive data.\n"
                "- Sensitive AND critical/high risk: 287 (the urgent list)\n"
                "- Sensitive AND internet-facing: 142 (the very urgent list)\n"
                "- Sensitive AND unprotected by EDR: 41 (Tier-0 emergency)\n"
                "- PII: 612 assets | PCI: 218 | PHI: 134 | Secrets/Credentials: 71\n"
                "- Worst case: s3-payments-archive-prd — PCI + PII + public + no Defender + KEV-affected\n"
                "- Worst region: aws/us-east-1 (89 sensitive+critical), azure/eastus (62 sensitive+critical)\n"
                "- Max vuln score on sensitive asset: 94/100\n"
                "- Recommended action: trigger Purview DLP scan, restrict public access on the 142, deploy Defender for Storage to S3/GCS buckets"
            ),
            "Upwind_High_Privilege_Risk_Hunt": (
                f"High-privilege risk hunt for {workspace}: 318 cloud assets with critical or high IAM blast radius.\n"
                "- Critical privilege: 94 (overprivileged service accounts, cross-account assumeRole, AdministratorAccess attached)\n"
                "- High privilege: 224\n"
                "- Critically-privileged AND internet-facing: 31 (the worst category)\n"
                "- Also vulnerable (CVE present): 87 | Also network-risky: 64\n"
                "- aws/acct-prd-001: 41 — incl. ec2-role-prd-ci with iam:* and s3:* across all accounts\n"
                "- azure/sub-prod: 28 — incl. user-assigned MI with Owner on subscription scope\n"
                "- gcp/proj-prod-data: 19 — incl. SA with roles/editor on the org\n"
                "- Common reasons: AdministratorAccess, iam:PassRole *, sts:AssumeRole *, Owner@subscription, roles/editor@org\n"
                "- Max blast factor: 4 (critical priv + public IP)\n"
                "- Recommended action: scope-reduce the 31 critical+public assets first; require Conditional Access / SCP guardrails on AssumeRole"
            ),
            "Upwind_Vulnerability_Hotspots": (
                f"Vulnerability hotspots for {workspace}: 782 vulnerable assets, 4,891 unique CVEs.\n"
                "- KEV-affected (CISA known exploited): 156 assets (URGENT)\n"
                "- KEV + internet-facing: 47 — the patch-now list\n"
                "- Max CVEs on one asset: 312 (legacy-jenkins-prd, EOL OS)\n"
                "- aws/us-east-1/acct-prd-001: 218 vulnerable — Log4Shell, OpenSSL, Spring4Shell still present\n"
                "- azure/eastus/sub-prod: 164 — many on Linux VMs missing apt updates\n"
                "- gcp/us-central1/proj-prod-data: 91 — outdated GKE node pools\n"
                "- Top vulnerable technologies: Apache Log4j, OpenSSL, Spring, NGINX, Tomcat, Node.js (Active LTS expired)\n"
                "- Avg vuln score: 58/100\n"
                "- Recommended action: prioritize the 47 KEV+public, hand off to Defender Vulnerability Management for remediation tracking"
            ),
            "Upwind_Detection_Risk_Triage": (
                f"Detection-risk triage for {workspace}: 421 active detections across cloud workloads.\n"
                "- Tier-1 Containment (Critical + sensitive/public): 38 — ENGAGE INCIDENT RESPONSE\n"
                "- Tier-2 Investigate: 142 | Tier-3 Watchlist: 241\n"
                "- On sensitive assets: 87 | On internet-facing assets: 134\n"
                "- Top MITRE tactics: Credential Access, Exfiltration, Persistence, Defense Evasion\n"
                "- Top techniques: T1078 (Valid Accounts), T1567 (Exfil over web), T1550 (Use Alt Authentication), T1611 (Container Escape)\n"
                "- Top rules: 'Suspicious AWS::AssumeRole from new ASN', 'Outbound to known C2 IP', 'Container privilege escalation', 'Mass S3 enumeration'\n"
                "- Highest scoring detection: 96/100 — 'Mass GetObject calls from EC2 with no prior history' (prd-app-server-01)\n"
                "- Worst region: aws/us-east-1 (167 detections, 19 Tier-1)\n"
                "- Recommended action: pivot to Defender XDR with the Tier-1 list; isolate the 38 critical assets; check Rubrik recovery readiness in case of impact"
            ),
        }.get(tool_name, f"Mock result for {tool_name}:\n{json.dumps(args, indent=2)}")

        return MCPToolResult(
            tool_name=tool_name,
            content=[{"type": "text", "text": text}],
            is_error=False,
        )
