# Build Your Own J.A.R.V.I.S.

> **JARVIS is an agent loop plus tools. MCP is how you give it tools.**

How a chatbot becomes a personal AI agent, in three small Python files. Each one fits on a screen.

Built live in the **Build with AI** series by [Think Agentic](https://think.buildershub.io), Episode 09.

| Step | File | What it adds | Try asking |
| --- | --- | --- | --- |
| 1 | `01_chat.py` | **A chatbot.** It talks, but it can't do anything. | "What's on my Notion task list?" (it can't know) |
| 2 | `02_agent.py` | **The loop + tools.** Tools are plain Python functions. | "Add 'call the dentist' to my tasks" |
| 3 | `03_agent_mcp_notion.py` | **Tools from MCP.** Notion's official MCP server gives the agent Notion's tools. Zero Notion code. | "Add a to-do 'Call the dentist on Monday' to my JARVIS Demo page" |

Steps 2 and 3 run **the same loop**. Only where the tools come from changes. That's the point of MCP.

## The loop

```
You: Add a to-do to my JARVIS Demo page
  🔁 loop 1: asking the model...
  🧠 model chose: API-post-search({"query": "JARVIS Demo"})
  📦 result: {...the page...}
  🔁 loop 2: asking the model...
  🧠 model chose: API-patch-block-children({...})
  ✋ approval needed ... Allow? [y/N] y
  📦 result: {...}
  🔁 loop 3: asking the model...
JARVIS: Added "Call the dentist on Monday" to JARVIS Demo.
```

1. Ask the model.
2. If it picks a tool, **your code** runs it (the model never touches your systems directly).
3. Send the result back. Repeat until it answers.
4. Anything that changes data waits for your "yes". That's the **V** (Verify) in J.A.R.V.I.S.

## Setup

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) (it installs Python and the packages for you), an [Anthropic API key](https://console.anthropic.com), and Node.js for step 3.

```bash
git clone https://github.com/<your-username>/build-your-own-jarvis.git
cd build-your-own-jarvis
export ANTHROPIC_API_KEY=sk-ant-...

uv run 01_chat.py
uv run 02_agent.py
```

### Step 3: connect Notion (about 2 minutes, free)

1. In Notion: **Developer tools → Personal access tokens → New token**, and copy it (`ntn_...`). An internal integration secret from notion.so/profile/integrations also works.
2. Create a page called **JARVIS Demo**. If the agent can't see it, open the page → **⋯ → Connections** and add your token or integration.
3. Run:
   ```bash
   export NOTION_TOKEN=ntn_...
   uv run 03_agent_mcp_notion.py
   ```
   The first run downloads Notion's MCP server with `npx`.

Use a model your key supports: `export JARVIS_MODEL=...` (default `claude-sonnet-5-5`).

## Make it yours

- Swap Notion for any other MCP server: change the `command` and `args` in step 3.
- Connect several servers at once: one MCP client per server, all tools in one list.
- Build your own MCP server for your business (orders, appointments, inventory). That's the next episode, and what we do in the [Practical Agentic AI cohort](https://think.buildershub.io/courses/practical-agentic-ai).

## Keep it safe

- Never commit your API keys. Use environment variables.
- Give tokens only the access the demo needs, and revoke them when you're done.
- Keep the approval step on anything that sends, changes or deletes.

## License

MIT
