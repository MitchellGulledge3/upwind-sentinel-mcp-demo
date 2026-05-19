from __future__ import annotations

"""Interactive terminal demo for the Upwind Sentinel MCP tools."""

import argparse
import asyncio
import json
import os
import sys
from typing import Any

from dotenv import load_dotenv

from sentinel_mcp_demo.client import MCPToolResult, SentinelMCPClient
from sentinel_mcp_demo.mock import MockSentinelMCPClient


UPWIND_TOOLS = {
    "posture": "Upwind_Cloud_Risk_Posture_Summary",
    "internet": "Upwind_Internet_Facing_Critical_Risk",
    "sensitive": "Upwind_Sensitive_Data_Exposure",
    "privilege": "Upwind_High_Privilege_Risk_Hunt",
    "vulnerability": "Upwind_Vulnerability_Hotspots",
    "detection": "Upwind_Detection_Risk_Triage",
}

TOOL_ROUTES = [
    (("internet", "public", "exposed", "public ip", "internet facing", "0.0.0.0", "blast radius"), UPWIND_TOOLS["internet"]),
    (("sensitive", "pii", "pci", "phi", "secrets", "data exposure", "data leak"), UPWIND_TOOLS["sensitive"]),
    (("privilege", "iam", "role", "admin", "assume role", "overprivileged", "permission"), UPWIND_TOOLS["privilege"]),
    (("vulnerability", "cve", "kev", "patch", "vuln", "log4j", "openssl", "spring"), UPWIND_TOOLS["vulnerability"]),
    (("detection", "runtime", "mitre", "tactic", "technique", "alert", "triage"), UPWIND_TOOLS["detection"]),
]

EXAMPLE_PROMPTS = [
    "Summarize Upwind cloud risk posture",
    "Show internet-facing critical risk in Upwind",
    "Find sensitive data exposure across cloud assets",
    "Hunt high-privilege risk in cloud",
    "Show vulnerability hotspots from Upwind",
    "Triage Upwind runtime detections",
]


def parse_json_env(name: str, default: dict[str, Any]) -> dict[str, Any]:
    raw = os.getenv(name)
    if not raw:
        return default
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"{name} must be valid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be a JSON object.")
    return value


def route(message: str) -> str:
    text = message.lower()
    for needles, tool in TOOL_ROUTES:
        if any(n in text for n in needles):
            return tool
    return UPWIND_TOOLS["posture"]


def print_examples() -> None:
    print("\nExample prompts:")
    for p in EXAMPLE_PROMPTS:
        print(f"  • {p}")
    print()


async def call_one(client, message: str, defaults: dict[str, Any]) -> MCPToolResult:
    tool = route(message)
    print(f"\n→ Tool: {tool}")
    result = await client.call_tool(tool, defaults)
    print(result.text)
    return result


async def run(mock: bool, single_prompt: str | None) -> int:
    load_dotenv()
    defaults = parse_json_env("MCP_DEFAULT_ARGUMENTS", {"workspaceId": "mock-workspace"})

    client = MockSentinelMCPClient() if mock else SentinelMCPClient()
    await client.connect()
    try:
        if single_prompt:
            await call_one(client, single_prompt, defaults)
            return 0
        print("Upwind Sentinel MCP demo — type a question, or 'quit' to exit.")
        print_examples()
        while True:
            try:
                msg = input("\nyou> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                break
            if not msg:
                continue
            if msg.lower() in {"quit", "exit", "q"}:
                break
            await call_one(client, msg, defaults)
    finally:
        await client.close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Upwind Sentinel MCP demo")
    parser.add_argument("--prompt", help="Single prompt to run then exit")
    parser.add_argument("--mock", action="store_true", help="Force mock mode (offline)")
    args = parser.parse_args()
    mock = args.mock or os.getenv("MCP_DEMO_MODE", "").lower() in {"mock", "offline", "demo"}
    return asyncio.run(run(mock=mock, single_prompt=args.prompt))


if __name__ == "__main__":
    sys.exit(main())
