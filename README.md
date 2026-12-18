# Study flashcards

A small website for university students: upload a lecture PDF and an AI writes 20 multiple-choice questions to test yourself with. It works with **Claude, OpenAI or Gemini**: visitors pick one and paste their own API key.

**Live site:** _add your Render link here_

## Features

- Sample quiz at `/sample` so anyone can try study mode without an API key
- Three pages, "Make cards", "Sample quiz" and "How it works", with a shared navigation bar
- Multiple-choice study mode: pick an answer, see if it's right with an explanation, keep score, then practise only the questions you missed
- Choice of AI (Claude, OpenAI or Gemini), remembered in your browser; API keys are never saved
- Dark/light theme, remembered in your browser
- Upload form that checks the file before sending it
- Mobile layout with a menu toggle

## Built with

Flask (Python), HTML, CSS (Flexbox and Grid), JavaScript, and the Claude, OpenAI and Gemini APIs. The AI code is in `providers.py`.

## Run it on your computer

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
# Optional: set a key so you don't have to paste it each time
export ANTHROPIC_API_KEY=...   # or OPENAI_API_KEY / GEMINI_API_KEY
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000

## Deploy on Render

1. Push this repository to GitHub.
2. On render.com choose **New > Blueprint** and pick the repository. Render reads `render.yaml`.
3. Render asks for `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` and `GEMINI_API_KEY`. Leave them empty so visitors use their own keys. If you fill one in, everyone who visits uses it and you pay for their cards.

## Models

Defaults are `claude-opus-5-5`, `gpt-6.3-astra` and `gemini-3.8-flash`. To change one, set `CLAUDE_MODEL`, `OPENAI_MODEL` or `GEMINI_MODEL`.
