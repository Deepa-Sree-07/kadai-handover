import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import Icon from "./components/Icon";
import Logo from "./components/Logo";
import { ModeBadge } from "./components/Ui";
import { Ctx } from "./ctx";
import { Lang, tr } from "./i18n";
import Dashboard from "./pages/Dashboard";
import Handover from "./pages/Handover";
import History from "./pages/History";
import ItemsPage from "./pages/ItemsPage";
import Memory from "./pages/Memory";
import Settings from "./pages/Settings";
import type { Status } from "./types";

const NAV = [["home", "home"], ["handover", "mic"], ["ask", "chat"], ["tasks", "check"], ["commitments", "bag"], ["deliveries", "truck"], ["history", "archive"], ["settings", "sliders"]] as const;
const PRIMARY = ["home", "handover", "ask", "tasks"];
const pageFromHash = () => { const p = location.hash.replace("#/", ""); return NAV.some(([k]) => k === p) ? p : "home"; };

export default function App() {
  const [page, setPage] = useState(pageFromHash());
  const [lang, setLangState] = useState<Lang>("en");
  const [status, setStatus] = useState<Status | null>(null);
  const [msg, setMsg] = useState("");
  const [more, setMore] = useState(false);
  const [offline, setOffline] = useState(false);

  const refreshStatus = useCallback(() => {
    api<Status>("/api/status").then((s) => { setStatus(s); setLangState(s.language); setOffline(false); }).catch(() => setOffline(true));
  }, []);
  useEffect(refreshStatus, [refreshStatus]);
  useEffect(() => { const f = () => setPage(pageFromHash()); window.addEventListener("hashchange", f); return () => window.removeEventListener("hashchange", f); }, []);
  const go = useCallback((p: string) => { location.hash = `#/${p}`; setMore(false); window.scrollTo(0, 0); }, []);
  const toast = useCallback((m: string) => { setMsg(m); setTimeout(() => setMsg(""), 4000); }, []);
  const ctx = useMemo(() => ({ lang, t: (k: string) => tr(lang, k), status, refreshStatus, setLang: setLangState, toast, go }), [lang, status, refreshStatus, toast, go]);

  const body = page === "home" ? <Dashboard /> : page === "handover" ? <Handover /> : page === "ask" ? <Memory /> : page === "history" ? <History />
    : page === "settings" ? <Settings /> : <ItemsPage page={page} />;
  const item = (k: string, ic: string) => (
    <button key={k} className={page === k ? "on" : ""} onClick={() => go(k)} aria-current={page === k ? "page" : undefined}><Icon name={ic} size={20} /><span>{ctx.t(k)}</span></button>
  );

  return (
    <Ctx.Provider value={ctx}>
      <div className="app">
        <aside className="side">
          <Logo />
          <nav>{NAV.map(([k, ic]) => item(k, ic))}</nav>
          <p className="motto">The shop remembers — even when the shopkeeper leaves.</p>
        </aside>
        <div className="main">
          <div className="topbar"><span className="only-mobile"><Logo size={30} /></span><ModeBadge ai={!!status?.ai_mode} /></div>
          {offline && <p className="note warn" role="alert">Can't reach the server. Check that KadaiHandover is running, then refresh.</p>}
          <main>{body}</main>
        </div>
        <nav className="bottom" aria-label="Main">
          {NAV.filter(([k]) => PRIMARY.includes(k)).map(([k, ic]) => item(k, ic))}
          <button className={more ? "on" : ""} onClick={() => setMore(!more)}><Icon name="more" size={20} /><span>{ctx.t("more")}</span></button>
        </nav>
        {more && (
          <div className="sheet" onClick={() => setMore(false)}>
            {NAV.filter(([k]) => !PRIMARY.includes(k)).map(([k, ic]) => <button key={k} onClick={() => go(k)}><Icon name={ic} size={20} />{ctx.t(k)}</button>)}
          </div>
        )}
        {msg && <div className="toast" role="status">{msg}</div>}
      </div>
    </Ctx.Provider>
  );
}
