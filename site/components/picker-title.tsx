type Props = { name: string; /** what the arrows step through: "car", "country" */ kind: string; onStep: (by: number) => void };

/** The name of the chosen thing, with arrows to the ones before and after it. */
export function PickerTitle({ name, kind, onStep }: Props) {
  return (
    <div className="picker-title">
      <h3 aria-live="polite">{name}</h3>
      <div className="step-buttons">
        <button type="button" className="step" aria-label={`Previous ${kind}`} onClick={() => onStep(-1)}><Arrow back /></button>
        <button type="button" className="step" aria-label={`Next ${kind}`} onClick={() => onStep(1)}><Arrow /></button>
      </div>
    </div>
  );
}

function Arrow({ back }: { back?: boolean }) {
  return (
    <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" style={back ? { transform: "scaleX(-1)" } : undefined}>
      <path d="M6 3h6l7 9-7 9H6l7-9z" fill="currentColor" />
    </svg>
  );
}
