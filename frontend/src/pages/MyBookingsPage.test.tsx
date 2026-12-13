import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { MyBooking } from '../api/types'
import { mockApi } from '../test/http'
import { makeEvent, renderScreen } from '../test/render'
import { MyBookingsPage } from './MyBookingsPage'

function booking(overrides: Partial<MyBooking> = {}): MyBooking {
  return {
    id: 14,
    event_id: 7,
    tickets: 2,
    total_price: '1300.00',
    booked_at: '2027-01-01T12:00:00+00:00',
    status: 'confirmed',
    event: makeEvent(),
    can_cancel: true,
    ...overrides,
  }
}

afterEach(() => vi.unstubAllGlobals())

describe('MyBookingsPage', () => {
  it('offers Cancel only where it is allowed and stamps cancelled bookings', async () => {
    mockApi({
      'GET /api/bookings/me': {
        status: 200,
        body: [
          booking({ id: 3 }),
          booking({ id: 2, status: 'cancelled', can_cancel: false, event: makeEvent({ name: 'Ranji Trophy' }) }),
          booking({ id: 1, can_cancel: false, event: makeEvent({ name: 'Old Gig', has_started: true }) }),
        ],
      },
    })
    renderScreen(<MyBookingsPage />)

    const rows = await screen.findAllByRole('listitem')
    expect(within(rows[0]).getByRole('button', { name: 'Cancel' })).toBeInTheDocument()
    expect(within(rows[1]).queryByRole('button', { name: 'Cancel' })).not.toBeInTheDocument()
    expect(within(rows[1]).getByText('CANCELLED')).toBeInTheDocument()
    expect(within(rows[2]).queryByRole('button', { name: 'Cancel' })).not.toBeInTheDocument()
  })

  it('asks first, then cancels and shows the booking as cancelled', async () => {
    let cancelled = false
    const { calls } = mockApi({
      'GET /api/bookings/me': () => ({
        status: 200,
        body: [cancelled ? booking({ status: 'cancelled', can_cancel: false }) : booking()],
      }),
      'POST /api/bookings/14/cancel': () => {
        cancelled = true
        return { status: 200, body: { ...booking(), status: 'cancelled' } }
      },
    })
    renderScreen(<MyBookingsPage />)
    const user = userEvent.setup()

    await user.click(await screen.findByRole('button', { name: 'Cancel' }))
    expect(calls.some((c) => c.method === 'POST')).toBe(false)
    await user.click(screen.getByRole('button', { name: 'Yes, cancel' }))

    expect(await screen.findByText('CANCELLED')).toBeInTheDocument()
    expect(calls).toContainEqual({ method: 'POST', path: '/api/bookings/14/cancel', body: undefined })
  })

  it('points to the events when there are no tickets yet', async () => {
    mockApi({ 'GET /api/bookings/me': { status: 200, body: [] } })
    renderScreen(<MyBookingsPage />)

    expect(await screen.findByText('No tickets yet.')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /events/i })).toHaveAttribute('href', '/')
  })
})
