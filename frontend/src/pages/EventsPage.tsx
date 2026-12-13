import { useQuery } from '@tanstack/react-query'
import { useSearchParams } from 'react-router'

import { errorMessage } from '../api/formErrors'
import { useAuth } from '../auth/context'
import { Alert } from '../components/Alert'
import { TicketSkeleton } from '../components/TicketSkeleton'
import { EventTicket } from '../features/events/EventTicket'
import { SearchForm } from '../features/events/SearchForm'
import { toSearchQuery } from '../features/events/filters'

export function EventsPage() {
  const { api } = useAuth()
  const [params, setParams] = useSearchParams()
  const query = toSearchQuery(params)

  const events = useQuery({
    queryKey: ['events', query?.toString() ?? ''],
    queryFn: () => (query ? api.searchEvents(query) : api.listEvents()),
  })

  return (
    <section className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-ink-soft">Now booking</p>
        <h1 className="font-display text-5xl font-black uppercase leading-none">Tonight and later</h1>
      </div>

      <SearchForm params={params} onSearch={setParams} />

      {events.isPending && (
        <div className="grid gap-6 md:grid-cols-2" aria-label="Loading events">
          <TicketSkeleton />
          <TicketSkeleton />
        </div>
      )}
      {events.isError && <Alert>{errorMessage(events.error)}</Alert>}
      {events.isSuccess && events.data.length === 0 && (
        <p className="border-2 border-dashed border-ink px-4 py-8 text-center">
          {query ? 'Nothing on for those filters. Try a wider date range.' : 'Nothing on the board yet. Check back soon.'}
        </p>
      )}
      {events.isSuccess && events.data.length > 0 && (
        <div className="grid gap-6 md:grid-cols-2">
          {events.data.map((event) => (
            <EventTicket key={event.id} event={event} />
          ))}
        </div>
      )}
    </section>
  )
}
