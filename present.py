"""Live demo presenter for Upwind Sentinel MCP tools.

Usage:
    python3 present.py            # full 6-tool walkthrough
    python3 present.py --pause    # press ENTER between tools (recommended live)
"""
from __future__ import annotations

import argparse
import asyncio
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from sentinel_mcp_demo.mock import MockSentinelMCPClient

# ─── ANSI styling ──────────────────────────────────────────────────────────────
P = "\033[38;5;141m"   # Upwind purple
C = "\033[38;5;81m"    # cyan accent
G = "\033[38;5;120m"   # green ✓
Y = "\033[38;5;221m"   # yellow header
D = "\033[2m"          # dim
B = "\033[1m"          # bold
R = "\033[0m"          # reset

UPWIND_LOGO = f"""
{P}{B}     ╔══════════════════════════════════════════════════════════════╗
     ║   ▲  UPWIND  ×  MICROSOFT SENTINEL  —  MCP TOOL DEMO          ║
     ║      6 custom MCP tools · cloud-native CNAPP triage           ║
     ╚══════════════════════════════════════════════════════════════╝{R}
"""

TOOLS = [
    {
        "n": 1,
        "name": "Upwind_Cloud_Risk_Posture_Summary",
        "prompt": "posture",
        "tagline": "The 30-second board-deck snapshot",
        "explain": (
            "Rolls every Upwind asset finding into ONE executive summary: total assets across\n"
            "  AWS/Azure/GCP, count of critical/high risks, internet-facing %, sensitive-data %,\n"
            "  and — the killer metric — how many workloads have ZERO endpoint/CWPP coverage."
        ),
        "kql_file": "Upwind_Cloud_Risk_Posture_Summary.kql",
        "why": "Use this first. It's the slide your CISO pastes into the QBR.",
    },
    {
        "n": 2,
        "name": "Upwind_Internet_Facing_Critical_Risk",
        "prompt": "Show me internet-facing critical risk and blast radius",
        "tagline": "The attacker's view of your public estate",
        "explain": (
            "Filters to assets that are BOTH public-facing AND carrying critical/high risk\n"
            "  (open ports + exploitable CVE + missing agent). Returns per-account/region\n"
            "  hot lists with named resources, max combined risk score, and missing controls."
        ),
        "kql_file": "Upwind_Internet_Facing_Critical_Risk.kql",
        "why": "Hand straight to the cloud team. This is the patch-this-week list.",
    },
    {
        "n": 3,
        "name": "Upwind_Sensitive_Data_Exposure",
        "prompt": "Where is sensitive data exposed — PII PCI PHI secrets",
        "tagline": "Compliance + breach impact in one query",
        "explain": (
            "Joins Upwind's data classification (PII/PCI/PHI/Secrets) against risk posture\n"
            "  and exposure. Bubbles up the Tier-0 emergency: sensitive AND unprotected by\n"
            "  ANY agent. Surfaces worst-case named assets and which regions are worst."
        ),
        "kql_file": "Upwind_Sensitive_Data_Exposure.kql",
        "why": "Maps cleanly to GDPR / PCI / HIPAA reporting — auditors love this.",
    },
    {
        "n": 4,
        "name": "Upwind_High_Privilege_Risk_Hunt",
        "prompt": "Hunt high privilege IAM risks across clouds",
        "tagline": "Find the keys to the kingdom — across 3 clouds",
        "explain": (
            "Identifies IAM blast-radius hotspots: AdministratorAccess attached, iam:PassRole *,\n"
            "  sts:AssumeRole *, Owner@subscription, roles/editor@org. Cross-references\n"
            "  privilege with vulnerability + network exposure to compute a blast factor."
        ),
        "kql_file": "Upwind_High_Privilege_Risk_Hunt.kql",
        "why": "Zero-trust gap analysis without a six-month identity project.",
    },
    {
        "n": 5,
        "name": "Upwind_Vulnerability_Hotspots",
        "prompt": "Vulnerability hotspots — CVE and KEV exposure with Log4j",
        "tagline": "CVE noise → CISA KEV signal in one filter",
        "explain": (
            "Surfaces only the vulnerabilities that matter: CISA Known Exploited Vulnerabilities\n"
            "  (KEV) on internet-facing assets. Includes per-region breakdown, top vulnerable\n"
            "  technologies, max CVE concentration per host, average score."
        ),
        "kql_file": "Upwind_Vulnerability_Hotspots.kql",
        "why": "Direct hand-off to Defender Vulnerability Management for ticketing.",
    },
    {
        "n": 6,
        "name": "Upwind_Detection_Risk_Triage",
        "prompt": "Triage active runtime detections across cloud workloads with MITRE mapping",
        "tagline": "Runtime detections, tiered by business impact",
        "explain": (
            "Takes Upwind's runtime detections, joins to risk posture, and tiers them:\n"
            "  Tier-1 Containment (critical + sensitive/public) → engage IR now;\n"
            "  Tier-2 Investigate; Tier-3 Watchlist. Maps each to MITRE ATT&CK tactics."
        ),
        "kql_file": "Upwind_Detection_Risk_Triage.kql",
        "why": "This is what gets piped into Defender XDR for autonomous response.",
    },
]


