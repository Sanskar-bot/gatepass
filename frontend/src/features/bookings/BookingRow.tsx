import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'

import { errorMessage } from '../../api/formErrors'
import type { MyBooking } from '../../api/types'
import { useAuth } from '../../auth/context'
import { Alert } from '../../components/Alert'
import { Button } from '../../components/Button'
import { Stamp } from '../../components/Stamp'
import { formatMoney, ticketDate } from '../../lib/format'
import { CATEGORY_BAND } from '../events/category'

export function BookingRow({ booking }: { booking: MyBooking }) {
  const { api } = useAuth()
  const queryClient = useQueryClient()
  const [confirming, setConfirming] = useState(false)
  const cancel = useMutation({
    mutationFn: () => api.cancelBooking(booking.id),
    onSuccess: () => {
      setConfirming(false)
      queryClient.invalidateQueries({ queryKey: ['bookings'] })
      queryClient.invalidateQueries({ queryKey: ['events'] })
    },
  })
  const cancelled = booking.status === 'cancelled'
  const { event } = booking

  return (
    <li className="relative flex border-2 border-ink bg-ticket">
      <div className={`w-2 shrink-0 ${CATEGORY_BAND[event.category]}`} aria-hidden="true" />
      {/* Only the ticket text fades; the stamp stays at full strength. */}
      <div className={`min-w-0 flex-1 space-y-1 px-4 py-3 ${cancelled ? 'opacity-60' : ''}`}>
        <p className="font-mono text-xs font-semibold uppercase tracking-widest">
          ADMIT {booking.tickets} · {formatMoney(booking.total_price)}
        </p>
        <h2 className="font-display text-2xl font-bold uppercase leading-tight">{event.name}</h2>
        <p className="text-sm text-ink-soft">{event.venue}</p>
        <p className="font-mono text-sm font-semibold">{ticketDate(event.starts_at)}</p>
        <p className="font-mono text-xs text-ink-soft">
          Booking #{booking.id} · booked {ticketDate(booking.booked_at)} · {booking.status}
        </p>

        {booking.can_cancel && !confirming && (
          <Button type="button" variant="quiet" className="mt-2" onClick={() => setConfirming(true)}>
            Cancel
          </Button>
        )}
        {booking.can_cancel && confirming && (
          <div className="mt-2 flex flex-wrap items-center gap-2">
            <span className="text-sm font-semibold">Cancel these tickets?</span>
            <Button type="button" variant="danger" disabled={cancel.isPending} onClick={() => cancel.mutate()}>
              Yes, cancel
            </Button>
            <Button type="button" variant="quiet" onClick={() => setConfirming(false)}>
              Keep them
            </Button>
          </div>
        )}
        {cancel.isError && (
          <div className="mt-2">
            <Alert>{errorMessage(cancel.error)}</Alert>
          </div>
        )}
      </div>
      <div className="flex w-16 shrink-0 items-center justify-center border-l-2 border-dashed border-ink sm:w-20">
        <span className="font-mono text-xs tracking-widest [writing-mode:vertical-rl]">{event.code}</span>
      </div>
      {cancelled && <Stamp className="absolute right-24 top-6">CANCELLED</Stamp>}
    </li>
  )
}
