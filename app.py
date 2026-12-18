from flask import Flask, render_template, request

from providers import NAMES, CardError, make_cards, server_has_key

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024  # 30 MB upload limit


def upload_page(error=None):
    # Tell the page which providers already have a key on the server,
    # so visitors only need to paste one for the others.
    ready = {p: server_has_key(p) for p in NAMES}
    return render_template("index.html", cards=None, error=error, names=NAMES, ready=ready)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return upload_page()

    pdf = request.files.get("pdf")
    if not pdf or not pdf.filename.lower().endswith(".pdf"):
        return upload_page("Please choose a PDF file.")

    try:
        count = max(5, min(int(request.form.get("count", 15)), 50))
    except ValueError:
        count = 15

    provider = request.form.get("provider", "claude")
    api_key = request.form.get("api_key", "").strip() or None  # used once, never saved

    try:
        cards = make_cards(provider, pdf.read(), count, api_key)
    except CardError as e:
        return upload_page(str(e))
    return render_template("index.html", cards=cards, title=pdf.filename,
                           made_by=NAMES[provider], error=None)


@app.route("/about")
def about():
    return render_template("about.html")


if __name__ == "__main__":
    app.run(debug=True)
