# Study flashcards

A small website for university students: upload a lecture PDF and Claude (Anthropic's AI model) writes question-and-answer flashcards to revise with.

**Live site:** _add your Render link here_

## Features

- Two pages, "Make cards" and "How it works", with a shared navigation bar
- Flashcards you can flip, move through with Previous/Next or the arrow keys, and shuffle
- Dark/light theme, remembered in your browser
- Upload form that checks the file before sending it
- Mobile layout with a menu toggle

## Built with

Flask (Python), HTML, CSS (Flexbox and Grid), JavaScript and the Claude API.

## Run it on your computer

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # your key from console.anthropic.com
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000

## Deploy on Render

1. Push this repository to GitHub.
2. On render.com choose **New > Blueprint** and pick the repository. Render reads `render.yaml`.
3. When asked, paste your Claude API key as `ANTHROPIC_API_KEY`.
