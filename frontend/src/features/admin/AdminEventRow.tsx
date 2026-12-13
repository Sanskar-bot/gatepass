import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useId, useState, type FormEvent } from 'react'

import { errorMessage } from '../../api/formErrors'
import type { GatepassEvent } from '../../api/types'
import { useAuth } from '../../auth/context'
import { Alert } from '../../components/Alert'
import { Button } from '../../components/Button'
import { formatMoney, ticketDate } from '../../lib/format'
import { CATEGORY_BAND } from '../events/category'

export function AdminEventRow({ event, onEdit }: { event: GatepassEvent; onEdit: () => void }) {
  const { api } = useAuth()
  const queryClient = useQueryClient()
  const [confirmingDelete, setConfirmingDelete] = useState(false)
  const seatsId = useId()
  const refresh = () => queryClient.invalidateQueries({ queryKey: ['events'] })

  const remove = useMutation({ mutationFn: () => api.deleteEvent(event.id), onSuccess: refresh })
  const addSeats = useMutation({
    mutationFn: (seats: number) => api.addSeats(event.id, seats),
    onSuccess: refresh,
  })

  function handleAddSeats(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const value = String(new FormData(form).get('seats')).trim()
    // Send whatever was typed; the API answers 0, decimals or blanks with a clear message.
    addSeats.mutate(value === '' ? Number.NaN : Number(value), { onSuccess: () => form.reset() })
  }

  const failure = remove.error ?? addSeats.error
  return (
    <li className="flex border-2 border-ink bg-ticket">
      <div className={`w-2 shrink-0 ${CATEGORY_BAND[event.category]}`} aria-hidden="true" />
      <div className="min-w-0 flex-1 space-y-2 p-3">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <h3 className="font-display text-xl font-bold uppercase">{event.name}</h3>
          <span className="font-mono text-xs">{event.code}</span>
        </div>
        <p className="font-mono text-xs text-ink-soft">
          {ticketDate(event.starts_at)} · {formatMoney(event.ticket_price)} · seats left{' '}
          <span className="font-semibold text-ink">{event.seats_available}</span>
        </p>
        <div className="flex flex-wrap items-end gap-2">
          <Button type="button" variant="quiet" onClick={onEdit}>
            Edit
          </Button>
          {confirmingDelete ? (
            <>
              <Button type="button" variant="danger" disabled={remove.isPending} onClick={() => remove.mutate()}>
                Yes, delete
              </Button>
              <Button type="button" variant="quiet" onClick={() => setConfirmingDelete(false)}>
                Keep it
              </Button>
            </>
          ) : (
            <Button type="button" variant="quiet" onClick={() => setConfirmingDelete(true)}>
              Delete
            </Button>
          )}
          <form onSubmit={handleAddSeats} noValidate className="ml-auto flex items-end gap-2">
            <label htmlFor={seatsId} className="sr-only">
              Seats to add to {event.name}
            </label>
            <input
              id={seatsId}
              name="seats"
              type="number"
              min={1}
              step={1}
              placeholder="+ seats"
              className="w-24 border-2 border-ink bg-paper px-2 py-1.5 font-mono text-sm"
            />
            <Button type="submit" variant="quiet" disabled={addSeats.isPending}>
              Add seats
            </Button>
          </form>
        </div>
        {failure && <Alert>{errorMessage(failure)}</Alert>}
      </div>
    </li>
  )
}
