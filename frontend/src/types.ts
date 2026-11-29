export type Kind = "commitment" | "task" | "delivery" | "instruction" | "followup" | "note";
export interface Draft {
  kind: Kind; title: string; detail: string; customer: string | null; item: string | null; quantity: string | null;
  due_date: string | null; priority: "low" | "medium" | "high"; status: string; delayed: boolean; source_text: string;
}
export interface Item extends Draft {
  id: number; handover_id: number; due_label: string; overdue: boolean; due_today: boolean; completed: boolean; handover_label: string;
}
export interface Handover {
  id: number; worker: string; shift: string; transcript: string; summary: string; input_method: string;
  extraction_mode: string; is_demo: boolean; handover_date: string; created_at: string;
  task_count?: number; commitment_count?: number; pending_count?: number; items?: Item[];
}
export interface Dashboard {
  shop_name: string; current_shift: string; today: string;
  counts: { pending_tasks: number; commitments: number; deliveries_pending: number; deliveries_delayed: number; overdue: number; completed: number };
  latest_handover: (Handover & { items: Item[] }) | null; attention: Item[]; carried_forward: Item[]; completed: Item[];
  groups: Record<string, Item[]>;
}
export interface Status { ai_mode: boolean; provider: string | null; model: string | null; mode_label: string; shop_name: string; language: "en" | "ta" }
