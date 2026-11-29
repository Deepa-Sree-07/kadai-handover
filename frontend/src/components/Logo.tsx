export default function Logo({ size = 38 }: { size?: number }) {
  return (
    <span className="logo">
      <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
        <rect width="64" height="64" rx="14" fill="#1b4332" />
        <rect x="3" y="3" width="58" height="58" rx="11" fill="none" stroke="#c9a24a" strokeWidth="1.2" />
        <path d="M13 27l4-11h30l4 11z" fill="#c9a24a" />
        <path d="M13 27h38v3a5.5 5.5 0 0 1-9.5 0 5.5 5.5 0 0 1-9.5 0 5.5 5.5 0 0 1-9.5 0A5.5 5.5 0 0 1 13 30z" fill="#f6f1e7" />
        <path d="M17 36h30v13H17z" fill="#f6f1e7" /><path d="M27 49V40h10v9z" fill="#1b4332" />
      </svg>
      <span className="logo-text"><i>Kadai</i>Handover</span>
    </span>
  );
}
