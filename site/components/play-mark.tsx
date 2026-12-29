/** The sign on a play key: a triangle, or two bars while something plays. */
export function PlayMark({ playing }: { playing: boolean }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d={playing ? "M5 3h5v18H5zM14 3h5v18h-5z" : "M6 2.5v19L21 12z"} fill="currentColor" />
    </svg>
  );
}
