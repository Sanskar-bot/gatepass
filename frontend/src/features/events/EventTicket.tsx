import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useId, useState, type FormEvent } from 'react'
import { Link } from 'react-router'

import { errorMessage } from '../../api/formErrors'
import type { GatepassEvent } from '../../api/types'
import { useAuth } from '../../auth/context'
import { Alert } from '../../components/Alert'
import { Button } from '../../components/Button'
import { Stamp } from '../../components/Stamp'
import { formatMoney, ticketDate, totalFor } from '../../lib/format'
import { CATEGORY_BAND, CATEGORY_TEXT } from './category'

function closedReason(event: GatepassEvent): string | null {
  if (event.has_started) return 'DOORS CLOSED'
  if (event.is_sold_out) return 'HOUSE FULL'
  return null
}

export function EventTicket({ event }: { event: GatepassEvent }) {
  const [tickets, setTickets] = useState(1)
  const countId = useId()
  const closed = closedReason(event)
  const { api } = useAuth()
  const queryClient = useQueryClient()
  const booking = useMutation({
    mutationFn: (count: number) => api.book(event.id, count),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events'] })
      queryClient.invalidateQueries({ queryKey: ['bookings'] })
    },
  })

  function handleBook(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    booking.mutate(tickets)
  }

  return (
    <article className="relative flex overflow-hidden border-2 border-ink bg-ticket shadow-[4px_4px_0_var(--color-ink)]">
      <div className="min-w-0 flex-1">
        <div className={`h-2 ${CATEGORY_BAND[event.category]}`} aria-hidden="true" />
        <div className="space-y-1 px-4 pb-4 pt-3">
          <p className={`font-mono text-xs font-semibold uppercase tracking-widest ${CATEGORY_TEXT[event.category]}`}>
            {event.category}
          </p>
          <h2 className="font-display text-2xl font-bold uppercase leading-tight">{event.name}</h2>
          <p className="text-sm text-ink-soft">{event.venue}</p>
          <p className="font-mono text-sm font-semibold">{ticketDate(event.starts_at)}</p>
          <p className="font-mono text-sm">
            <span className="text-ink-soft">Seats left </span>
            <span className="font-semibold">{String(event.seats_available).padStart(3, '0')}</span>
          </p>

          {/* noValidate: let the API answer out-of-range counts with its own clear message. */}
          <form onSubmit={handleBook} noValidate className="flex flex-wrap items-end gap-3 pt-3">
            <div>
              <label htmlFor={countId} className="block font-mono text-[11px] uppercase tracking-widest">
                Tickets
              </label>
              <input
                id={countId}
                type="number"
                min={1}
                max={Math.max(event.seats_available, 1)}
                value={tickets}
                disabled={closed !== null}
                onChange={(e) => setTickets(Number(e.target.value))}
                className="mt-1 w-20 border-2 border-ink bg-paper px-2 py-1 font-mono disabled:opacity-50"
              />
            </div>
            <p className="font-mono text-sm">
              <span className="text-ink-soft">Total </span>
              <span className="font-semibold">{formatMoney(totalFor(event.ticket_price, tickets || 0))}</span>
            </p>
            <Button type="submit" disabled={closed !== null || booking.isPending} className="ml-auto">
              Book
            </Button>
          </form>

          {booking.isSuccess && (
            <p role="status" className="mt-3 border-2 border-dashed border-ink bg-paper px-3 py-2 font-mono text-sm">
              <span className="font-semibold">
                ADMIT {booking.data.tickets} · Booking #{booking.data.id} · {formatMoney(booking.data.total_price)}
              </span>{' '}
              <Link to="/bookings" className="underline">
                See your tickets
              </Link>
            </p>
          )}
          {booking.isError && (
            <div className="mt-3">
              <Alert>{errorMessage(booking.error)}</Alert>
            </div>
          )}
        </div>
      </div>

      {/* The tear-off stub: a dashed perforation, the code printed sideways. */}
      <div className="flex w-16 shrink-0 flex-col items-center justify-between border-l-2 border-dashed border-ink py-3 sm:w-20">
        <span className="font-mono text-xs font-semibold">{formatMoney(event.ticket_price)}</span>
        <span className="font-mono text-xs tracking-widest [writing-mode:vertical-rl]">{event.code}</span>
      </div>

      {closed && <Stamp className="absolute right-24 top-8">{closed}</Stamp>}
    </article>
  )
}
