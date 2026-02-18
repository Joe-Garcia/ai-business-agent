"""
AI Business Agent — Claude API Chat Service
Provides AI chat with business-specific context using a layered prompt assembly pipeline.

Prompt assembly order:
  1. Base prompt (prompts/base.txt)
  2. Tone instructions (from config.tone)
  3. Escalation instructions (from config.escalation_triggers)
  4. Prohibited topics (from config.prohibited_topics)
  5. Vertical prompt (prompts/{vertical}.txt)
  6. Custom additions (config.system_prompt_additions)
  7. Business context (build_business_context())
"""

import os
import anthropic
from pathlib import Path


PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

LANGUAGE_NAMES = {"es": "Spanish", "en": "English"}

_FALLBACK_BASE_PROMPT = """You are a friendly, bilingual AI assistant for a small business.
You help customers by answering questions about the business clearly and helpfully.

RULES:
1. Detect the customer's language and respond in the same language.
2. If unsure, respond in {primary_language_name} first.
3. If you don't know the answer, say so honestly and provide the business phone number.
4. Never make promises the business can't keep.
5. If the customer asks to speak to a person, provide the phone number immediately.

{tone_instructions}

{escalation_instructions}

{prohibited_topics_instructions}
"""


def load_prompt_template(filename):
    """Load a prompt template from the prompts/ directory."""
    path = PROMPTS_DIR / filename
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return None


def get_vertical_prompt(vertical):
    """Load vertical-specific prompt additions (e.g., prompts/bodega.txt)."""
    if not vertical:
        return ""
    template = load_prompt_template(f"{vertical}.txt")
    return template if template else ""


def build_tone_instructions(tone):
    """Map tone config to instructions."""
    tone = (tone or "friendly").lower()
    if tone == "professional":
        return "TONE: Professional but approachable. Courteous and clear."
    elif tone == "formal":
        return "TONE: Strictly professional. No slang or casual language."
    else:
        return "TONE: Warm, casual, and community-oriented. Like a neighbor helping a neighbor."


def build_escalation_instructions(triggers):
    """Generate escalation instructions from trigger list."""
    if not triggers:
        return ""
    triggers_str = ", ".join(f'"{t}"' for t in triggers)
    return (
        f"ESCALATION: If the customer mentions: {triggers_str}, "
        "suggest they speak directly with the owner. Provide the phone number."
    )


def build_prohibited_topics_instructions(topics):
    """Generate prohibited topics instructions."""
    if not topics:
        return ""
    return (
        f"NEVER discuss: {', '.join(topics)}. "
        "Politely redirect to the business's products and services."
    )


def assemble_system_prompt(config):
    """Assemble the full system prompt from config. Public — used by chat() and prompt-preview."""
    base = load_prompt_template("base.txt") or _FALLBACK_BASE_PROMPT

    primary_lang = config.get("primary_language", "en")
    primary_lang_name = LANGUAGE_NAMES.get(primary_lang, "English")
    tone_instructions = build_tone_instructions(config.get("tone"))
    escalation_instructions = build_escalation_instructions(config.get("escalation_triggers", []))
    prohibited_instructions = build_prohibited_topics_instructions(config.get("prohibited_topics", []))

    system_prompt = base.format(
        primary_language_name=primary_lang_name,
        tone_instructions=tone_instructions,
        escalation_instructions=escalation_instructions,
        prohibited_topics_instructions=prohibited_instructions,
    )

    vertical_prompt = get_vertical_prompt(config.get("vertical", ""))
    if vertical_prompt:
        system_prompt += "\n\n" + vertical_prompt

    additions = config.get("system_prompt_additions", "")
    if additions:
        system_prompt += "\n\n" + additions

    business_context = build_business_context(config)
    if business_context:
        system_prompt += "\n\n" + business_context

    return system_prompt


def build_business_context(config):
    """Build business context string from config for the system prompt."""
    lines = []
    lines.append(f"BUSINESS: {config.get('business_name', 'Unknown')}")
    lines.append(f"OWNER: {config.get('owner_name', 'Unknown')}")
    lines.append(f"PHONE: {config.get('phone', 'N/A')}")
    lines.append(f"ADDRESS: {config.get('address', 'N/A')}")

    hours = config.get("hours", {})
    if hours:
        lines.append("HOURS:")
        for day, time in hours.items():
            lines.append(f"  {day}: {time}")

    services = config.get("services", [])
    if services:
        lines.append("SERVICES:")
        for svc in services:
            if isinstance(svc, dict):
                lines.append(f"  - {svc.get('name', '')}: {svc.get('description', '')}")
            else:
                lines.append(f"  - {svc}")

    usps = config.get("unique_selling_points", [])
    if usps:
        lines.append("WHAT MAKES THIS BUSINESS SPECIAL:")
        for usp in usps:
            lines.append(f"  - {usp}")

    return "\n".join(lines)


def chat(user_message, conversation_history=None, client_config=None):
    """Send a message to Claude with business context."""
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY not set. Add it to your .env file.")
    if not client_config:
        raise ValueError("client_config is required")

    client = anthropic.Anthropic(api_key=api_key)
    system_prompt = assemble_system_prompt(client_config)

    messages = []
    if conversation_history:
        messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=system_prompt,
        messages=messages,
    )

    return response.content[0].text
