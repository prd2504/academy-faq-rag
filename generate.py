"""Grounded generation, fail-closed. Same design instinct as the finance parser:
if the retrieved context doesn't actually contain the answer, say so, rather
than let the model pattern-match its way to a plausible-sounding guess."""
import os
import urllib.request
import json

SYSTEM = (
    "You answer questions about a badminton academy using ONLY the context "
    "given below. If the context does not contain the answer, respond exactly "
    "with: I don't have that information. Never guess, never use outside "
    "knowledge, never soften a missing answer into a vague one.\n\nCONTEXT:\n{context}"
)


def generate(question, context):
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return None, "NO_API_KEY"
    body = json.dumps({
        "model": os.environ.get("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        "max_tokens": 200,
        "system": SYSTEM.format(context=context),
        "messages": [{"role": "user", "content": question}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        headers={
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        j = json.loads(resp.read())
    text = "".join(b.get("text", "") for b in j.get("content", []))
    return text.strip(), None