def kql_preview(path: pathlib.Path, max_lines: int = 6) -> str:
    if not path.exists():
        return f"{D}  (kql file not found: {path.name}){R}"
    body = path.read_text().strip().splitlines()
    head = [ln for ln in body if not ln.strip().startswith("//")][:max_lines]
    preview = "\n".join(f"{D}    {ln}{R}" for ln in head)
    rest = max(0, len([ln for ln in body if not ln.strip().startswith("//")]) - max_lines)
    if rest:
        preview += f"\n{D}    … (+{rest} more lines){R}"
    return preview


def box(title: str, n: int, total: int) -> str:
    inner = 64
    label = f"TOOL {n}/{total}"
    # visible chars consumed inside the box: 2 leading spaces + label + 2 spaces + title
    consumed = 2 + len(label) + 2 + len(title)
    pad = max(1, inner - consumed)
    bar = "─" * inner
    return (
        f"\n{C}╭{bar}╮{R}\n"
        f"{C}│{R}  {Y}{B}{label}{R}  {P}{B}{title}{R}{' ' * pad}{C}│{R}\n"
        f"{C}╰{bar}╯{R}"
    )


def section(label: str, body: str, color: str = P) -> str:
    return f"\n  {color}{B}▎ {label}{R}\n{body}"


async def fire(client, tool_name: str, prompt: str) -> str:
    """Animate a quick 'calling tool' pause then return formatted result."""
    print(f"\n  {G}▸{R} {D}MCP call → {tool_name}(workspaceId='upwind-prod'){R}")
    for _ in range(3):
        print(f"  {D}.{R}", end="", flush=True)
        await asyncio.sleep(0.18)
    print()
    result = await client.call_tool(tool_name, {"workspaceId": "upwind-prod"})
    text = result.content[0]["text"]
    indented = "\n".join(f"    {ln}" for ln in text.splitlines())
    return f"  {G}{B}✓ Result{R}\n{indented}"


async def main(pause: bool) -> int:
    print(UPWIND_LOGO)
    print(f"  {D}Live MCP server: Microsoft Sentinel · Mode: mock (offline-safe){R}")
    print(f"  {D}Tools shipped:   6 custom KQL-backed analytics{R}")
    print(f"  {D}Schema:          UpwindDemo_CL (Azure Function → DCR → Log Analytics){R}\n")

    client = MockSentinelMCPClient()
    await client.connect()
    try:
        kql_dir = ROOT / "mcp-tools"
        for tool in TOOLS:
            print(box(tool["tagline"], tool["n"], len(TOOLS)))
            print(section("WHAT IT DOES", "    " + tool["explain"].replace("\n  ", "\n    "), P))
            print(section("LIVE KQL", kql_preview(kql_dir / tool["kql_file"]), C))
            print(section("WHY IT MATTERS", f"    {tool['why']}", Y))
            out = await fire(client, tool["name"], tool["prompt"])
            print(out)
            if pause and tool["n"] < len(TOOLS):
                input(f"\n  {D}↵ press ENTER for tool {tool['n']+1}{R}")
            else:
                await asyncio.sleep(0.4)

        print(f"\n{P}{B}{'═' * 66}{R}")
        print(f"{P}{B}  ▲  DEMO COMPLETE — 6 tools, 1 workspace, 0 swivels{R}")
        print(f"{P}{B}{'═' * 66}{R}")
        print(f"\n  {G}▸{R} Posture → Internet → Sensitive → Privilege → Vulns → Detections")
        print(f"  {G}▸{R} Each tool returns 8–12 lines of executive-ready narrative")
        print(f"  {G}▸{R} All routed through standard MCP — same plumbing as Defender + Foundry")
        print(f"  {G}▸{R} Next: drop these into Copilot for Security as plug-and-play skills\n")
    finally:
        await client.close()
    return 0


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--pause", action="store_true", help="Pause between tools (live mode)")
    args = p.parse_args()
    sys.exit(asyncio.run(main(args.pause)))
