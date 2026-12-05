# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=0.40", "mcp>=2.3,<3"]
# ///
"""STEP 3 - Same agent, but the tools come from an MCP server: Notion's official one.

We write ZERO Notion code. MCP gives the agent Notion's tools; the loop is the same as step 2.

Setup (2 minutes):
  1. Notion -> Developer tools -> Personal access tokens -> New token -> copy it (ntn_...)
     (or an internal integration secret from notion.so/profile/integrations)
  2. If it can't see your page: open the page -> ... -> Connections -> add it
Run:
  export ANTHROPIC_API_KEY=sk-ant-...
  export NOTION_TOKEN=ntn_...
  uv run 03_agent_mcp_notion.py     (needs Node.js for npx)
Try:
  "Search my Notion for the page called JARVIS Demo"
  "Add a to-do 'Call the dentist on Monday' to that page"
"""
import asyncio
import json
import os
import re

from anthropic import AsyncAnthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

client = AsyncAnthropic()
MODEL = os.environ.get("JARVIS_MODEL", "claude-sonnet-5-5")

# ---------- 1. TOOLS: from an MCP server instead of our own functions ----------
NOTION = StdioServerParameters(
    command="npx",
    args=["-y", "@notionhq/notion-mcp-server"],
    env={**os.environ, "NOTION_TOKEN": os.environ.get("NOTION_TOKEN", "")},
)

# ---------- 2. HOUSE RULES: anything that changes Notion needs your "yes" ----------
WRITES = re.compile(r"(patch|delete|update|create|move|post-page)", re.I)  # search is read-only


def approved(name: str, args: dict) -> bool:
    print(f"  ✋ approval needed: {name} {json.dumps(args)[:200]}")
    return input("     Allow? [y/N] ").strip().lower() in ("y", "yes")


# ---------- 3. THE LOOP: identical to step 2, tools now run through MCP ----------
async def run_agent(session: ClientSession, tools: list, messages: list) -> str:
    for step in range(1, 11):
        print(f"  🔁 loop {step}: asking the model...")
        reply = await client.messages.create(model=MODEL, max_tokens=1500, tools=tools, messages=messages,
                                             system="You are JARVIS. Use your Notion tools. Keep answers short.")
        messages.append({"role": "assistant", "content": reply.content})

        tool_calls = [b for b in reply.content if b.type == "tool_use"]
        if not tool_calls:
            return "".join(b.text for b in reply.content if b.type == "text")

        results = []
        for call in tool_calls:
            print(f"  🧠 model chose: {call.name}({json.dumps(call.input)[:200]})")
            if WRITES.search(call.name) and not approved(call.name, call.input):
                output = "The user denied this action."
            else:
                result = await session.call_tool(call.name, call.input)  # MCP runs the tool
                output = "\n".join(getattr(c, "text", "") for c in result.content)
            print(f"  📦 result: {output[:200]}{'...' if len(output) > 200 else ''}")
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
        messages.append({"role": "user", "content": results})
    return "Stopped: too many steps."


async def main():
    async with stdio_client(NOTION) as (read, write):
        async with ClientSession(read, write) as session:  # our MCP client
            await session.initialize()
            mcp_tools = (await session.list_tools()).tools
            tools = [{"name": t.name, "description": (t.description or "")[:1000],
                      "input_schema": getattr(t, "input_schema", None) or getattr(t, "inputSchema", {})}
                     for t in mcp_tools]
            print(f"🔌 Notion MCP connected: {len(tools)} tools -> {', '.join(t['name'] for t in tools[:6])}...\n")

            messages = []
            while True:
                text = input("You: ").strip()
                if text.lower() in ("exit", "quit"):
                    break
                messages.append({"role": "user", "content": text})
                print(f"JARVIS: {await run_agent(session, tools, messages)}\n")


if __name__ == "__main__":
    asyncio.run(main())
