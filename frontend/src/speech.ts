import { useCallback, useEffect, useRef, useState } from "react";
import type { Lang } from "./i18n";

/* eslint-disable @typescript-eslint/no-explicit-any */
const w = window as any;
const SR = w.SpeechRecognition || w.webkitSpeechRecognition;
export const speechSupported = Boolean(SR);
export const ttsSupported = "speechSynthesis" in window;
export const voiceLang = (l: Lang) => (l === "ta" ? "ta-IN" : "en-IN");

const ERRORS: Record<string, string> = {
  "not-allowed": "Microphone permission is blocked. Allow it in the browser's address bar, or just type your update.",
  "service-not-allowed": "This browser does not allow speech recognition here. Please type your update.",
  "no-speech": "I didn't hear anything. Tap the microphone and try again, or type.",
  "audio-capture": "No microphone was found. Please type your update.",
  "language-not-supported": "This browser can't recognise that language by voice. Please choose English or type.",
  network: "Speech recognition needs an internet connection in this browser. Please type your update.",
};

/** Browser speech recognition. Starts ONLY when start() is called (i.e. the user clicks the mic). */
export function useRecognition(lang: Lang, onFinal: (text: string) => void, continuous = true) {
  const [listening, setListening] = useState(false);
  const [interim, setInterim] = useState("");
  const [error, setError] = useState("");
  const rec = useRef<any>(null);
  const cb = useRef(onFinal);
  cb.current = onFinal;

  const start = useCallback(() => {
    setError("");
    if (!SR) { setError("Voice input isn't supported in this browser (try Chrome or Edge). You can type instead."); return; }
    const r = new SR();
    r.lang = voiceLang(lang); r.continuous = continuous; r.interimResults = true;
    r.onstart = () => setListening(true);
    r.onresult = (e: any) => {
      let fin = "", tmp = "";
      for (let i = e.resultIndex; i < e.results.length; i++) (e.results[i].isFinal ? (fin += e.results[i][0].transcript) : (tmp += e.results[i][0].transcript));
      if (fin.trim()) cb.current(fin.trim());
      setInterim(tmp);
    };
    r.onerror = (e: any) => setError(ERRORS[e.error] ?? `Voice input stopped (${e.error}). Please type instead.`);
    r.onend = () => { setListening(false); setInterim(""); };
    rec.current = r;
    try { r.start(); } catch { setError("Could not start the microphone. Please type instead."); }
  }, [lang, continuous]);

  const stop = useCallback(() => rec.current?.stop(), []);
  useEffect(() => () => rec.current?.abort?.(), []);
  return { listening, interim, error, start, stop };
}

export function speak(text: string, lang: Lang) {
  if (!ttsSupported) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text.replace(/[•]/g, ",").replace(/\n+/g, ". "));
  u.lang = voiceLang(lang);
  window.speechSynthesis.speak(u);
}
export const stopSpeaking = (): void => { if (ttsSupported) window.speechSynthesis.cancel(); };
