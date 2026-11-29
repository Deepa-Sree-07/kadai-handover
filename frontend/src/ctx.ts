import { createContext, useContext } from "react";
import type { Lang } from "./i18n";
import type { Status } from "./types";

export interface AppCtx {
  lang: Lang; t: (k: string) => string; status: Status | null; refreshStatus: () => void; setLang: (l: Lang) => void;
  toast: (m: string) => void; go: (page: string) => void;
}
export const Ctx = createContext<AppCtx>(null as unknown as AppCtx);
export const useApp = () => useContext(Ctx);
