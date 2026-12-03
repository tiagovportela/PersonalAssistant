import { useCallback, useEffect, useRef, useState } from "react";
import { api, STATUS_NAMES } from "../api.js";
import { Icon } from "./Icon.jsx";

// Loads one API path; `reload` fetches it again after a change.
export function useLoad(path) {
  const [state, setState] = useState({ loading: true, data: null, error: null });
  const reload = useCallback(() => {
    setState((s) => ({ ...s, loading: true }));
    api(path)
      .then((data) => setState({ loading: false, data, error: null }))
      .catch((e) => setState({ loading: false, data: null, error: e.message }));
  }, [path]);
  useEffect(reload, [reload]);
  return { ...state, reload };
}

export function Page({ title, intro, actions, children }) {
  return (
    <section className="page">
      <header className="page-head">
        <div>
          <h1>{title}</h1>
          {intro && <p className="intro">{intro}</p>}
        </div>
        {actions && <div className="page-actions">{actions}</div>}
      </header>
      {children}
    </section>
  );
}

export function Problem({ message }) {
  if (!message) return null;
  return <p className="problem" role="alert">{message}</p>;
}

export function Loading({ state, empty, children }) {
  if (state.error) return <Problem message={state.error} />;
  if (state.loading && !state.data) return <p className="quiet">Loading…</p>;
  if (empty && (!state.data || state.data.length === 0)) return <p className="empty">{empty}</p>;
  return children;
}

export function ClaimStatus({ status }) {
  return <span className={`status status-${status}`}>{STATUS_NAMES[status] || status}</span>;
}

// A confidential item is shown as a redaction bar until I choose to read it.
export function Redacted({ children, label = "Show" }) {
  const [shown, setShown] = useState(false);
  if (shown) return <span className="unredacted">{children}</span>;
  return (
    <button type="button" className="redacted" onClick={() => setShown(true)} aria-label={`${label} confidential text`}>
      <span aria-hidden="true">{children}</span>
    </button>
  );
}

// Runs one action, keeps its error next to the button, and calls `done` on success.
export function useAction(done) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const run = async (work) => {
    setBusy(true);
    setError(null);
    try {
      const result = await work();
      done?.(result);
      return result;
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };
  return { busy, error, run };
}

export async function label(type, id) {
  return api("labels", { method: "POST", body: { type, id: String(id) } });
}

// A row's actions behind one button. items: [{ label, onSelect, danger, expanded }]; falsy entries are left out.
export function Menu({ label = "Actions", items }) {
  const [open, setOpen] = useState(false);
  const [place, setPlace] = useState({});
  const box = useRef(null);
  // The table clips what overflows it, so the list is placed on the window, under the button, or above it near the bottom.
  // Its right edge is the button's, unless the button is at the window's left (a phone), where its left edge is.
  const toggle = () => {
    const at = box.current.querySelector("button").getBoundingClientRect();
    const below = window.innerHeight - at.bottom > 40 + 34 * items.filter(Boolean).length;
    setPlace({ ...(at.right > 240 ? { right: window.innerWidth - at.right } : { left: at.left }),
      ...(below ? { top: at.bottom + 4 } : { bottom: window.innerHeight - at.top + 4 }) });
    setOpen(!open);
  };
  useEffect(() => {
    if (!open) return undefined;
    const away = () => setOpen(false);
    window.addEventListener("scroll", away, true);
    window.addEventListener("resize", away);
    const outside = (e) => { if (!box.current?.contains(e.target)) setOpen(false); };
    const escape = (e) => { if (e.key === "Escape") { setOpen(false); box.current?.querySelector("button")?.focus(); } };
    document.addEventListener("mousedown", outside);
    document.addEventListener("keydown", escape);
    return () => {
      document.removeEventListener("mousedown", outside);
      document.removeEventListener("keydown", escape);
      window.removeEventListener("scroll", away, true);
      window.removeEventListener("resize", away);
    };
  }, [open]);
  const shown = items.filter(Boolean);
  return (
    <div className="menu" ref={box}>
      <button type="button" className="button menu-button" aria-haspopup="menu" aria-expanded={open} onClick={toggle}>
        {label}<Icon name="down" />
      </button>
      {open && (
        <ul className="menu-list" role="menu" style={place}>
          {shown.map((item) => (
            <li key={item.label} role="none">
              <button type="button" role="menuitem" className={item.danger ? "danger" : ""}
                onClick={() => { setOpen(false); item.onSelect(); }}>
                {item.label}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
