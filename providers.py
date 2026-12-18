"""Make flashcards from a PDF with Claude, OpenAI or Gemini.

Each make_cards_* function takes the PDF bytes, the number of cards and an
optional API key (None means "use the key set on the server"), and returns a
list of {"question", "answer", "wrong_answers", "explanation"} dicts. Anything that goes wrong is
raised as CardError with a message that is safe to show the user.
"""
import base64
import json
import os

import anthropic
import openai
from google import genai
from google.genai import errors as genai_errors

# Change these with environment variables if a newer model comes out.
MODELS = {
    "claude": os.environ.get("CLAUDE_MODEL", "claude-opus-5-5"),
    "openai": os.environ.get("OPENAI_MODEL", "gpt-6.3-astra"),
    "gemini": os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
}

# Where each provider's server-side key comes from.
KEY_ENV = {
    "claude": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "gemini": "GEMINI_API_KEY",
}

NAMES = {"claude": "Claude", "openai": "OpenAI", "gemini": "Gemini"}

# The shape we want every model to answer in.
CARD_SCHEMA = {
    "type": "object",
    "properties": {
        "cards": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                    "wrong_answers": {"type": "array", "items": {"type": "string"}},
                    "explanation": {"type": "string"},
                },
                "required": ["question", "answer", "wrong_answers", "explanation"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["cards"],
    "additionalProperties": False,
}


class CardError(Exception):
    pass


def prompt(count, avoid=()):
    text = (
        f"These are my course notes. Write {count} multiple-choice questions to "
        "help me study for an exam on them. Cover the most important ideas, "
        "definitions, formulas and facts.\n\n"
        "For each question give:\n"
        "- answer: the one correct answer\n"
        "- wrong_answers: exactly 3 wrong answers that a student who hasn't "
        "studied might believe. Make them similar in length and style to the "
        "correct answer, so the right one doesn't stand out.\n"
        "- explanation: one short sentence saying why the correct answer is right.\n\n"
        "Keep every answer short (a few words to one sentence). Don't use "
        "'all of the above' or 'none of the above'."
    )
    if avoid:
        text += "\n\nI already have these questions, so write different ones:\n" + "\n".join(
            f"- {q}" for q in avoid)
    return text


def parse_cards(text):
    try:
        cards = json.loads(text)["cards"]
    except (TypeError, ValueError, KeyError):
        raise CardError("The AI's answer wasn't in the expected format. Please try again.")
    # Keep only usable questions: a correct answer plus at least one wrong one.
    cards = [c for c in cards if c.get("answer") and c.get("wrong_answers")]
    for c in cards:
        c["wrong_answers"] = [w for w in c["wrong_answers"] if w and w != c["answer"]][:3]
    cards = [c for c in cards if c["wrong_answers"]]
    if not cards:
        raise CardError("The AI didn't return any usable questions. Please try again.")
    return cards


def server_has_key(provider):
    return bool(os.environ.get(KEY_ENV[provider]))


# ---------- Claude (Anthropic) ----------

def make_cards_claude(pdf_bytes, count, api_key=None, avoid=()):
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    pdf_b64 = base64.standard_b64encode(pdf_bytes).decode("utf-8")
    try:
        response = client.beta.messages.create(
            model=MODELS["claude"],
            max_tokens=16000,
            output_config={
                "effort": "medium",
                "format": {"type": "json_schema", "schema": CARD_SCHEMA},
            },
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "document",
                     "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64}},
                    {"type": "text", "text": prompt(count, avoid)},
                ],
            }],
        )
    except anthropic.AuthenticationError:
        raise CardError("That Claude API key didn't work. Check it and try again.")
    except anthropic.BadRequestError as e:
        raise CardError(f"Claude couldn't read that PDF: {e.message}")
    except anthropic.RateLimitError:
        raise CardError("Too many requests to Claude right now. Wait a minute and try again.")
    except anthropic.APIConnectionError:
        raise CardError("Couldn't reach Claude. Check your internet connection.")
    except anthropic.APIStatusError as e:
        raise CardError(f"Claude API error ({e.status_code}). Try again later.")

    if response.stop_reason == "refusal":
        raise CardError("Claude declined to make cards from this document.")
    if response.stop_reason == "max_tokens":
        raise CardError("The answer was cut off. Try asking for fewer cards.")
    texts = [b.text for b in response.content if b.type == "text"]
    return parse_cards(texts[-1] if texts else None)


