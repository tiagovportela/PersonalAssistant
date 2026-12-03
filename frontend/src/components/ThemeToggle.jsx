import { useEffect, useState } from "react";
import { Icon } from "./Icon.jsx";

const KEY = "pwi-theme"; // also read by public/theme.js, before the first paint
const DARK = "(prefers-color-scheme: dark)";

function stored() {
  try {
    const theme = localStorage.getItem(KEY);
    return theme === "light" || theme === "dark" ? theme : null;
  } catch {
    return null;
  }
}

// The theme follows the system until I choose the other one here; choosing the system's again goes back to
// following it. The choice stays in this browser.
export function ThemeToggle() {
  const [choice, setChoice] = useState(stored);
  const [system, setSystem] = useState(() => (window.matchMedia(DARK).matches ? "dark" : "light"));
  useEffect(() => {
    const query = window.matchMedia(DARK);
    const follow = (e) => setSystem(e.matches ? "dark" : "light");
    query.addEventListener("change", follow);
    return () => query.removeEventListener("change", follow);
  }, []);
  const theme = choice || system;
  useEffect(() => { document.documentElement.setAttribute("data-theme", theme); }, [theme]);

  const other = theme === "dark" ? "light" : "dark";
  const toggle = () => {
    const next = other === system ? null : other;
    try {
      if (next) localStorage.setItem(KEY, next);
      else localStorage.removeItem(KEY);
    } catch { /* storage is off: the choice lasts until the page is closed */ }
    setChoice(next);
  };
  return (
    <button type="button" className="icon-button" onClick={toggle} aria-label={`Switch to the ${other} theme`}
      title={`Switch to the ${other} theme`}>
      <Icon name={other === "dark" ? "moon" : "sun"} />
    </button>
  );
}
