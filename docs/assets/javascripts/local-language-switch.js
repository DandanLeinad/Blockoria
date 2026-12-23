// Local preview only: each language runs on its own port.
(() => {
  const PORTS = { "pt-BR": "8000", en: "8001" };
  const { hostname, port } = window.location;

  // Does nothing on GitHub Pages.
  if (hostname !== "localhost" || !Object.values(PORTS).includes(port)) return;

  window.addEventListener(
    "click",
    (event) => {
      const link = event.target.closest("a.md-select__link[hreflang]");
      const target = link && PORTS[link.getAttribute("hreflang")];
      if (!target) return;

      event.preventDefault();
      event.stopImmediatePropagation();
      window.location.href = `http://localhost:${target}${link.pathname}`;
    },
    true,
  );
})();
