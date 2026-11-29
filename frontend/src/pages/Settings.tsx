import { useState } from "react";
import { api, errMsg } from "../api";
import Icon from "../components/Icon";
import { Badge, ModeBadge, Section } from "../components/Ui";
import { useApp } from "../ctx";
import type { Lang } from "../i18n";
import { speechSupported, ttsSupported } from "../speech";

export default function Settings() {
  const { status, lang, setLang, refreshStatus, toast } = useApp();
  const [name, setName] = useState(status?.shop_name ?? "");
  const save = async (body: { shop_name?: string; language?: Lang }) => {
    try { await api("/api/settings", { method: "PUT", body }); refreshStatus(); toast("Saved"); } catch (e) { toast(errMsg(e)); }
  };
  const reset = async () => {
    if (!window.confirm("Reset to the Anbu Stores demo data? Handovers you added will be removed.")) return;
    try { await api("/api/demo/reset", { method: "POST" }); setName("Anbu Stores"); refreshStatus(); toast("Demo data restored"); } catch (e) { toast(errMsg(e)); }
  };
  return (
    <>
      <h1 className="page-title">Settings</h1>
      <div className="paper">
        <label className="field">Shop name<input value={name} maxLength={60} onChange={(e) => setName(e.target.value)} /></label>
        <button className="btn small" disabled={!name.trim()} onClick={() => save({ shop_name: name })}>Save name</button>
        <label className="field">Language<select value={lang} onChange={(e) => { setLang(e.target.value as Lang); save({ language: e.target.value as Lang }); }}>
          <option value="en">English</option><option value="ta">தமிழ் (Tamil)</option></select></label>
      </div>
      <Section title="Status" icon="sliders">
        <div className="paper statuslist">
          <p><span>Organizer</span><span><ModeBadge ai={!!status?.ai_mode} /> <small>{status?.ai_mode ? `${status.provider} · ${status.model}` : "Built-in rules, works offline"}</small></span></p>
          <p><span>Voice input</span><Badge tone={speechSupported ? "green" : "grey"}>{speechSupported ? "Available" : "Not in this browser"}</Badge></p>
          <p><span>Read aloud</span><Badge tone={ttsSupported ? "green" : "grey"}>{ttsSupported ? "Available" : "Not available"}</Badge></p>
          <p className="tiny">To enable AI, set <code>AI_PROVIDER</code> and <code>AI_API_KEY</code> on the server (see README). Keys never reach the browser.</p>
        </div>
      </Section>
      <Section title="Demo" icon="archive">
        <div className="paper"><p>Anbu Stores is a fictional shop with made-up names.</p><button className="btn danger" onClick={reset}>Reset Demo Data</button></div>
      </Section>
      <Section title="Privacy" icon="shield">
        <div className="paper privacy"><ul>
          <li>Handovers are stored in a database on the computer or server running this app.</li>
          <li>Please don't enter passwords, OTPs, bank or card details. The app warns if it spots them.</li>
          <li>Voice recognition is done by your browser; some browsers send audio to their provider's speech service.</li>
          <li>In AI mode, handover text (never audio) goes to the AI provider you configured. In Demo mode nothing leaves the server.</li>
          <li>The assistant answers only from saved handovers and says so when it cannot find something.</li>
        </ul></div>
      </Section>
    </>
  );
}
