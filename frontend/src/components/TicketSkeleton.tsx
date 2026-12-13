export function TicketSkeleton() {
  return (
    <div aria-hidden="true" className="flex h-56 animate-pulse border-2 border-rule bg-paper-deep motion-reduce:animate-none">
      <div className="flex-1" />
      <div className="w-20 border-l-2 border-dashed border-rule" />
    </div>
  )
}
