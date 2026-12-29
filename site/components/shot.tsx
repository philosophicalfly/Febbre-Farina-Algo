/** A screenshot of the game. `sizes` says how wide it is on the page, so that phones load the small file. */
export function Shot({ id, alt = "", sizes, lazy = true, className }: { id: string; alt?: string; sizes: string; lazy?: boolean; className?: string }) {
  const file = `/media/shots/${id}`;
  return (
    <img
      className={className}
      src={`${file}.webp`}
      srcSet={`${file}-small.webp 800w, ${file}.webp 1920w`}
      sizes={sizes}
      alt={alt}
      width={1920}
      height={1080}
      loading={lazy ? "lazy" : undefined}
      fetchPriority={lazy ? undefined : "high"}
    />
  );
}
