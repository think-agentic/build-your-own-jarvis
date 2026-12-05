# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=0.40"]
# ///
"""STEP 1 - A chatbot. It can talk, but it can't DO anything.

Run:  export ANTHROPIC_API_KEY=sk-ant-...
      uv run 01_chat.py
Try:  "What's on my Notion task list?"  -> it can't know. No tools yet.
"""
import os
from anthropic import Anthropic

client = Anthropic()
MODEL = os.environ.get("JARVIS_MODEL", "claude-sonnet-5-5")
messages = []  # the conversation so far = the chatbot's only "memory"

while True:
    text = input("You: ").strip()
    if text.lower() in ("exit", "quit"):
        break
    messages.append({"role": "user", "content": text})

    reply = client.messages.create(
        model=MODEL,
        max_tokens=500,
        system="You are JARVIS, a helpful assistant. Keep answers short.",
        messages=messages,
    )

    answer = reply.content[0].text
    messages.append({"role": "assistant", "content": answer})
    print(f"JARVIS: {answer}\n")
