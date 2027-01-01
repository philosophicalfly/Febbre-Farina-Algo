export function Padlock({ width }: { width: number }) {
  return (
    <svg viewBox="0 0 48 56" width={width} height={(width * 56) / 48} aria-hidden="true">
      <path d="M13 26V17a11 11 0 0 1 22 0v9" fill="none" stroke="currentColor" strokeWidth="6" />
      <path d="M12 24h30a4 4 0 0 1 4 4v26H6a4 4 0 0 1-4-4V24z" fill="currentColor" />
      <path d="M24 34v10" stroke="var(--panel)" strokeWidth="6" strokeLinecap="round" />
    </svg>
  );
}
