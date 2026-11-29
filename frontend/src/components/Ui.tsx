import { useState } from "react";
import { api, errMsg } from "../api";
import { useApp } from "../ctx";
import type { Item, Kind } from "../types";
import Icon, { KindIcon } from "./Icon";

export const KIND_LABEL: Record<Kind, string> = {
  commitment: "Customer commitment", delivery: "Delivery update", instruction: "Owner instruction",
  followup: "Follow-up", task: "Pending task", note: "General note",
};
const DONE: Record<string, string> = { commitment: "collected", delivery: "received" };
const DONE_LABEL: Record<string, string> = { commitment: "Mark collected", delivery: "Mark received" };
const endpoint = (k: Kind) => (k === "commitment" ? "commitments" : k === "delivery" ? "deliveries" : "tasks");

export const Badge = ({ tone, children }: { tone: "green" | "orange" | "red" | "grey"; children: React.ReactNode }) => (
  <span className={`badge ${tone}`}>{children}</span>
);

export function statusBadge(i: Item) {
  if (i.completed) return <Badge tone="green">{i.status === "done" ? "Done" : i.status[0].toUpperCase() + i.status.slice(1)}</Badge>;
  if (i.overdue) return <Badge tone="red">Overdue</Badge>;
  if (i.kind === "delivery" && i.delayed) return <Badge tone="orange">Delayed</Badge>;
  return <Badge tone="orange">Pending</Badge>;
}

export function ItemCard({ item, onChanged }: { item: Item; onChanged: () => void }) {
  const { toast } = useApp();
  const [busy, setBusy] = useState(false);
  const set = async (status: string) => {
    setBusy(true);
    try { await api(`/api/${endpoint(item.kind)}/${item.id}`, { method: "PATCH", body: { status } }); onChanged(); }
    catch (e) { toast(errMsg(e)); } finally { setBusy(false); }
  };
  const cls = item.completed ? "ok" : item.overdue ? "late" : "wait";
  return (
    <article className={`item ${cls}`}>
      <div className="kind-ic"><KindIcon kind={item.kind} size={18} /></div>
      <div className="item-body">
        <div className="item-top"><span className="kind">{KIND_LABEL[item.kind]}</span>{statusBadge(item)}</div>
        <h3>{item.title}</h3>
        <p className="meta">
          {item.due_label && <span><Icon name="calendar" size={14} />{item.kind === "commitment" ? "Collect " : "Due "}{item.due_label.toLowerCase()}</span>}
          {item.detail && <span>{item.detail}</span>}
          <span>From {item.handover_label}</span>
        </p>
        <div className="actions">
          {!item.completed ? (
            <>
              <button className="btn small" disabled={busy} onClick={() => set(DONE[item.kind] ?? "done")}>{DONE_LABEL[item.kind] ?? "Mark done"}</button>
              {item.kind === "delivery" && <button className="btn small ghost" disabled={busy} onClick={() => set("resolved")}>Resolved</button>}
            </>
          ) : <button className="btn small ghost" disabled={busy} onClick={() => set("pending")}>Reopen</button>}
        </div>
      </div>
    </article>
  );
}

export const Section = ({ title, icon, children }: { title: string; icon?: string; children: React.ReactNode }) => (
  <section className="sec"><h2>{icon && <Icon name={icon} size={18} />}{title}</h2>{children}</section>
);
export const Empty = ({ text }: { text: string }) => <div className="empty">{text}</div>;
export const Loading = () => <div className="empty">Loading…</div>;
export const ModeBadge = ({ ai }: { ai: boolean }) => <Badge tone={ai ? "green" : "orange"}>{ai ? "AI mode" : "Demo mode"}</Badge>;
