// Sets the theme before the first paint, so the page never flashes the wrong one: the theme chosen with the
// top bar's toggle (kept in this browser), else the system's. The app keeps it up to date afterwards
// (src/components/ThemeToggle.jsx). A file of its own because the service's CSP allows no inline script.
(function () {
  var theme = null;
  try { theme = localStorage.getItem("pwi-theme"); } catch (e) { /* storage is off: follow the system */ }
  if (theme !== "light" && theme !== "dark") {
    theme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  document.documentElement.setAttribute("data-theme", theme);
})();
