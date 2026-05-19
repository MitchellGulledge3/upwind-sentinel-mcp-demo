# Upwind Sentinel MCP Demo

> 🟦 **CNAPP signal, turned into agent-callable MCP tools.** Upwind already streams cloud-asset risk telemetry into Sentinel via the official Azure Function App data connector. This repo wraps that telemetry as five **MCP tools** so any agent — VS Code, Copilot Studio, Foundry, Claude, ChatGPT, or the JARVIS demo in `~/jarvis` — can ask the same investigative questions an Upwind power-user would ask.

The purpose is not to ship another generic chatbot. The purpose is to show how an Upwind developer can expose focused, high-value cloud-security capabilities as **MCP tools** over the data they already bring into Microsoft Sentinel via the [Upwind Sentinel solution](https://learn.microsoft.com/azure/sentinel/data-connectors/upwind).

## The story in one sentence

Upwind already streams full cloud asset risk posture into Sentinel via its Function App data connector; MCP turns that telemetry into reusable agent tools such as "summarize cloud risk posture", "find internet-facing critical risk", "hunt sensitive data exposure", "score high-privilege blast radius", "rank vulnerability hotspots", and "triage runtime detections".

## Architecture at a glance

```mermaid
flowchart LR
    A["🟦 Upwind CNAPP<br/>(assets · risks · runtime detections · sensitive data)"] -->|Azure Function App<br/>+ DCE + DCR| B[("📊 Microsoft Sentinel<br/>UpwindLogsAssetsDemo_CL")]
    B --> C["📜 KQL tools<br/>mcp-tools/*.kql"]
    C -->|"scripts/publish-mcp-tools.py<br/>(API)"| D["🧰 Sentinel MCP Collection<br/>Upwind-Sentinel-MCP-Demo"]
    D --> E["🤖 VS Code · Copilot Studio<br/>Foundry · Claude · ChatGPT"]
    D --> F["💻 terminal_demo.py<br/>(local agent)"]
    D --> G["🦾 JARVIS<br/>(voice-driven SOC agent)"]
    style A fill:#16A085,stroke:#16A085,color:#fff
    style B fill:#0969da,stroke:#0969da,color:#fff
    style D fill:#8250df,stroke:#8250df,color:#fff
```

## Why Upwind is different from the other vendor demos

| Other vendor demos | Upwind |
| --- | --- |
| Connector via Sentinel CCF (Codeless Connector Framework) | Connector via **Azure Function App** (`azuredeploy_UpwindLogsLoader_API_FunctionApp.json`) — keeps it for ISVs that need custom polling logic or stateful pagination |
| Backup/identity/network signals | **Cloud-native asset risk** — network, vulnerability, detection, and privilege risk per asset across AWS / Azure / GCP |
| Risk columns are flat scalars | Risk columns are **dynamic objects** (e.g., `network_risk = {score, level}`) — KQL property access is part of the demo |
| Single-cloud signal | Multi-cloud by design |

## What this demo proves

An Upwind developer can:

1. Start from the official Upwind Sentinel connector table schema (`UpwindLogsAssets_CL`).
2. Use Sentinel LogSeeder to create a demo custom table and seed realistic CNAPP risk telemetry.
3. Publish high-value KQL questions as Sentinel custom MCP tools.
4. Call those tools from a simple terminal prompt loop or any future agent runtime — including the JARVIS voice agent in `~/jarvis`.

## What gets created

| Asset | Created by | Why it exists |
| --- | --- | --- |
| `UpwindLogsAssetsDemo_CL` table | LogSeeder | Stores demo Upwind cloud-asset risk telemetry in Sentinel |
| Data Collection Endpoint | LogSeeder/Azure Monitor | Provides the ingestion endpoint for custom logs |
| Data Collection Rule | LogSeeder/Azure Monitor | Maps JSON fields into the custom table columns |
| `Upwind-Sentinel-MCP-Demo` collection | `scripts/publish-mcp-tools.py` | Groups the custom MCP tools |
| Six MCP tools | `scripts/publish-mcp-tools.py` | Expose repeatable Upwind investigation questions |
| Terminal demo | `terminal_demo.py` | Lets a presenter call the tools from a prompt |

## Demo table

The demo table is `UpwindLogsAssetsDemo_CL`. It mirrors the column names and types of the official Upwind Sentinel connector table:

```text
https://raw.githubusercontent.com/Azure/Azure-Sentinel/master/Solutions/Upwind/Data%20Connectors/azuredeploy_UpwindLogsLoader_API_FunctionApp.json
```

The demo table name is intentionally suffixed with `Demo` so the demo never collides with the real `UpwindLogsAssets_CL` production data.

## End-to-end use case

**Use case:** a cloud security engineer, SOC analyst, or CISO asks Upwind "where is my real exposure right now?"

The MCP tools expose that investigation as reusable capabilities:

| Tool | Purpose |
| --- | --- |
| `Upwind_Cloud_Risk_Posture_Summary` | Executive cloud risk posture across all providers — assets, critical/high risk, internet-facing, sensitive data, unprotected by EDR |
| `Upwind_Internet_Facing_Critical_Risk` | Internet-exposed assets with critical or high network/vulnerability/detection risk — the public-internet blast radius |
| `Upwind_Sensitive_Data_Exposure` | Sensitive data (PII/PCI/PHI/secrets) cross-referenced with high asset risk — the regulatory blast radius |
| `Upwind_High_Privilege_Risk_Hunt` | IAM blast radius — overprivileged service accounts, cross-account trust, admin policies, joined to network/vuln risk |
| `Upwind_Vulnerability_Hotspots` | CVE hotspots by account, region, technology — KEV-affected and internet-facing CVE counts |
| `Upwind_Detection_Risk_Triage` | Runtime detections tiered by severity, MITRE tactic, and asset sensitivity / internet exposure |

## Prerequisites

You'll need:

1. **An Azure subscription** with a **Log Analytics workspace** that has **Microsoft Sentinel data lake** enabled.
2. **Permission to create custom log ingestion resources** (custom tables, DCRs, DCEs) in the workspace's resource group.
3. **Azure CLI** (`az`) authenticated against that subscription:
   ```bash
   brew install azure-cli
   az login
   az account set --subscription "<subscription-id-or-name>"
   ```
4. **PowerShell 7** (used by LogSeeder for data seeding):
   ```bash
   brew install --cask powershell
   pwsh --version
   ```
5. **Python 3.11+** for the terminal demo and publish script.

## Quick start

```bash
git clone <this-repo>
cd upwind-sentinel-mcp-demo
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. Seed sample data through LogSeeder (see ~/sentinel-logseeder).
#    The schema is shipped there at schemas/UpwindLogsAssetsDemo_CL.json.
pwsh ~/sentinel-logseeder/scripts/Invoke-SampleDataIngestion.ps1 \
  -SchemaPath ~/sentinel-logseeder/schemas/UpwindLogsAssetsDemo_CL.json -Deploy

# 2. Publish the MCP tools.
python scripts/publish-mcp-tools.py --workspace-id <your-workspace-customer-id>

# 3. Run the demo terminal.
python terminal_demo.py
# Or:
python terminal_demo.py --prompt "Summarize Upwind cloud risk posture"

# 4. Run in mock mode for offline practice (no Azure needed):
python terminal_demo.py --mock
```

## How to adapt for production

1. Deploy the official Upwind data connector instead of LogSeeder. The Azure deploy template lives at:
   ```text
   Solutions/Upwind/Data Connectors/azuredeploy_UpwindLogsLoader_API_FunctionApp.json
   ```
   That produces the real `UpwindLogsAssets_CL` table.
2. In each `mcp-tools/*.kql`, change `UpwindLogsAssetsDemo_CL` → `UpwindLogsAssets_CL`.
3. Re-run `scripts/publish-mcp-tools.py`. The MCP collection now queries production data.

That's the entire production path: rename the table, re-publish.

## Cross-vendor scenario

These Upwind tools become 10x more valuable when paired with the rest of the vendor demos in `~/`:

```text
Upwind sees an exposed asset with PII
    → Anomali confirms the source IP touched a known C2
        → Rubrik confirms the asset has a clean recovery point (ransomware fallback)
            → JARVIS recommends Defender XDR isolation + Purview DLP scan
```

See `docs/call-runbook.md` for the full demo flow.
