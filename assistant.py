"""
AI Knowledge Assistant
======================

A Claude-powered agent that answers questions grounded in *your* business
documents. Drop Markdown or text files into the `knowledge/` folder, then ask
questions in plain language — the assistant answers only from those documents
and says when it doesn't know, instead of making things up.

Why it's built this way:
- Model: claude-opus-4-8 (Anthropic's most capable model).
- Adaptive thinking: Claude decides how much to reason per question.
- Streaming: answers appear token-by-token for a responsive feel.
- Prompt caching: the (unchanging) document context is cached, so every
  question after the first bills it at ~10% of the input price.

Run: see README.md.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

MODEL = "claude-opus-4-8"
KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"

SYSTEM_INSTRUCTIONS = (
    "You are a knowledge assistant for a small business. Answer the user's "
    "questions using ONLY the reference documents provided below. If the answer "
    "is not in the documents, say so plainly and do not guess. Be concise and "
    "friendly, and name the document you drew each answer from."
)


def load_knowledge(directory: Path) -> str:
    """Concatenate every Markdown/text file in the knowledge directory."""
    files = sorted(directory.glob("*.md")) + sorted(directory.glob("*.txt"))
    if not files:
        sys.exit(
            f"No documents found in {directory}.\n"
            "Add some .md or .txt files to the knowledge/ folder and try again."
        )
    parts = [
        f"### Document: {f.name}\n{f.read_text(encoding='utf-8')}" for f in files
    ]
    return "\n\n".join(parts)


def build_system(knowledge: str) -> list[dict]:
    """System prompt as cacheable blocks: instructions + (cached) knowledge base.

    The cache_control marker on the last block caches the whole prefix, so
    repeat questions reuse the document context at ~10% of the input cost.
    (Caching activates once the cached prefix exceeds ~4,096 tokens.)
    """
    return [
        {"type": "text", "text": SYSTEM_INSTRUCTIONS},
        {
            "type": "text",
            "text": f"Reference documents:\n\n{knowledge}",
            "cache_control": {"type": "ephemeral"},
        },
    ]


def main() -> None:
    load_dotenv()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit(
            "ANTHROPIC_API_KEY is not set.\n"
            "Copy .env.example to .env and add your key, or export it in your shell."
        )

    client = anthropic.Anthropic()
    system = build_system(load_knowledge(KNOWLEDGE_DIR))
    messages: list[dict] = []

    print("AI Knowledge Assistant — ask a question, or type 'exit' to quit.\n")

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not question:
            continue
        if question.lower() in {"exit", "quit"}:
            break

        messages.append({"role": "user", "content": question})

        print("\nAssistant: ", end="", flush=True)
        with client.messages.stream(
            model=MODEL,
            max_tokens=2048,
            system=system,
            messages=messages,
            thinking={"type": "adaptive"},
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
            final = stream.get_final_message()
        print()

        # Keep the reply in history so follow-up questions have context.
        answer = "".join(b.text for b in final.content if b.type == "text")
        messages.append({"role": "assistant", "content": answer})

        # Surface caching at work — proof the cost optimization is real.
        cached = getattr(final.usage, "cache_read_input_tokens", 0) or 0
        if cached:
            print(f"  [{cached} document tokens served from cache]\n")
        else:
            print()


if __name__ == "__main__":
    main()
