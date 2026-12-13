import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router'

import { errorMessage } from '../api/formErrors'
import { useAuth } from '../auth/context'
import { Alert } from '../components/Alert'
import { TicketSkeleton } from '../components/TicketSkeleton'
import { BookingRow } from '../features/bookings/BookingRow'

export function MyBookingsPage() {
  const { api } = useAuth()
  const bookings = useQuery({ queryKey: ['bookings'], queryFn: api.myBookings })

  return (
    <section className="mx-auto max-w-3xl space-y-6 px-4 py-8">
      <div>
        <p className="font-mono text-xs uppercase tracking-widest text-ink-soft">Newest first</p>
        <h1 className="font-display text-5xl font-black uppercase leading-none">Your tickets</h1>
      </div>
      {bookings.isPending && <TicketSkeleton />}
      {bookings.isError && <Alert>{errorMessage(bookings.error)}</Alert>}
      {bookings.isSuccess && bookings.data.length === 0 && (
        <p className="border-2 border-dashed border-ink px-4 py-8 text-center">
          No tickets yet.{' '}
          <Link to="/" className="underline">
            See what's on at the events
          </Link>
        </p>
      )}
      {bookings.isSuccess && bookings.data.length > 0 && (
        <ul className="space-y-4">
          {bookings.data.map((booking) => (
            <BookingRow key={booking.id} booking={booking} />
          ))}
        </ul>
      )}
    </section>
  )
}
