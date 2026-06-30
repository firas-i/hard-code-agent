# AI Knowledge Assistant

A Claude-powered agent that answers questions grounded in your own business
documents — an internal helpdesk or customer-FAQ bot you can point at any folder
of Markdown/text files. It answers **only** from the documents you give it and
says when it doesn't know, instead of making things up.

Built as a demonstration of practical AI automation: connecting the Claude API
to a real business workflow, with the engineering details done properly.

## What it does

- Loads every document in the `knowledge/` folder as the assistant's context.
- Answers your questions in a chat loop, citing the document each answer came from.
- Remembers the conversation, so follow-up questions work naturally.
- Refuses to guess when the answer isn't in the documents.

Out of the box it's loaded with sample docs for a fictional coffee roaster, so
you can try it immediately — then swap in any real documents.

## How it's built

| Concern | Choice |
|---|---|
| Model | `claude-opus-4-8` (Anthropic's most capable model) |
| Reasoning | Adaptive thinking — Claude decides how much to reason per question |
| Responsiveness | Streaming responses, token by token |
| Cost control | **Prompt caching** — the document context is cached, so every question after the first bills it at ~10% of input price |
| Safety | Grounded answers only; the system prompt forbids guessing |

The code is a single, readable file (`assistant.py`) with no framework — just the
official `anthropic` SDK.

## Setup

Requires Python 3.9+.

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add your Anthropic API key
cp .env.example .env
# then edit .env and paste your key from https://console.anthropic.com/

# 3. Run it
python assistant.py
```

Then ask things like:

- *"Do you ship to Saudi Arabia and how long does it take?"*
- *"Can I return an opened bag of coffee?"*
- *"What grind should I pick for a French press?"*
- *"Do you offer decaf in dark roast?"* — (the assistant will say it's medium only)

Type `exit` to quit.

## Use it on your own content

Delete the sample files in `knowledge/` and drop in your own `.md` or `.txt`
files — product docs, policies, an FAQ, an internal handbook. No code changes
needed; the assistant picks up whatever is in the folder on the next run.

> The "served from cache" note prints once the combined documents exceed
> ~4,096 tokens — the point at which prompt caching activates.

## Possible extensions

This is a focused demo; in a client build it would typically grow into:

- A web or chat UI (Slack, WhatsApp, website widget) instead of the terminal
- PDF / DOCX ingestion and larger document sets
- Source-link citations back to the original document
- Logging and analytics on what customers ask

## License

MIT — sample project, free to reuse.
