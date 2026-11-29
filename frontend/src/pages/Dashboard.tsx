import { useCallback, useEffect, useState } from "react";
import { api, errMsg } from "../api";
import Icon from "../components/Icon";
import { Badge, Empty, ItemCard, Loading, Section } from "../components/Ui";
import { useApp } from "../ctx";
import type { Dashboard as D } from "../types";

export default function Dashboard() {
  const { t, lang, go, toast } = useApp();
  const [d, setD] = useState<D | null>(null);
  const load = useCallback(() => { api<D>("/api/dashboard").then(setD).catch((e) => toast(errMsg(e))); }, [toast]);
  useEffect(load, [load]);
  if (!d) return <Loading />;
  const c = d.counts, h = d.latest_handover, hr = d.current_shift === "Morning" ? 9 : d.current_shift === "Afternoon" ? 14 : 19;
  const greet = lang === "ta" ? (hr < 12 ? "காலை வணக்கம்" : hr < 17 ? "மதிய வணக்கம்" : "மாலை வணக்கம்") : hr < 12 ? "Good morning" : hr < 17 ? "Good afternoon" : "Good evening";
  const stats = [
    { n: c.pending_tasks, l: t("pendingTasks"), page: "tasks", tone: "" },
    { n: c.commitments, l: t("customerCommit"), page: "commitments", tone: "" },
    { n: c.deliveries_delayed, l: t("delayedDeliveries"), page: "deliveries", tone: c.deliveries_delayed ? "warn" : "" },
    { n: c.overdue, l: t("overdue"), page: "tasks", tone: c.overdue ? "urgent" : "" },
  ];
  const list = (k: string) => d.groups[k].map((i) => <ItemCard key={i.id} item={i} onChanged={load} />);
  return (
    <>
      <header className="masthead">
        <p className="eyebrow">{new Date(d.today).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</p>
        <h1>{d.shop_name}</h1>
        <p className="greet">{greet} · <b>{d.current_shift} shift</b></p>
      </header>

      <div className="quick">
        <button className="btn" onClick={() => go("handover")}><Icon name="mic" />{t("recordHandover")}</button>
        <button className="btn brass" onClick={() => go("ask")}><Icon name="chat" />{t("askMemory")}</button>
        <button className="btn ghost" onClick={() => go("tasks")}><Icon name="check" />{t("viewTasks")}</button>
        <button className="btn ghost" onClick={() => go("history")}><Icon name="archive" />{t("viewHistory")}</button>
      </div>

      <section className="ledger">
        {stats.map((x) => (
          <button key={x.l} className={`stat ${x.tone}`} onClick={() => go(x.page)}><b>{x.n}</b><span>{x.l}</span></button>
        ))}
      </section>

      <Section title={t("attention")} icon="alert">
        {d.attention.length ? d.attention.map((i) => <ItemCard key={i.id} item={i} onChanged={load} />) : <Empty text="Nothing urgent right now." />}
      </Section>

      <Section title={t("previousShift")} icon="clock">
        {h ? (
          <div className="paper">
            <div className="item-top">
              <b className="serif">{h.shift} shift · {new Date(h.handover_date).toLocaleDateString(undefined, { day: "numeric", month: "short" })}{h.worker && ` · ${h.worker}`}</b>
              {h.is_demo && <Badge tone="grey">Demo data</Badge>}
            </div>
            <p className="summary-line">{h.summary}</p>
            <blockquote>{h.transcript}</blockquote>
            <button className="link" onClick={() => go("history")}>Open full history <Icon name="arrow" size={14} /></button>
          </div>
        ) : <Empty text="No handovers yet. Record the first one." />}
      </Section>

      {d.groups.instruction.length > 0 && <Section title="Owner instructions" icon="pin">{list("instruction")}</Section>}
      {d.groups.followup.length > 0 && <Section title="Follow-ups" icon="phone">{list("followup")}</Section>}
      {d.carried_forward.length > 0 && <Section title={t("carried")} icon="arrow">{d.carried_forward.map((i) => <ItemCard key={i.id} item={i} onChanged={load} />)}</Section>}
      {d.completed.length > 0 && <Section title="Completed" icon="check">{d.completed.map((i) => <ItemCard key={i.id} item={i} onChanged={load} />)}</Section>}
    </>
  );
}
