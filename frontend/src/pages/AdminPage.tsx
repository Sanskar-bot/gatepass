import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'

import { errorMessage } from '../api/formErrors'
import type { GatepassEvent } from '../api/types'
import { useAuth } from '../auth/context'
import { Alert } from '../components/Alert'
import { AdminEventRow } from '../features/admin/AdminEventRow'
import { EventForm } from '../features/admin/EventForm'

export function AdminPage() {
  const { api } = useAuth()
  const events = useQuery({ queryKey: ['events', ''], queryFn: api.listEvents })
  const [editing, setEditing] = useState<GatepassEvent | null>(null)

  return (
    <section className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-ink-soft">Staff only</p>
        <h1 className="font-display text-5xl font-black uppercase leading-none">Admin desk</h1>
      </div>
      <div className="grid items-start gap-6 lg:grid-cols-[22rem_1fr]">
        <EventForm key={editing?.id ?? 'new'} event={editing ?? undefined} onDone={() => setEditing(null)} />
        <div className="space-y-3">
          <h2 className="font-display text-3xl font-bold uppercase">On the board</h2>
          {events.isPending && <p className="font-mono text-sm">Loading events…</p>}
          {events.isError && <Alert>{errorMessage(events.error)}</Alert>}
          {events.isSuccess && events.data.length === 0 && (
            <p className="border-2 border-dashed border-ink px-4 py-6 text-center">No upcoming events. Add one.</p>
          )}
          {events.isSuccess && (
            <ul className="space-y-3">
              {events.data.map((event) => (
                <AdminEventRow key={event.id} event={event} onEdit={() => setEditing(event)} />
              ))}
            </ul>
          )}
        </div>
      </div>
    </section>
  )
}
