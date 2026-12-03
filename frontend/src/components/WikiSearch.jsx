import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { Icon } from "./Icon.jsx";
import { pageHref, Snippet } from "./WikiParts.jsx";

// Search across the wiki, from the top of the sidebar on every view. Ctrl K (or ⌘ K) goes to it.
export function WikiSearch() {
  const [text, setText] = useState("");
  const [found, setFound] = useState(null);
  const [open, setOpen] = useState(false);
  const box = useRef(null);
  const input = useRef(null);
  useEffect(() => {
    const q = text.trim();
    if (q.length < 2) { setFound(null); return undefined; }
    let current = true;
    const timer = setTimeout(() => {
      api(`wiki-search?q=${encodeURIComponent(q)}`)
        .then((d) => current && setFound({ results: d.results }))
        .catch((e) => current && setFound({ error: e.message }));
    }, 200);
    return () => { current = false; clearTimeout(timer); };
  }, [text]);
  useEffect(() => {
    const jump = (e) => {
      if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "k") {
        e.preventDefault();
        input.current?.focus();
        input.current?.select();
      }
    };
    document.addEventListener("keydown", jump);
    return () => document.removeEventListener("keydown", jump);
  }, []);
  const results = found?.results || [];
  return (
    <div className="w-search" ref={box}
      onBlur={(e) => { if (!box.current.contains(e.relatedTarget)) setOpen(false); }}
      onKeyDown={(e) => { if (e.key === "Escape") { setOpen(false); input.current.focus(); } }}>
      <Icon name="search" />
      <input ref={input} type="search" value={text} placeholder="Search the wiki" aria-label="Search the wiki" autoComplete="off"
        aria-expanded={open && Boolean(found)} aria-controls="wiki-results" aria-keyshortcuts="Control+K Meta+K"
        onChange={(e) => { setText(e.target.value); setOpen(true); }} onFocus={() => setOpen(true)} />
      <span className="keys" aria-hidden="true"><kbd>Ctrl</kbd><kbd>K</kbd></span>
      {open && found && (
        <div className="popover w-results" id="wiki-results" role="region" aria-label="Search results" aria-live="polite">
          {found.error && <p className="problem">{found.error}</p>}
          {!found.error && results.length === 0 && <p>Nothing matches “{text.trim()}”.</p>}
          {results.map((r, i) => (
            <a key={i} href={pageHref(r.page, r.section)} onClick={() => setOpen(false)}>
              <strong>{r.title}</strong>{r.heading ? <span className="quiet"> · {r.heading}</span> : null}
              {r.stale && <span className="w-state stale">stale</span>}
              <span className="snippet"><Snippet text={r.snippet || r.summary} /></span>
            </a>
          ))}
        </div>
      )}
    </div>
  );
}