# ---------- OpenAI ----------

def make_cards_openai(pdf_bytes, count, api_key=None, avoid=()):
    client = openai.OpenAI(api_key=api_key) if api_key else openai.OpenAI()
    pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")
    try:
        response = client.responses.create(
            model=MODELS["openai"],
            input=[{
                "role": "user",
                "content": [
                    {"type": "input_file", "filename": "notes.pdf",
                     "file_data": f"data:application/pdf;base64,{pdf_b64}"},
                    {"type": "input_text", "text": prompt(count, avoid)},
                ],
            }],
            text={"format": {"type": "json_schema", "name": "flashcards",
                             "schema": CARD_SCHEMA, "strict": True}},
        )
    except openai.AuthenticationError:
        raise CardError("That OpenAI API key didn't work. Check it and try again.")
    except openai.BadRequestError as e:
        raise CardError(f"OpenAI couldn't read that PDF: {e.message}")
    except openai.RateLimitError:
        raise CardError("Too many requests to OpenAI right now, or your account is out of credit.")
    except openai.APIConnectionError:
        raise CardError("Couldn't reach OpenAI. Check your internet connection.")
    except openai.APIStatusError as e:
        raise CardError(f"OpenAI API error ({e.status_code}). Try again later.")

    if response.status == "incomplete":
        raise CardError("The answer was cut off. Try asking for fewer cards.")
    if not response.output_text:
        raise CardError("OpenAI declined to make cards from this document.")
    return parse_cards(response.output_text)


# ---------- Gemini (Google) ----------

def make_cards_gemini(pdf_bytes, count, api_key=None, avoid=()):
    client = genai.Client(api_key=api_key) if api_key else genai.Client()
    try:
        response = client.models.generate_content(
            model=MODELS["gemini"],
            contents=[
                genai.types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
                prompt(count, avoid),
            ],
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
                response_json_schema=CARD_SCHEMA,
            ),
        )
    except genai_errors.ClientError as e:
        if e.code in (401, 403) or "API key" in str(e.message):
            raise CardError("That Gemini API key didn't work. Check it and try again.")
        if e.code == 429:
            raise CardError("Too many requests to Gemini right now. Wait a minute and try again.")
        raise CardError(f"Gemini couldn't read that PDF: {e.message}")
    except genai_errors.APIError as e:
        raise CardError(f"Gemini API error ({e.code}). Try again later.")

    if not response.text:
        raise CardError("Gemini declined to make cards from this document.")
    return parse_cards(response.text)


MAKERS = {
    "claude": make_cards_claude,
    "openai": make_cards_openai,
    "gemini": make_cards_gemini,
}


QUESTIONS_PER_PDF = 20
EXTRA_TRIES = 2  # times to ask again if the AI returns fewer usable questions


def make_cards(provider, pdf_bytes, api_key=None, count=QUESTIONS_PER_PDF):
    if provider not in MAKERS:
        raise CardError("Please choose Claude, OpenAI or Gemini.")
    if not api_key and not server_has_key(provider):
        raise CardError(f"Please paste your {NAMES[provider]} API key.")

    make = MAKERS[provider]
    cards = make(pdf_bytes, count, api_key)
    for _ in range(EXTRA_TRIES):
        cards = unique(cards)
        if len(cards) >= count:
            break
        have = [c["question"] for c in cards]
        try:
            cards += make(pdf_bytes, count - len(cards), api_key, avoid=have)
        except CardError:
            break  # keep the questions we already have
    return unique(cards)[:count]


def unique(cards):
    seen, result = set(), []
    for c in cards:
        key = c["question"].strip().lower()
        if key not in seen:
            seen.add(key)
            result.append(c)
    return result
