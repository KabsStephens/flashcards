# Study flashcards

Upload a course PDF, and Claude writes question-and-answer flashcards from it.

## Run it

```bash
cd flashcards
.venv/bin/pip install -r requirements.txt   # only needed on a new machine
export ANTHROPIC_API_KEY=sk-ant-...         # your key from console.anthropic.com
.venv/bin/python app.py
```

Then open http://127.0.0.1:5000

Click a card (or press Space) to flip it. Use the arrow keys to move between cards.
