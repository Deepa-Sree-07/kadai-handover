import { useEffect, useState } from "react";
import { api, errMsg } from "../api";
import Icon from "../components/Icon";
import { Badge, Empty, ItemCard, Loading } from "../components/Ui";
import { useApp } from "../ctx";
import type { Handover } from "../types";

const fmt = (d: string) => new Date(d).toLocaleDateString(undefined, { day: "numeric", month: "short" });

export default function History() {
  const { toast } = useApp();
  const [q, setQ] = useState("");
  const [list, setList] = useState<Handover[] | null>(null);
  const [open, setOpen] = useState<Handover | null>(null);
  useEffect(() => {
    const id = setTimeout(() => { api<Handover[]>(`/api/handovers?q=${encodeURIComponent(q)}`).then(setList).catch((e) => toast(errMsg(e))); }, 200);
    return () => clearTimeout(id);
  }, [q, toast]);
  const openOne = (id: number) => api<Handover>(`/api/handovers/${id}`).then(setOpen).catch((e) => toast(errMsg(e)));

  if (open) return (
    <>
      <button className="link" onClick={() => setOpen(null)}><Icon name="back" size={14} /> Back to history</button>
      <h1 className="page-title">{open.shift} shift · {fmt(open.handover_date)}</h1>
      <p className="sub">{open.worker ? `By ${open.worker} · ` : ""}{open.input_method === "voice" ? "Spoken" : "Typed"} · {open.extraction_mode === "ai" ? "AI-organized" : "Rule-organized"} {open.is_demo && <Badge tone="grey">Demo data</Badge>}</p>
      <div className="paper"><blockquote>{open.transcript}</blockquote></div>
      <h2 className="sec-title">Organized items</h2>
      {open.items?.filter((i) => i.kind !== "note").map((i) => <ItemCard key={i.id} item={i} onChanged={() => openOne(open.id)} />)}
    </>
  );
  return (
    <>
      <h1 className="page-title">Handover history</h1>
      <div className="searchbox"><Icon name="search" size={18} /><input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search names, items, words…" aria-label="Search history" /></div>
      {!list ? <Loading /> : list.length === 0 ? <Empty text="No handovers match your search." /> : list.map((h) => (
        <button key={h.id} className="paper hist" onClick={() => openOne(h.id)}>
          <div className="item-top"><b className="serif">{fmt(h.handover_date)} · {h.shift}{h.worker && ` · ${h.worker}`}</b>{h.is_demo && <Badge tone="grey">Demo</Badge>}</div>
          <p>{h.summary}</p>
          <p className="meta"><span>{h.task_count} tasks</span><span>{h.commitment_count} commitments</span>{h.pending_count ? <Badge tone="orange">{h.pending_count} pending</Badge> : <Badge tone="green">All clear</Badge>}</p>
        </button>
      ))}
    </>
  );
}
