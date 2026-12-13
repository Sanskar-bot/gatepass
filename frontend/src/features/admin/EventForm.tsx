import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useState, type FormEvent } from 'react'

import { formErrors, NO_ERRORS, type FormErrors } from '../../api/formErrors'
import { CATEGORIES, type EventDetailsInput, type GatepassEvent } from '../../api/types'
import { useAuth } from '../../auth/context'
import { Alert } from '../../components/Alert'
import { Button } from '../../components/Button'
import { Field } from '../../components/Field'
import { fromLocalInput, toLocalInput } from './localTime'

function toPrice(value: string): string {
  // The API takes money as a string with two decimals; leave blanks for it to reject.
  return value.trim() === '' ? '' : Number(value).toFixed(2)
}

/** One form for both create and edit. Edit has no seats: they change through bookings or Add seats. */
export function EventForm({ event, onDone }: { event?: GatepassEvent; onDone: () => void }) {
  const { api } = useAuth()
  const queryClient = useQueryClient()
  const [errors, setErrors] = useState<FormErrors>(NO_ERRORS)
  const editing = event !== undefined

  const save = useMutation({
    mutationFn: (data: FormData) => {
      const details: EventDetailsInput = {
        code: String(data.get('code')),
        name: String(data.get('name')),
        venue: String(data.get('venue')),
        category: String(data.get('category')) as EventDetailsInput['category'],
        starts_at: fromLocalInput(String(data.get('starts_at'))),
        ticket_price: toPrice(String(data.get('ticket_price'))),
      }
      if (editing) return api.updateEvent(event.id, details)
      const seats = String(data.get('seats')).trim()
      return api.createEvent({ ...details, seats: seats === '' ? Number.NaN : Number(seats) })
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['events'] })
      onDone()
    },
    onError: (error) => setErrors(formErrors(error)),
  })

  function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setErrors(NO_ERRORS)
    save.mutate(new FormData(e.currentTarget))
  }

  const title = editing ? 'Edit event' : 'New event'
  return (
    <form
      aria-label={title}
      key={event?.id ?? 'new'}
      onSubmit={handleSubmit}
      noValidate
      className="space-y-3 border-2 border-ink bg-ticket p-4 shadow-[4px_4px_0_var(--color-ink)]"
    >
      <h2 className="font-display text-3xl font-bold uppercase">{title}</h2>
      {errors.general && <Alert>{errors.general}</Alert>}
      <Field label="Code" name="code" defaultValue={event?.code} error={errors.fields.code} className="font-mono" />
      <Field label="Name" name="name" defaultValue={event?.name} error={errors.fields.name} />
      <Field label="Venue" name="venue" defaultValue={event?.venue} error={errors.fields.venue} />
      <label className="block">
        <span className="block font-mono text-xs font-semibold uppercase tracking-widest">Category</span>
        <select
          name="category"
          defaultValue={event?.category ?? 'concert'}
          className="mt-1 w-full border-2 border-ink bg-paper px-3 py-2"
        >
          {CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
      </label>
      <Field
        label="Starts"
        name="starts_at"
        type="datetime-local"
        defaultValue={event ? toLocalInput(event.starts_at) : undefined}
        error={errors.fields.starts_at}
      />
      <Field
        label="Ticket price (₹)"
        name="ticket_price"
        type="number"
        min={0}
        step="0.01"
        defaultValue={event?.ticket_price}
        error={errors.fields.ticket_price}
      />
      {editing ? (
        <p className="border-l-4 border-marigold pl-3 text-sm">Seats change through bookings or Add seats.</p>
      ) : (
        <Field label="Seats" name="seats" type="number" min={0} step={1} error={errors.fields.seats} />
      )}
      <div className="flex gap-2">
        <Button type="submit" disabled={save.isPending}>
          {editing ? 'Save changes' : 'Create event'}
        </Button>
        {editing && (
          <Button type="button" variant="quiet" onClick={onDone}>
            Stop editing
          </Button>
        )}
      </div>
    </form>
  )
}
