document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("password");
  const toggle = document.getElementById("hocet-password-toggle");
  if (!input || !toggle) return;

  const showIcon = toggle.querySelector('[data-icon="show"]');
  const hideIcon = toggle.querySelector('[data-icon="hide"]');

  toggle.addEventListener("click", () => {
    const isHidden = input.type === "password";
    input.type = isHidden ? "text" : "password";
    toggle.setAttribute("aria-pressed", String(isHidden));
    toggle.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
    if (showIcon) showIcon.classList.toggle("hidden", isHidden);
    if (hideIcon) hideIcon.classList.toggle("hidden", !isHidden);
  });
});
