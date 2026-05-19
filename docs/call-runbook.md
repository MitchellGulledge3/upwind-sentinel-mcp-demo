# Upwind Sentinel MCP demo — call runbook

## Pre-call (T-30 min)

1. `az login` and pick the subscription that hosts the Sentinel workspace.
2. `cd ~/upwind-sentinel-mcp-demo && source .venv/bin/activate`.
3. Confirm `.env` has `MCP_DEFAULT_ARGUMENTS={"workspaceId":"..."}` and `MCP_DEMO_MODE=real` (or leave blank for live).
4. Smoke test:
   ```bash
   python3 terminal_demo.py --prompt "Summarize Upwind cloud risk posture"
   ```
5. Open VS Code with this repo + the Defender portal (https://security.microsoft.com) side-by-side.

## On-call story (10–12 minutes)

| Step | Say | Show |
| :-: | --- | --- |
| 1 | "You already stream Upwind asset risk into Sentinel via the Function App connector. MCP turns that into agent-callable tools." | README architecture diagram |
| 2 | "Executive cloud risk posture — multi-cloud, in one query." | `Summarize Upwind cloud risk posture` |
| 3 | "Now zoom into what's exposed AND critical right now." | `Show internet-facing critical risk` |
| 4 | "Pair that with sensitive data — the regulatory blast radius." | `Find sensitive data exposure` |
| 5 | "Identity is the new perimeter — IAM blast radius." | `Hunt high-privilege risk in cloud` |
| 6 | "Vulnerability hotspots — KEV-affected and internet-facing." | `Show vulnerability hotspots` |
| 7 | "And the live runtime feed — tiered triage in one tool." | `Triage Upwind runtime detections` |
| 8 | "Same tool collection runs in VS Code, Copilot Studio, Foundry, Claude, ChatGPT, JARVIS." | Defender portal MCP collection page |
| 9 | "Production path: keep the Function App connector, point the tools at `UpwindLogsAssets_CL`." | README "How to adapt for production" |

## The cross-vendor punchline

This is the closing pitch — it's why the Microsoft + Upwind story is bigger than just Upwind:

```text
1. Upwind_Internet_Facing_Critical_Risk
     → 47 exposed critical-risk assets in aws/us-east-1
2. Upwind_Sensitive_Data_Exposure
     → 12 of those 47 hold PCI data, 8 are PII
3. Anomali (in JARVIS or its own MCP collection)
     → 3 of the 12 had outbound traffic to a known C2 IP in the last 24h
4. Rubrik_Ransomware_Recovery_Readiness
     → 2 of those 3 have no clean recovery point (CRITICAL)
5. JARVIS final recommendation:
     "Isolate 2 critical assets in Defender XDR; trigger emergency
     on-demand Rubrik snapshot; open Purview DLP scan on the buckets;
     rotate IAM credentials on cross-account roles."
```

That entire chain runs across **3 ISV MCP collections + 1 Microsoft agent**, voice-driven through JARVIS, in under 60 seconds.

## Q&A cheat sheet

- **"How is the connector different from CCF demos?"** Upwind uses an Azure Function App with a timer-triggered pull from the Upwind API. State (pagination, OAuth refresh) lives in the Function. Same destination — Log Analytics — same DCE/DCR pattern.
- **"How is auth to MCP handled?"** Azure CLI / DefaultAzureCredential token to Sentinel Platform Services (resource id `4500ebfb-89b6-4b14-a480-7f749797bfcd`).
- **"How do customers get these tools?"** Either publish via the management API (`scripts/publish-mcp-tools.py`) or via the Defender portal "Save as tool" UI flow.
- **"Can we add tools without code?"** Yes — paste KQL into Advanced Hunting in Defender and click *Save as tool*.
- **"Does it support multi-workspace?"** Tools take `workspaceId` as input — agent can pass a customer-specific value.
- **"Latency?"** First MCP call signs in to Sentinel (~1s) and then runs the underlying KQL (~hundreds of ms for these aggregations).

## Backup plan

If live calls fail, run with `--mock` (or set `MCP_DEMO_MODE=mock`) and rerun the same prompts — the mock client returns realistic narrative output for the same six tools.

## What's already running

- JARVIS (`~/jarvis/`) — running on `http://localhost:5005`, loaded with all 6 vendor MCP collections including Upwind. The vendor pill strip turns teal when an `upwind__*` tool fires.
- Mock outputs in `sentinel_mcp_demo/mock.py` deliberately reference cross-vendor pivots ("check Rubrik recovery readiness", "trigger Purview DLP scan") so the agent can chain naturally.
