(() => {
  const buttons = [...document.querySelectorAll("[data-platform-button]")];
  const panels = [...document.querySelectorAll("[data-platform]")];

  function selectPlatform(platformId) {
    for (const button of buttons) {
      const selected = button.dataset.platformButton === platformId;
      button.setAttribute("aria-selected", String(selected));
      button.tabIndex = selected ? 0 : -1;
    }
    for (const panel of panels) {
      const selected = panel.dataset.platform === platformId;
      panel.hidden = !selected;
      panel.classList.toggle("is-active", selected);
    }
  }

  for (const button of buttons) {
    button.addEventListener("click", () => selectPlatform(button.dataset.platformButton));
    button.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
      event.preventDefault();
      const index = buttons.indexOf(button);
      const nextIndex = event.key === "Home" ? 0
        : event.key === "End" ? buttons.length - 1
        : (index + (event.key === "ArrowRight" ? 1 : buttons.length - 1)) % buttons.length;
      buttons[nextIndex].focus();
      selectPlatform(buttons[nextIndex].dataset.platformButton);
    });
  }

  const initial = buttons.find((button) => button.getAttribute("aria-selected") === "true");
  if (initial) selectPlatform(initial.dataset.platformButton);
})();
