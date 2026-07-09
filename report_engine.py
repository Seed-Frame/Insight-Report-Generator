"""
Thin wrapper around the Claude API call. Kept separate from app.py so
the route handlers stay short and this logic is easy to test on its own.
"""

import json

from anthropic import Anthropic

from config import ANTHROPIC_API_KEY
from prompts import REPORT_SYSTEM_PROMPT, build_user_prompt

MODEL_NAME = "claude-sonnet-5"  # change here to try a different Claude model

_client = Anthropic(api_key=ANTHROPIC_API_KEY)


class ReportGenerationError(Exception):
    pass


def generate_report(client_name: str, industry: str, focus: str, raw_notes: str) -> dict:
    """Calls Claude and returns a dict matching the schema in prompts.py.
    Raises ReportGenerationError with a user-friendly message on failure."""
    try:
        message = _client.messages.create(
            model=MODEL_NAME,
            max_tokens=4000,
            system=REPORT_SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": build_user_prompt(client_name, industry, focus, raw_notes)}
            ],
        )
    except Exception as e:
        raise ReportGenerationError(f"Couldn't reach Claude: {e}")

    raw_text = message.content[0].text.strip()
    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    try:
        return json.loads(raw_text)
    except json.JSONDecodeError:
        raise ReportGenerationError("The model didn't return valid JSON. Try again with shorter input.")
