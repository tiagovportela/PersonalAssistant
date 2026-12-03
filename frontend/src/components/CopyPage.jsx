import { useEffect, useRef, useState } from "react";
import { Icon } from "./Icon.jsx";

// A wiki page's Markdown is served by the service at /wiki/<id>.md, to me only.
async function pageMarkdown(href) {
  const response = await fetch(href, { credentials: "same-origin" });
  if (!response.ok) throw new Error(`The service answered ${response.status}.`);
  return response.text();
}

// Copy page: the button copies the page as Markdown; the menu beside it copies it too, or opens it in a new tab.
export function CopyPage({ page }) {
  const href = `/wiki/${encodeURIComponent(page)}.md`;
  const [open, setOpen] = useState(false);
  const [state, setState] = useState("idle"); // idle, copied, or what went wrong
  const box = useRef(null);
  const more = useRef(null);
  const menu = useRef(null);
  useEffect(() => {
    if (!open) return undefined;
    menu.current?.querySelector("[role=menuitem]")?.focus();
    const away = (e) => { if (!box.current?.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", away);
    return () => document.removeEventListener("mousedown", away);
  }, [open]);
  useEffect(() => {
    if (state === "idle") return undefined;
    const timer = setTimeout(() => setState("idle"), state === "copied" ? 2000 : 6000);
    return () => clearTimeout(timer);
  }, [state]);

  const copy = async () => {
    setOpen(false);
    try {
      await navigator.clipboard.writeText(await pageMarkdown(href));
      setState("copied");
    } catch (e) {
      setState(e.message || "The page couldn't be copied.");
    }
  };
  const keys = (e) => {
    const items = [...menu.current.querySelectorAll("[role=menuitem]")];
    const at = items.indexOf(document.activeElement);
    if (e.key === "Escape") { setOpen(false); more.current.focus(); }
    else if (e.key === "Tab") setOpen(false);
    else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      items[(at + (e.key === "ArrowDown" ? 1 : items.length - 1)) % items.length].focus();
    }
  };
  const failed = state !== "idle" && state !== "copied";

  return (
    <div className="copy-page" ref={box}>
      <button type="button" className="copy-main" onClick={copy}>
        <Icon name={state === "copied" ? "done" : "copy"} />{state === "copied" ? "Copied" : "Copy page"}
      </button>
      <button type="button" className="copy-more" ref={more} aria-haspopup="menu" aria-expanded={open} aria-controls="copy-page-menu"
        aria-label="More ways to take this page" onClick={() => setOpen(!open)}>
        <Icon name="down" />
      </button>
      {open && (
        <div className="popover copy-menu" id="copy-page-menu" role="menu" aria-label="Copy page" ref={menu} onKeyDown={keys}>
          <button type="button" className="copy-menu-item" role="menuitem" tabIndex={-1} onClick={copy}>
            <Icon name="copy" />Copy page as Markdown
          </button>
          <a className="copy-menu-item" role="menuitem" tabIndex={-1} href={href} target="_blank" rel="noopener noreferrer"
            onClick={() => setOpen(false)}>
            <Icon name="open" />Open Markdown
          </a>
        </div>
      )}
      <span className="sr-only" role="status">{state === "copied" ? "The page was copied as Markdown." : ""}</span>
      {failed && <p className="problem" role="alert">{state}</p>}
    </div>
  );
}
