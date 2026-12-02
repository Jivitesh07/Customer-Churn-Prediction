document.addEventListener("DOMContentLoaded", () => {
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  if (menuToggle && sidebar) menuToggle.addEventListener("click", () => sidebar.classList.toggle("open"));

  document.querySelectorAll("[data-copy]").forEach(button => {
    button.addEventListener("click", async () => {
      const original = button.textContent;
      try {
        await navigator.clipboard.writeText(button.dataset.copy);
        button.textContent = "Copied!";
      } catch {
        button.textContent = "Select SQL to copy";
      }
      setTimeout(() => button.textContent = original, 1600);
    });
  });

  const form = document.getElementById("predictionForm");
  if (form) {
    form.addEventListener("submit", event => {
      const tenure = Number(form.elements.tenure.value);
      const monthly = Number(form.elements.monthly.value);
      const total = Number(form.elements.total.value);
      if (tenure < 0 || tenure > 100 || monthly < 0 || total < 0) {
        event.preventDefault();
        alert("Check tenure and charges. Values must be non-negative and tenure must be 0–100 months.");
      }
    });
  }
});
