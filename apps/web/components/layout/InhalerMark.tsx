/** Metered-dose inhaler, drawn on the same 24 px grid and stroke as the Lucide icons. */
export function InhalerMark({ className }: { className?: string }) {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
    >
      <path d="M10 8V4a1.5 1.5 0 0 1 1.5-1.5h4A1.5 1.5 0 0 1 17 4v4" />
      <path d="M8 8h11v11.5a2 2 0 0 1-2 2H5a1 1 0 0 1-1-1V16a1 1 0 0 1 1-1h3z" />
    </svg>
  );
}
