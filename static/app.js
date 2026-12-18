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

// Feature 5: flashcards with flip, next/previous and shuffle
const data = document.getElementById("cards-data");
if (data) {
  let cards = JSON.parse(data.textContent);
  let index = 0;
  let showAnswer = false;
  const card = document.getElementById("card");

  function show() {
    const current = cards[index];
    document.getElementById("card-text").textContent = showAnswer ? current.answer : current.question;
    document.getElementById("card-label").textContent = showAnswer ? "Answer" : "Question";
    card.classList.toggle("answer", showAnswer);
    document.getElementById("position").textContent = `${index + 1} / ${cards.length}`;
  }
  function flip() { showAnswer = !showAnswer; show(); }
  function move(step) {
    index = (index + step + cards.length) % cards.length;
    showAnswer = false;
    show();
  }
  function shuffle() {
    for (let i = cards.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [cards[i], cards[j]] = [cards[j], cards[i]];
    }
    index = 0;
    showAnswer = false;
    show();
  }

  card.addEventListener("click", flip);
  document.getElementById("flip").addEventListener("click", flip);
  document.getElementById("prev").addEventListener("click", () => move(-1));
  document.getElementById("next").addEventListener("click", () => move(1));
  document.getElementById("shuffle").addEventListener("click", shuffle);
  document.addEventListener("keydown", (event) => {
    if (event.target.tagName === "INPUT" || event.target.tagName === "BUTTON") return;
    if (event.key === "ArrowRight") move(1);
    if (event.key === "ArrowLeft") move(-1);
    if (event.key === " ") { event.preventDefault(); flip(); }
  });
  show();
}
