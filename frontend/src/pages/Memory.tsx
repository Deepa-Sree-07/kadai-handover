import { useEffect, useRef, useState } from "react";
import { api, errMsg } from "../api";
import Icon from "../components/Icon";
import { Badge } from "../components/Ui";
import { useApp } from "../ctx";
import { speak, speechSupported, stopSpeaking, ttsSupported, useRecognition } from "../speech";

interface Msg { who: "me" | "bot"; text: string; mode?: string }
const SUGGEST = ["What happened in the previous shift?", "What should I do now?", "Did Kumar reserve anything?", "Is the milk delivery still pending?", "What did the owner tell us?", "Who is coming tomorrow?"];

export default function Memory() {
  const { t, lang, toast } = useApp();
  const [msgs, setMsgs] = useState<Msg[]>([{ who: "bot", text: "Ask about anything saved in the shop's handovers — orders, deliveries, instructions, tasks. I only answer from what was recorded." }]);
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [aloud, setAloud] = useState(ttsSupported);
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => { end.current?.scrollIntoView({ behavior: "smooth" }); }, [msgs]);
  useEffect(() => stopSpeaking, []);

  const ask = async (question: string) => {
    if (!question.trim() || busy) return;
    setMsgs((m) => [...m, { who: "me", text: question }]); setQ(""); setBusy(true);
    try {
      const r = await api<{ answer: string; mode: string }>("/api/ask", { method: "POST", body: { question } });
      setMsgs((m) => [...m, { who: "bot", text: r.answer, mode: r.mode }]);
      if (aloud) speak(r.answer, lang);
    } catch (e) { toast(errMsg(e)); } finally { setBusy(false); }
  };
  const rec = useRecognition(lang, (s) => { setQ(s); ask(s); }, false);

  return (
    <>
      <h1 className="page-title">Shop Memory</h1>
      <p className="sub">Answers come only from saved handovers. If it isn't there, I'll say so.</p>
      <div className="chips">{SUGGEST.map((s) => <button key={s} className="chip" onClick={() => ask(s)}>{s}</button>)}</div>
      <div className="chat" aria-live="polite">
        {msgs.map((m, i) => (
          <div key={i} className={`bubble ${m.who}`}>
            <p>{m.text}</p>
            {m.who === "bot" && m.mode && (
              <div className="bubble-foot">
                <Badge tone="grey">{m.mode === "ai" ? "AI answer" : "Demo mode answer"}</Badge>
                {ttsSupported && <button className="link" onClick={() => speak(m.text, lang)}><Icon name="speaker" size={14} /> Listen</button>}
              </div>
            )}
          </div>
        ))}
        {busy && <div className="bubble bot"><p>Looking through the saved handovers…</p></div>}
        <div ref={end} />
      </div>
      {rec.error && <p className="note warn" role="alert">{rec.error}</p>}
      <form className="askbar" onSubmit={(e) => { e.preventDefault(); ask(q); }}>
        {speechSupported && <button type="button" className={`icon-btn round ${rec.listening ? "live" : ""}`} onClick={rec.listening ? rec.stop : rec.start} aria-label={rec.listening ? "Stop listening" : "Ask by voice"}><Icon name={rec.listening ? "stop" : "mic"} size={20} /></button>}
        <input value={q} onChange={(e) => setQ(e.target.value)} maxLength={300} placeholder={rec.listening ? "Listening…" : "Type your question…"} aria-label="Your question" />
        <button className="btn" disabled={busy || !q.trim()} aria-label={t("send")}><Icon name="send" size={18} /></button>
      </form>
      {ttsSupported && <label className="check"><input type="checkbox" checked={aloud} onChange={(e) => { setAloud(e.target.checked); if (!e.target.checked) stopSpeaking(); }} /> Read answers aloud</label>}
    </>
  );
}
