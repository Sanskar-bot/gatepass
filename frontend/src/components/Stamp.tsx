/** A rubber stamp in stamp-red ink, slightly crooked like a real one. */
export function Stamp({ children, className = '' }: { children: string; className?: string }) {
  return (
    <span
      className={`pointer-events-none inline-block -rotate-6 border-[3px] border-double border-stamp px-2 py-0.5 font-display text-xl font-black uppercase tracking-wider text-stamp opacity-90 ${className}`}
    >
      {children}
    </span>
  )
}
