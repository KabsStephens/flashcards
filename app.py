import base64
import json

import anthropic
from flask import Flask, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024  # 30 MB upload limit

client = anthropic.Anthropic()  # uses ANTHROPIC_API_KEY or `ant auth login`

# The shape we want Claude's answer in: a list of question/answer cards.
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
                },
                "required": ["question", "answer"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["cards"],
    "additionalProperties": False,
}


def make_cards(pdf_bytes, count):
    pdf_b64 = base64.standard_b64encode(pdf_bytes).decode("utf-8")
    response = client.beta.messages.create(
        model="claude-opus-5-5",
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
                {
                    "type": "document",
                    "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64},
                },
                {
                    "type": "text",
                    "text": (
                        f"These are my course notes. Write {count} flashcards to help me "
                        "study for an exam on them. Cover the most important ideas, "
                        "definitions, formulas and facts. Keep each question clear and "
                        "each answer short (one to three sentences)."
                    ),
                },
            ],
        }],
    )
    if response.stop_reason == "refusal":
        raise ValueError("Claude declined to make cards from this document.")
    if response.stop_reason == "max_tokens":
        raise ValueError("The answer was cut off. Try asking for fewer cards.")
    text = [b.text for b in response.content if b.type == "text"][-1]
    return json.loads(text)["cards"]


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html", cards=None, error=None)

    pdf = request.files.get("pdf")
    if not pdf or not pdf.filename.lower().endswith(".pdf"):
        return render_template("index.html", cards=None, error="Please choose a PDF file.")

    try:
        count = max(5, min(int(request.form.get("count", 15)), 50))
    except ValueError:
        count = 15
    try:
        cards = make_cards(pdf.read(), count)
    except anthropic.AuthenticationError:
        error = "No Claude API credentials. See the README for how to sign in."
    except anthropic.BadRequestError as e:
        error = f"Claude couldn't read that PDF: {e.message}"
    except anthropic.RateLimitError:
        error = "Too many requests right now. Wait a minute and try again."
    except anthropic.APIConnectionError:
        error = "Couldn't reach Claude. Check your internet connection."
    except anthropic.APIStatusError as e:
        error = f"Claude API error ({e.status_code}). Try again later."
    except ValueError as e:
        error = str(e)
    else:
        return render_template("index.html", cards=cards, title=pdf.filename, error=None)
    return render_template("index.html", cards=None, error=error)


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
