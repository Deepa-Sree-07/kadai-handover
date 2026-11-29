export type Lang = "en" | "ta";
const T: Record<string, { en: string; ta: string }> = {
  home: { en: "Home", ta: "முகப்பு" }, handover: { en: "Handover", ta: "ஒப்படைப்பு" }, ask: { en: "Ask", ta: "கேளுங்கள்" },
  tasks: { en: "Tasks", ta: "பணிகள்" }, commitments: { en: "Commitments", ta: "வாடிக்கையாளர் தேவைகள்" },
  deliveries: { en: "Deliveries", ta: "டெலிவரிகள்" }, history: { en: "History", ta: "வரலாறு" },
  settings: { en: "Settings", ta: "அமைப்புகள்" }, more: { en: "More", ta: "மேலும்" },
  greeting: { en: "Vanakkam", ta: "வணக்கம்" }, attention: { en: "What needs attention?", ta: "எதற்கு கவனம் தேவை?" },
  recordHandover: { en: "Record Handover", ta: "ஒப்படைப்பைப் பதிவு செய்" }, askMemory: { en: "Ask Shop Memory", ta: "கடை நினைவகத்தைக் கேள்" },
  viewTasks: { en: "View Tasks", ta: "பணிகளைப் பார்" }, viewHistory: { en: "View History", ta: "வரலாற்றைப் பார்" },
  listen: { en: "Start listening", ta: "பேசத் தொடங்கு" }, stop: { en: "Stop", ta: "நிறுத்து" },
  organize: { en: "Organize my update", ta: "தகவலை ஒழுங்குபடுத்து" }, save: { en: "Save handover", ta: "ஒப்படைப்பைச் சேமி" },
  send: { en: "Send", ta: "அனுப்பு" }, pendingTasks: { en: "Pending tasks", ta: "நிலுவை பணிகள்" },
  customerCommit: { en: "Customer commitments", ta: "வாடிக்கையாளர் தேவைகள்" }, delayedDeliveries: { en: "Delayed deliveries", ta: "தாமதமான டெலிவரிகள்" },
  overdue: { en: "Overdue", ta: "காலதாமதம்" }, previousShift: { en: "Previous shift", ta: "முந்தைய ஷிஃப்ட்" },
  carried: { en: "Carried forward from earlier shifts", ta: "முந்தைய ஷிஃப்டிலிருந்து தொடரும்" },
};
export const tr = (lang: Lang, key: string) => T[key]?.[lang] ?? T[key]?.en ?? key;
