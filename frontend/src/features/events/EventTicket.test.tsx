import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { apiError, mockApi } from '../../test/http'
import { makeEvent, renderScreen } from '../../test/render'
import { EventTicket } from './EventTicket'

afterEach(() => vi.unstubAllGlobals())

describe('EventTicket', () => {
  it('lets you book an upcoming event with seats', () => {
    renderScreen(<EventTicket event={makeEvent()} />)

    expect(screen.getByRole('button', { name: 'Book' })).toBeEnabled()
  })

  it.each([
    ['HOUSE FULL', { is_sold_out: true, seats_available: 0 }],
    ['DOORS CLOSED', { has_started: true }],
  ])('disables booking and stamps %s', (stamp, overrides) => {
    renderScreen(<EventTicket event={makeEvent(overrides)} />)

    expect(screen.getByRole('button', { name: 'Book' })).toBeDisabled()
    expect(screen.getByLabelText('Tickets')).toBeDisabled()
    expect(screen.getByText(stamp)).toBeInTheDocument()
  })

  it('books the chosen number of tickets and shows the confirmation', async () => {
    const { calls } = mockApi({
      'POST /api/events/7/book': {
        status: 201,
        body: { id: 14, event_id: 7, tickets: 2, total_price: '1300.00', booked_at: '2027-01-01T12:00:00+00:00', status: 'confirmed' },
      },
    })
    renderScreen(<EventTicket event={makeEvent({ ticket_price: '650.00' })} />)
    const user = userEvent.setup()

    await user.clear(screen.getByLabelText('Tickets'))
    await user.type(screen.getByLabelText('Tickets'), '2')
    expect(screen.getByText('₹1,300.00')).toBeInTheDocument()
    await user.click(screen.getByRole('button', { name: 'Book' }))

    expect(await screen.findByRole('status')).toHaveTextContent('ADMIT 2 · Booking #14 · ₹1,300.00')
    expect(calls).toContainEqual({ method: 'POST', path: '/api/events/7/book', body: { tickets: 2 } })
  })

  it('shows the reason when the booking is refused', async () => {
    mockApi({
      'POST /api/events/7/book': apiError(409, 'not_enough_seats', 'Not enough seats left for 1 tickets.'),
    })
    renderScreen(<EventTicket event={makeEvent()} />)

    await userEvent.click(screen.getByRole('button', { name: 'Book' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Not enough seats left')
  })

  it('sends a count above the seats left so the box office can explain', async () => {
    const { calls } = mockApi({
      'POST /api/events/7/book': apiError(409, 'not_enough_seats', 'Not enough seats left for 20 tickets.'),
    })
    renderScreen(<EventTicket event={makeEvent({ seats_available: 10 })} />)
    const user = userEvent.setup()

    await user.clear(screen.getByLabelText('Tickets'))
    await user.type(screen.getByLabelText('Tickets'), '20')
    await user.click(screen.getByRole('button', { name: 'Book' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Not enough seats left for 20 tickets.')
    expect(calls).toHaveLength(1)
  })
})
