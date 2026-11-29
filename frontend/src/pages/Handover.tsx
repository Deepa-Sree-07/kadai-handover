import { useState } from "react";
import { api, errMsg } from "../api";
import Icon, { KindIcon } from "../components/Icon";
import { Badge, KIND_LABEL, ModeBadge } from "../components/Ui";
import { useApp } from "../ctx";
import type { Lang } from "../i18n";
import { speechSupported, useRecognition } from "../speech";
import type { Draft, Handover as H, Kind } from "../types";

const EXAMPLE = "Kumar ordered two oil tins. He will come tomorrow. Milk delivery hasn't arrived. The owner said to keep the new rice bags in the back.";
const hourShift = () => { const h = new Date().getHours(); return h < 12 ? "Morning" : h < 17 ? "Afternoon" : "Evening"; };
interface Preview { items: Draft[]; mode: string; privacy_warning: boolean }

export default function Handover() {
  const { t, lang, status, toast, go } = useApp();
  const [worker, setWorker] = useState("");
  const [shift, setShift] = useState(hourShift());
  const [vlang, setVlang] = useState<Lang>(lang);
  const [text, setText] = useState("");
  const [usedVoice, setUsedVoice] = useState(false);
  const [preview, setPreview] = useState<Preview | null>(null);
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState<H | null>(null);
  const rec = useRecognition(vlang, (s) => { setUsedVoice(true); setPreview(null); setText((p) => (p ? p + " " : "") + s); });

  const organize = async () => {
    setBusy(true);
    try { setPreview(await api<Preview>("/api/extract", { method: "POST", body: { text } })); }
    catch (e) { toast(errMsg(e)); } finally { setBusy(false); }
  };
  const edit = (i: number, p: Partial<Draft>) => setPreview((v) => v && { ...v, items: v.items.map((x, k) => (k === i ? { ...x, ...p } : x)) });
  const save = async () => {
    if (!preview) return;
    setBusy(true);
    try {
      const items = preview.items.filter((i) => i.title.trim()).map((i) => ({ ...i, due_date: i.due_date || null }));
      setSaved(await api<H>("/api/handovers", { method: "POST", body: { worker, shift, transcript: text, input_method: usedVoice ? "voice" : "text", extraction_mode: preview.mode, items } }));
      setText(""); setPreview(null); setUsedVoice(false);
    } catch (e) { toast(errMsg(e)); } finally { setBusy(false); }
  };
  const step = saved ? 3 : preview ? 2 : 1;

  if (saved) return (
    <div className="paper center">
      <div className="seal"><Icon name="check" size={34} /></div>
      <h2 className="serif">Handover saved</h2>
      <p>{saved.summary}. The next shift will see it, and anything unfinished carries forward.</p>
      <div className="quick two"><button className="btn" onClick={() => go("home")}>Go to dashboard</button><button className="btn ghost" onClick={() => setSaved(null)}>Record another</button></div>
    </div>
  );

  return (
    <>
      <h1 className="page-title">{t("recordHandover")}</h1>
      <p className="sub">Tell the next person what happened. Speak or type — English, Tamil or a mix.</p>
      <ol className="steps">{["Speak", "Review", "Save"].map((s, i) => <li key={s} className={step > i ? "on" : ""}><span>{i + 1}</span>{s}</li>)}</ol>

      <div className="paper">
        <div className="mic-stage">
          {!rec.listening
            ? <button className="mic-orb" onClick={rec.start} disabled={!speechSupported} aria-label={t("listen")}><Icon name="mic" size={38} /></button>
            : <button className="mic-orb live" onClick={rec.stop} aria-label={t("stop")}><Icon name="stop" size={34} /></button>}
          <p className={`status ${rec.listening ? "live" : ""}`} role="status">
            {rec.listening ? "Listening… speak now, then tap to stop" : speechSupported ? "Tap the microphone and start speaking" : "Voice input isn't available in this browser — please type below"}
          </p>
          <div className="modes">
            <Badge tone="grey"><Icon name={rec.listening || usedVoice ? "mic" : "keyboard"} size={13} />{rec.listening ? "Voice recognition mode" : usedVoice ? "Voice used" : "Text input mode"}</Badge>
            <ModeBadge ai={!!status?.ai_mode} />
          </div>
        </div>
        {rec.error && <p className="note warn" role="alert">{rec.error}</p>}
        {rec.listening && rec.interim && <p className="interim">{rec.interim}…</p>}

        <label className="field">What happened in your shift? <small>(you can edit this)</small>
          <textarea rows={5} value={text} maxLength={4000} onChange={(e) => { setText(e.target.value); setPreview(null); }}
            placeholder="e.g. Kumar ordered two oil tins. He will come tomorrow. Milk delivery hasn't arrived…" />
        </label>
        <p className="tiny">Voice is recognised by your browser (Chrome sends audio to Google's speech service) and may make mistakes — please check the text.</p>

        <div className="row">
          <label className="field">Your name <small>(optional)</small><input value={worker} maxLength={60} onChange={(e) => setWorker(e.target.value)} placeholder="e.g. Priya" /></label>
          <label className="field">Shift<select value={shift} onChange={(e) => setShift(e.target.value)}><option>Morning</option><option>Afternoon</option><option>Evening</option></select></label>
          <label className="field">Voice language<select value={vlang} onChange={(e) => setVlang(e.target.value as Lang)}><option value="en">English</option><option value="ta">தமிழ் (Tamil)</option></select></label>
        </div>
        <div className="quick two">
          <button className="btn" disabled={!text.trim() || busy} onClick={organize}><Icon name="spark" />{t("organize")}</button>
          <button className="btn ghost" onClick={() => { setText(EXAMPLE); setPreview(null); }}>Use example</button>
        </div>
      </div>

      {preview && (
        <div className="paper preview">
          <h2 className="serif">Review before saving</h2>
          <p className="tiny">{preview.mode === "ai" ? "AI-generated" : "Organized by the built-in rules (demo mode)"} — please correct anything that looks wrong.</p>
          {preview.privacy_warning && <p className="note warn" role="alert">This may contain a password, OTP or long account number. Please remove sensitive details before saving.</p>}
          {preview.items.length === 0 && <p>Nothing could be organized. Go back and rewrite the update.</p>}
          {preview.items.map((it, i) => (
            <div className="draft" key={i}>
              <span className="kind-ic"><KindIcon kind={it.kind} size={18} /></span>
              <div className="draft-fields">
                <select value={it.kind} onChange={(e) => edit(i, { kind: e.target.value as Kind })} aria-label="Category">
                  {(Object.keys(KIND_LABEL) as Kind[]).map((k) => <option key={k} value={k}>{KIND_LABEL[k]}</option>)}
                </select>
                <input value={it.title} maxLength={200} onChange={(e) => edit(i, { title: e.target.value })} aria-label="Title" />
                <input type="date" value={it.due_date ?? ""} onChange={(e) => edit(i, { due_date: e.target.value || null })} aria-label="Due date" />
              </div>
              <button className="icon-btn" onClick={() => setPreview({ ...preview, items: preview.items.filter((_, k) => k !== i) })} aria-label="Remove"><Icon name="x" size={16} /></button>
            </div>
          ))}
          <button className="btn wide" disabled={busy || preview.items.length === 0} onClick={save}>{t("save")}</button>
        </div>
      )}
    </>
  );
}
