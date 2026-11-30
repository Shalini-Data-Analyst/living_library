document.addEventListener("DOMContentLoaded", () => {
  const items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    }, {threshold: 0.08});
    items.forEach(item => observer.observe(item));
  } else {
    items.forEach(item => item.classList.add("is-visible"));
  }

  document.querySelectorAll("input[type='file']").forEach(input => {
    input.addEventListener("change", () => {
      if (!input.files || !input.files[0]) return;
      const file = input.files[0];
      const allowed = ["image/jpeg", "image/png", "image/webp"];
      if (!allowed.includes(file.type) || file.size > 2 * 1024 * 1024) {
        input.setCustomValidity("Choose a JPG, PNG, or WEBP image up to 2 MB.");
        input.reportValidity();
        input.value = "";
      } else {
        input.setCustomValidity("");
      }
    });
  });
});
