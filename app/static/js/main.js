// Mobile navigation toggle
const toggle = document.querySelector(".nav-toggle");
const nav = document.querySelector(".main-nav");
if (toggle && nav) {
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
  });
}

// Live character counter for the Contact Form message box.
// Server-side validation in validation.py is still the source of truth.
document.querySelectorAll("[data-counter-for]").forEach((hint) => {
  const field = document.querySelector(`[name="${hint.dataset.counterFor}"]`);
  if (!field) return;
  const update = () => {
    const n = field.value.trim().length;
    hint.textContent = `${n} / ${field.maxLength} characters (minimum 20)`;
  };
  field.addEventListener("input", update);
  update();
});
