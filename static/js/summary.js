// Executive Summary page (owner: Member 5 - Sai Venkat)
// 1. "Copy to clipboard" copies the Markdown version of the report.
// 2. Generate buttons are disabled while the AI call runs (no double requests).

(function () {
  const copyButton = document.getElementById("copy-summary");
  const status = document.getElementById("copy-status");
  const source = document.getElementById("summary-markdown");

  function show(message) {
    if (status) status.textContent = message;
  }

  if (copyButton && source) {
    copyButton.addEventListener("click", async function () {
      const text = source.value;
      try {
        await navigator.clipboard.writeText(text);
        show("Copied!");
      } catch (err) {
        // Fallback for browsers that block the Clipboard API (e.g. plain http).
        const area = document.createElement("textarea");
        area.value = text;
        document.body.appendChild(area);
        area.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(area);
        show(ok ? "Copied!" : "Copy failed - use Download instead.");
      }
    });
  }

  document.querySelectorAll("form.js-generate").forEach(function (form) {
    form.addEventListener("submit", function () {
      document.querySelectorAll("form.js-generate button").forEach(function (b) { b.disabled = true; });
      const button = form.querySelector("button");
      if (button) button.textContent = "Generating… (can take ~10 s)";
    });
  });
})();
