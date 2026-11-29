import { useState } from "react";
import { api, whenUtc } from "../api.js";
import { Loading, Page, Problem, useAction, useLoad } from "../components/ui.jsx";

const ANSWER_NAMES = { corrected: "a correction", retracted: "a retraction" };

// The offer after I correct or retract a claim: keep the reason as a rule, in my words, or not.
export function RuleOffer({ offer, onDone }) {
  const [text, setText] = useState("");
  const [project, setProject] = useState(offer.project || "");
  const saving = useAction(onDone);
  const save = (e) => {
    e.preventDefault();
    saving.run(() => api("rules", {
      method: "POST",
      body: { text, project: project || null, claim_id: offer.claim_id, version: offer.version, answer: offer.answer },
    }));
  };
  return (
    <form className="claim-edit" onSubmit={save}>
      <label className="wide">
        Why was it wrong? Keep the reason as a rule for Claude (optional, one sentence)
        <textarea value={text} onChange={(e) => setText(e.target.value)} rows={2} maxLength={300}
          placeholder="e.g. A request I haven't accepted isn't a commitment." />
      </label>
      <label>
        Applies to
        <select value={project} onChange={(e) => setProject(e.target.value)}>
          <option value="">Every project</option>
          {offer.project && <option value={offer.project}>Only {offer.project}</option>}
        </select>
      </label>
      <div className="wide row">
        <button type="submit" className="button primary" disabled={saving.busy || !text.trim()}>Keep as a rule</button>
        <button type="button" className="button" onClick={onDone}>No rule</button>
      </div>
      <Problem message={saving.error} />
    </form>
  );
}

function Rule({ rule, projects, onChanged }) {
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(rule.text);
  const [project, setProject] = useState(rule.project || "");
  const acting = useAction(() => { setEditing(false); onChanged(); });
  const put = (body) => acting.run(() => api(`rules/${rule.id}`, { method: "PUT", body }));
  const from = rule.came_from;
  return (
    <tr className={rule.enabled ? "" : "off"}>
      <td>
        {editing ? (
          <form className="claim-edit" onSubmit={(e) => { e.preventDefault(); put({ text, project: project || null }); }}>
            <label className="wide">
              Rule
              <textarea value={text} onChange={(e) => setText(e.target.value)} rows={2} maxLength={300} />
            </label>
            <label>
              Applies to
              <select value={project} onChange={(e) => setProject(e.target.value)}>
                <option value="">Every project</option>
                {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
            </label>
            <div className="wide row">
              <button type="submit" className="button primary" disabled={acting.busy || !text.trim()}>Save</button>
              <button type="button" className="button" onClick={() => setEditing(false)}>Cancel</button>
            </div>
          </form>
        ) : rule.text}
        <div className="quiet">
          {from ? (
            <>From {ANSWER_NAMES[from.answer]}: “{from.was}”{from.now && <> became “{from.now}”</>}.</>
          ) : rule.made_in === "chat" ? "Kept in the Chat review; its claim is deleted." : "Written here."}
        </div>
        <Problem message={acting.error} />
      </td>
      <td>{rule.project || "Every project"}</td>
      <td className="nowrap">{whenUtc(rule.changed_at)}</td>
      <td className="actions">
        <div className="action-list">
          <button type="button" className="link" onClick={() => put({ enabled: !rule.enabled })}>
            {rule.enabled ? "Turn off" : "Turn on"}
          </button>
          <button type="button" className="link" aria-expanded={editing} onClick={() => setEditing(!editing)}>Edit</button>
          <button type="button" className="link danger"
            onClick={() => acting.run(() => api(`rules/${rule.id}`, { method: "DELETE" }))}>
            Delete
          </button>
        </div>
      </td>
    </tr>
  );
}

export function Rules() {
  const list = useLoad("rules");
  const [text, setText] = useState("");
  const [project, setProject] = useState("");
  const adding = useAction(() => { setText(""); list.reload(); });
  const projects = list.data?.projects || [];
  const rules = list.data?.rules || [];
  const on = rules.filter((r) => r.enabled).length;

  return (
    <Page title="Rules"
      intro="Short rules you kept after correcting or retracting a claim. Every run reads the ones that are on. Only you can add, change or delete them.">
      <form className="filters" onSubmit={(e) => { e.preventDefault(); adding.run(() => api("rules", { method: "POST", body: { text, project: project || null } })); }}>
        <label className="grow">
          New rule
          <input value={text} onChange={(e) => setText(e.target.value)} maxLength={300}
            placeholder="One sentence: what to do, or not to do" />
        </label>
        <label>
          Applies to
          <select value={project} onChange={(e) => setProject(e.target.value)}>
            <option value="">Every project</option>
            {projects.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
        </label>
        <button type="submit" className="button" disabled={adding.busy || !text.trim()}>Add</button>
      </form>
      <Problem message={adding.error} />
      <Loading state={{ ...list, data: list.data && rules }}
        empty="No rules yet. When you correct or retract a claim, here or in the Chat review, you're offered to keep the reason as one.">
        <p className="quiet">{on} of {list.data?.max_on} rules on. A shorter list is followed better.</p>
        <table className="table">
          <thead>
            <tr><th>Rule</th><th>Applies to</th><th>Changed</th><th><span className="sr-only">Actions</span></th></tr>
          </thead>
          <tbody>
            {rules.map((r) => <Rule key={`${r.id}:${r.changed_at}`} rule={r} projects={projects} onChanged={list.reload} />)}
          </tbody>
        </table>
      </Loading>
    </Page>
  );
}
