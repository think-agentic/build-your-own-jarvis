# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=0.40"]
# ///
"""STEP 2 - An agent = the model + a LOOP + TOOLS.

The model can't touch the world, so we give it tools (normal Python functions)
and run a loop: ask the model -> it picks a tool -> we run it -> send the result back -> repeat.

Run:  uv run 02_agent.py
Try:  "What time is it?"   "Add 'call the dentist' to my tasks"   "What's on my task list?"
"""
import json
import os
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic

client = Anthropic()
MODEL = os.environ.get("JARVIS_MODEL", "claude-sonnet-5-5")
TASKS = Path(__file__).with_name("tasks.json")


# ---------- 1. TOOLS: plain Python functions ----------
def get_time() -> str:
    return datetime.now().strftime("%A %d %B %Y, %I:%M %p")


def add_task(title: str) -> str:
    tasks = json.loads(TASKS.read_text()) if TASKS.exists() else []
    tasks.append(title)
    TASKS.write_text(json.dumps(tasks, indent=2))
    return f"Added: {title}"


def list_tasks() -> str:
    return TASKS.read_text() if TASKS.exists() else "[] (no tasks yet)"


FUNCTIONS = {"get_time": get_time, "add_task": add_task, "list_tasks": list_tasks}

# ...and a description of each, so the model knows when to use it
TOOLS = [
    {"name": "get_time", "description": "Get the current date and time.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "add_task", "description": "Add a task to the user's to-do list.",
     "input_schema": {"type": "object", "properties": {"title": {"type": "string"}}, "required": ["title"]}},
    {"name": "list_tasks", "description": "Show the user's to-do list.",
     "input_schema": {"type": "object", "properties": {}}},
]


# ---------- 2. THE LOOP ----------
def run_agent(messages: list) -> str:
    for step in range(1, 11):
        print(f"  🔁 loop {step}: asking the model...")
        reply = client.messages.create(model=MODEL, max_tokens=800, tools=TOOLS, messages=messages,
                                       system="You are JARVIS. Use your tools. Keep answers short.")
        messages.append({"role": "assistant", "content": reply.content})

        tool_calls = [b for b in reply.content if b.type == "tool_use"]
        if not tool_calls:  # no tool needed -> final answer
            return "".join(b.text for b in reply.content if b.type == "text")

        results = []
        for call in tool_calls:
            print(f"  🧠 model chose: {call.name}({json.dumps(call.input)})")
            output = FUNCTIONS[call.name](**call.input)  # WE run the tool, not the model
            print(f"  📦 result: {output}")
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
        messages.append({"role": "user", "content": results})  # feed results back, loop again
    return "Stopped: too many steps."


if __name__ == "__main__":
    messages = []
    while True:
        text = input("You: ").strip()
        if text.lower() in ("exit", "quit"):
            break
        messages.append({"role": "user", "content": text})
        print(f"JARVIS: {run_agent(messages)}\n")
