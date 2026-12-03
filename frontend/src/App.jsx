import { useEffect, useState } from "react";
import { Icon } from "./components/Icon.jsx";
import { ThemeToggle } from "./components/ThemeToggle.jsx";
import { WikiSearch } from "./components/WikiSearch.jsx";
import { Audit } from "./views/Audit.jsx";
import { Claims } from "./views/Claims.jsx";
import { Confidential } from "./views/Confidential.jsx";
import { Events } from "./views/Events.jsx";
import { Online } from "./views/Online.jsx";
import { Overview } from "./views/Overview.jsx";
import { Projects } from "./views/Projects.jsx";
import { Retention } from "./views/Retention.jsx";
import { Rules } from "./views/Rules.jsx";
import { Sources } from "./views/Sources.jsx";
import { Wiki } from "./views/Wiki.jsx";

// [id, name, view]; the groups are the top bar's tabs and the sidebar's headings.
const GROUPS = [
  ["Work", [
    ["overview", "Overview", Overview],
    ["wiki", "Wiki", Wiki],
    ["claims", "Claims", Claims],
    ["rules", "Rules", Rules],
    ["projects", "Projects", Projects],
    ["activity", "Activity", Events],
  ]],
  ["Sources", [
    ["sources", "Sources", Sources],
    ["online", "Online sources", Online],
  ]],
  ["Privacy", [
    ["confidential", "Confidential", Confidential],
    ["retention", "Retention", Retention],
    ["audit", "Audit trail", Audit],
  ]],
];
const SECTIONS = GROUPS.flatMap(([, items]) => items);

// The hash is the section, then an optional path inside it: #wiki/atlas.
function current() {
  const [id, ...rest] = window.location.hash.slice(1).split("/");
  const section = SECTIONS.some(([s]) => s === id) ? id : "overview";
  return { section, route: section === id ? decodeURIComponent(rest.join("/")) : "" };
}

export function App() {
  const [where, setWhere] = useState(current);
  useEffect(() => {
    const follow = () => { setWhere(current()); window.scrollTo(0, 0); };
    window.addEventListener("hashchange", follow);
    return () => window.removeEventListener("hashchange", follow);
  }, []);
  const go = (id) => { window.location.hash = id; };
  const [, , View] = SECTIONS.find(([id]) => id === where.section);
  const inGroup = (items) => items.some(([id]) => id === where.section);

  return (
    <div className="shell">
      <header className="topbar">
        <a className="wordmark" href="#overview"><span className="brand-mark" aria-hidden="true" /><span className="wordmark-name">Work layer</span></a>
        <nav className="tabs" aria-label="Areas">
          {GROUPS.map(([group, items]) => (
            <a key={group} href={`#${items[0][0]}`} aria-current={inGroup(items) ? "true" : undefined}>{group}</a>
          ))}
        </nav>
        <div className="topbar-end">
          <p className="topbar-note"><Icon name="lock" />Only on this laptop</p>
          <ThemeToggle />
        </div>
      </header>
      <aside className="rail" aria-label="Sections">
        <div className="rail-search"><WikiSearch /></div>
        <div className="rail-scroll">
          <nav>
            {GROUPS.map(([group, items]) => (
              <div className={`nav-group${inGroup(items) ? " current" : ""}`} key={group}>
                <p className="nav-title">{group}</p>
                <ul>
                  {items.map(([id, name]) => (
                    <li key={id}>
                      <a href={`#${id}`} aria-current={id === where.section ? "page" : undefined}>{name}</a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </nav>
          <p className="rail-foot">Open only on this laptop, at 127.0.0.1. Run <code>pwi open</code> to sign in again.</p>
        </div>
      </aside>
      <main id="main">
        <View go={go} route={where.route} />
      </main>
    </div>
  );
}
