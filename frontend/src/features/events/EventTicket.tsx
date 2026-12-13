import type { GatepassEvent } from '../../api/types'

export function EventTicket({ event }: { event: GatepassEvent }) {
  return (
    <article>
      <h2>{event.name}</h2>
      <button type="button">Book</button>
    </article>
  )
}
