import { useCallback, useEffect, useState } from "react";
import { api, errMsg } from "../api";
import { Empty, ItemCard, Loading } from "../components/Ui";
import { useApp } from "../ctx";
import type { Item, Kind } from "../types";

interface Tab { key: string; label: string; fn: (i: Item) => boolean }
export const TABS: Record<string, { title: string; hint: string; kind?: Kind; tabs: Tab[] }> = {
  tasks: {
    title: "Tasks", hint: "Everything unfinished carries forward to the next shift automatically.",
    tabs: [{ key: "pending", label: "Pending", fn: (i) => !i.completed }, { key: "today", label: "Today", fn: (i) => i.due_today },
      { key: "overdue", label: "Overdue", fn: (i) => i.overdue }, { key: "completed", label: "Completed", fn: (i) => i.completed }],
  },
  commitments: {
    title: "Customer commitments", hint: "Reservations and promises made to customers. Kept simple — a handover note, not a CRM.", kind: "commitment",
    tabs: [{ key: "w", label: "Waiting", fn: (i) => !i.completed }, { key: "o", label: "Overdue", fn: (i) => i.overdue }, { key: "c", label: "Collected", fn: (i) => i.completed }],
  },
  deliveries: {
    title: "Deliveries", hint: "What has arrived, what is late, and who to chase.", kind: "delivery",
    tabs: [{ key: "p", label: "Pending", fn: (i) => !i.completed }, { key: "d", label: "Delayed", fn: (i) => i.delayed && !i.completed }, { key: "r", label: "Received / resolved", fn: (i) => i.completed }],
  },
};

export default function ItemsPage({ page }: { page: string }) {
  const cfg = TABS[page];
  const { toast } = useApp();
  const [items, setItems] = useState<Item[] | null>(null);
  const [tab, setTab] = useState(cfg.tabs[0].key);
  const load = useCallback(() => {
    api<Item[]>(`/api/tasks${cfg.kind ? `?kind=${cfg.kind}` : ""}`).then(setItems).catch((e) => toast(errMsg(e)));
  }, [cfg.kind, toast]);
  useEffect(() => { setTab(cfg.tabs[0].key); setItems(null); load(); }, [page, load, cfg.tabs]);
  if (!items) return <Loading />;
  const active = cfg.tabs.find((x) => x.key === tab) ?? cfg.tabs[0];
  const shown = items.filter(active.fn);
  return (
    <>
      <h1 className="page-title">{cfg.title}</h1>
      <p className="sub">{cfg.hint}</p>
      <div className="tabs" role="tablist">
        {cfg.tabs.map((x) => (
          <button key={x.key} role="tab" aria-selected={x.key === tab} className={x.key === tab ? "on" : ""} onClick={() => setTab(x.key)}>
            {x.label} <span className="count">{items.filter(x.fn).length}</span>
          </button>
        ))}
      </div>
      {shown.length ? shown.map((i) => <ItemCard key={i.id} item={i} onChanged={load} />) : <Empty text={`Nothing in “${active.label}”.`} />}
    </>
  );
}
