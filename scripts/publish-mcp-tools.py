from __future__ import annotations

"""Publish the Upwind demo KQL files as Microsoft Sentinel custom MCP tools."""

import argparse
import json
import pathlib
import subprocess
import sys
import urllib.error
import urllib.request

SENTINEL_RESOURCE_ID = "4500ebfb-89b6-4b14-a480-7f749797bfcd"
API_BASE = "https://api.securityplatform.microsoft.com/aiprimitives/mcpToolCollections"

DESCRIPTIONS = {
    "Upwind_Cloud_Risk_Posture_Summary": "Executive cloud risk posture across AWS/Azure/GCP from Upwind: asset counts, critical+high risk, internet-facing, sensitive data, unprotected by EDR/CWPP, by cloud provider.",
    "Upwind_Internet_Facing_Critical_Risk": "Find internet-exposed Upwind-monitored assets with critical or high network/vulnerability/detection risk. Surfaces public-internet blast radius.",
    "Upwind_Sensitive_Data_Exposure": "Cross-reference sensitive data at rest or in transit (PII, PCI, PHI, secrets) with high/critical asset risk in Upwind. Surfaces the worst regulatory exposure first.",
    "Upwind_High_Privilege_Risk_Hunt": "Hunt Upwind-monitored cloud assets with high-privilege IAM blast radius. Joins privilege risk with internet exposure and vulnerability.",
    "Upwind_Vulnerability_Hotspots": "Vulnerability hotspots by cloud account, region, and technology from Upwind. Highlights KEV-affected assets and internet-facing CVE counts.",
    "Upwind_Detection_Risk_Triage": "Triage Upwind runtime detections by severity tier, MITRE tactic, and asset sensitivity / internet exposure.",
}


def az_token() -> str:
    completed = subprocess.run(
        ["az", "account", "get-access-token", "--resource", SENTINEL_RESOURCE_ID, "--query", "accessToken", "-o", "tsv"],
        check=True, capture_output=True, text=True,
    )
    return completed.stdout.strip()


def request(method: str, url: str, token: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method=method,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"{method} {url} failed: HTTP {exc.code}: {details}") from exc


def tool_payload(collection: str, workspace_id: str, query_path: pathlib.Path) -> dict:
    name = query_path.stem
    return {
        "name": name,
        "title": name.replace("_", " "),
        "description": DESCRIPTIONS[name],
        "collectionName": collection,
        "properties": {
            "mcpToolType": "Kqs",
            "queryFormat": query_path.read_text().strip(),
            "arguments": {
                "type": "object",
                "properties": {
                    "workspaceId": {"type": "string", "description": "Log Analytics workspace/customer ID to query."}
                },
                "required": ["workspaceId"],
            },
            "defaultArgumentValues": {"workspaceId": workspace_id},
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish Upwind KQL files as Sentinel custom MCP tools.")
    parser.add_argument("--collection", default="Upwind-Sentinel-MCP-Demo")
    parser.add_argument("--workspace-id", required=True)
    parser.add_argument("--tools-dir", default=str(pathlib.Path(__file__).parents[1] / "mcp-tools"))
    args = parser.parse_args()

    token = az_token()
    collection_payload = {
        "name": args.collection,
        "title": "Upwind Sentinel MCP Demo",
        "description": "Custom Sentinel MCP tools for an Upwind CNAPP end-to-end developer demo.",
    }
    print(f"Publishing collection: {args.collection}")
    print(json.dumps(request("PUT", f"{API_BASE}/{args.collection}", token, collection_payload), indent=2))

    for query_path in sorted(pathlib.Path(args.tools_dir).glob("*.kql")):
        payload = tool_payload(args.collection, args.workspace_id, query_path)
        print(f"\nPublishing tool: {payload['name']}")
        print(json.dumps(request("PUT", f"{API_BASE}/{args.collection}/tools/{payload['name']}", token, payload), indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
