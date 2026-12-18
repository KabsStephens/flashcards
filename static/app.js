// Feature 1: mobile menu toggle
const menuButton = document.getElementById("menu-toggle");
const nav = document.getElementById("site-nav");
menuButton.addEventListener("click", () => {
  const open = nav.classList.toggle("open");
  menuButton.setAttribute("aria-expanded", open);
});

// Feature 2: dark/light theme, saved in the browser
const themeButton = document.getElementById("theme-toggle");
function updateThemeButton() {
  const dark = document.documentElement.dataset.theme === "dark";
  themeButton.textContent = dark ? "Light mode" : "Dark mode";
}
themeButton.addEventListener("click", () => {
  const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("theme", next); } catch (e) {}
  updateThemeButton();
});
updateThemeButton();

// Feature 3: choose an AI provider; the choice is remembered (the key never is)
const form = document.getElementById("upload-form");
if (form) {
  const providerSelect = document.getElementById("provider");
  const keyInput = document.getElementById("api_key");

  function keyNeeded() {
    return providerSelect.selectedOptions[0].dataset.ready !== "yes";
  }
  function updateProvider() {
    document.getElementById("provider-name").textContent = providerSelect.selectedOptions[0].textContent;
    document.getElementById("key-optional").hidden = keyNeeded();
    try { localStorage.setItem("provider", providerSelect.value); } catch (e) {}
  }
  try {
    const saved = localStorage.getItem("provider");
    if (saved && providerSelect.querySelector(`option[value="${saved}"]`)) providerSelect.value = saved;
  } catch (e) {}
  providerSelect.addEventListener("change", () => { keyInput.value = ""; updateProvider(); });
  updateProvider();

  // Feature 4: upload form validation
  const formError = document.getElementById("form-error");
  form.addEventListener("submit", (event) => {
    const file = document.getElementById("pdf").files[0];
    const count = Number(document.getElementById("count").value);
    let message = "";
    if (!file) message = "Please choose a PDF file.";
    else if (!file.name.toLowerCase().endsWith(".pdf")) message = "That file isn't a PDF.";
    else if (file.size > 30 * 1024 * 1024) message = "That PDF is bigger than 30 MB.";
    else if (!(count >= 5 && count <= 50)) message = "Choose between 5 and 50 cards.";
    else if (keyNeeded() && !keyInput.value.trim()) message = `Please paste your ${providerSelect.selectedOptions[0].textContent} API key.`;

    if (message) {
      event.preventDefault();
      formError.textContent = message;
      formError.hidden = false;
      return;
    }
    formError.hidden = true;
    document.getElementById("loading").hidden = false;
    form.querySelector("button[type=submit]").disabled = true;
  });
}

// Feature 5: multiple-choice study mode with score and review of missed questions
const data = document.getElementById("cards-data");
if (data) {
  const allCards = JSON.parse(data.textContent);
  const $ = (id) => document.getElementById(id);
  let deck, index, chosen;  // chosen[i] = the option the student picked for question i

  function shuffled(list) {
    const copy = list.slice();
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  // Each card gets its answers in a random order, so the right one isn't always first.
  function start(cards) {
    deck = cards.map((c) => ({ ...c, options: shuffled([c.answer, ...c.wrong_answers]) }));
    index = 0;
    chosen = new Array(deck.length).fill(null);
    $("summary").hidden = true;
    show();
  }

  function score() {
    const answered = chosen.filter((c) => c !== null).length;
    const right = deck.filter((c, i) => chosen[i] === c.answer).length;
    return { answered, right };
  }

  function show() {
    const card = deck[index];
    const pick = chosen[index];
    $("card-text").textContent = card.question;
    $("position").textContent = `${index + 1} of ${deck.length}`;

    const options = $("options");
    options.innerHTML = "";
    card.options.forEach((text, n) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "option";
      const letter = document.createElement("span");
      letter.className = "letter";
      letter.textContent = "ABCD"[n];
      button.append(letter, document.createTextNode(text));
      if (pick !== null) {
        button.disabled = true;
        if (text === card.answer) button.classList.add("correct");
        else if (text === pick) button.classList.add("wrong");
      }
      button.addEventListener("click", () => choose(text));
      options.append(button);
    });

    const feedback = $("feedback");
    if (pick === null) {
      feedback.hidden = true;
    } else {
      const right = pick === card.answer;
      feedback.className = "feedback " + (right ? "good" : "bad");
      feedback.textContent = (right ? "Correct! " : `Not quite. The answer is: ${card.answer}. `) + (card.explanation || "");
      feedback.hidden = false;
    }

    const { answered, right } = score();
    $("score").textContent = `Score: ${right} / ${answered}`;
    $("prev").disabled = index === 0;
    $("next").textContent = index === deck.length - 1 ? "See results" : "Next";
  }

  function choose(text) {
    if (chosen[index] !== null) return;
    chosen[index] = text;
    show();
  }

  function showSummary() {
    const { answered, right } = score();
    const missed = deck.length - right;
    $("summary-title").textContent = `You got ${right} out of ${deck.length}`;
    $("summary-text").textContent =
      answered < deck.length ? `You skipped ${deck.length - answered} question(s); they count as missed.`
      : missed === 0 ? "Perfect score. Well done!"
      : "Practise the ones you missed until you get them all right.";
    $("retry-missed").hidden = missed === 0;
    $("summary").hidden = false;
    $("summary").scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function move(step) {
    if (step > 0 && index === deck.length - 1) return showSummary();
    index = Math.max(0, Math.min(deck.length - 1, index + step));
    show();
  }

  $("prev").addEventListener("click", () => move(-1));
  $("next").addEventListener("click", () => move(1));
  $("shuffle").addEventListener("click", () => start(shuffled(allCards)));
  $("restart").addEventListener("click", () => start(allCards));
  $("retry-missed").addEventListener("click", () => {
    const missed = deck.filter((c, i) => chosen[i] !== c.answer);
    start(missed.map(({ options, ...c }) => c));
  });
  document.addEventListener("keydown", (event) => {
    if (event.target.tagName === "INPUT") return;
    if (event.key === "ArrowRight") move(1);
    if (event.key === "ArrowLeft") move(-1);
    const n = Number(event.key);
    if (n >= 1 && n <= deck[index].options.length) choose(deck[index].options[n - 1]);
  });

  start(allCards);
}
