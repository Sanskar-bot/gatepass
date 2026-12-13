import { screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import type { GatepassEvent } from '../api/types'
import { apiError, mockApi } from '../test/http'
import { makeEvent, renderScreen } from '../test/render'
import { AdminPage } from './AdminPage'

afterEach(() => vi.unstubAllGlobals())

describe('AdminPage', () => {
  it('creates an event with seats and an aware start time, then lists it', async () => {
    const listed: GatepassEvent[] = []
    const { calls } = mockApi({
      'GET /api/events': () => ({ status: 200, body: listed }),
      'POST /api/events': (body) => {
        const created = makeEvent({ id: 30, ...(body as object), seats_available: 120 })
        listed.push(created)
        return { status: 201, body: created }
      },
    })
    renderScreen(<AdminPage />, { role: 'admin' })
    const user = userEvent.setup()
    const form = await screen.findByRole('form', { name: 'New event' })

    await user.type(within(form).getByLabelText('Code'), 'GOA-SUNSET-0301')
    await user.type(within(form).getByLabelText('Name'), 'Sunset Sessions')
    await user.type(within(form).getByLabelText('Venue'), 'Vagator Beach, Goa')
    await user.selectOptions(within(form).getByLabelText('Category'), 'concert')
    await user.type(within(form).getByLabelText('Starts'), '2027-03-01T18:30')
    await user.type(within(form).getByLabelText('Ticket price (₹)'), '1200')
    await user.type(within(form).getByLabelText('Seats'), '120')
    await user.click(within(form).getByRole('button', { name: 'Create event' }))

    expect(await screen.findByText('Sunset Sessions')).toBeInTheDocument()
    expect(calls.find((c) => c.method === 'POST')?.body).toEqual({
      code: 'GOA-SUNSET-0301',
      name: 'Sunset Sessions',
      venue: 'Vagator Beach, Goa',
      category: 'concert',
      starts_at: new Date(2027, 2, 1, 18, 30).toISOString(),
      ticket_price: '1200.00',
      seats: 120,
    })
  })

  it('edits an event without sending seats', async () => {
    const { calls } = mockApi({
      'GET /api/events': { status: 200, body: [makeEvent()] },
      'PUT /api/events/7': (body) => ({ status: 200, body: makeEvent(body as object) }),
    })
    renderScreen(<AdminPage />, { role: 'admin' })
    const user = userEvent.setup()

    await user.click(await screen.findByRole('button', { name: 'Edit' }))
    const form = screen.getByRole('form', { name: 'Edit event' })
    expect(within(form).queryByLabelText('Seats')).not.toBeInTheDocument()
    expect(within(form).getByText('Seats change through bookings or Add seats.')).toBeInTheDocument()
    await user.clear(within(form).getByLabelText('Name'))
    await user.type(within(form).getByLabelText('Name'), 'Jazz, late show')
    await user.click(within(form).getByRole('button', { name: 'Save changes' }))

    await screen.findByRole('form', { name: 'New event' })
    const put = calls.find((c) => c.method === 'PUT')
    expect(put?.body).toMatchObject({ name: 'Jazz, late show', ticket_price: '650.00' })
    expect(put?.body).not.toHaveProperty('seats')
  })

  it('explains when an event with bookings cannot be deleted', async () => {
    mockApi({
      'GET /api/events': { status: 200, body: [makeEvent()] },
      'DELETE /api/events/7': apiError(409, 'event_has_bookings', 'An event with bookings cannot be deleted.'),
    })
    renderScreen(<AdminPage />, { role: 'admin' })
    const user = userEvent.setup()

    await user.click(await screen.findByRole('button', { name: 'Delete' }))
    await user.click(screen.getByRole('button', { name: 'Yes, delete' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('An event with bookings cannot be deleted.')
  })

  it('shows why zero seats cannot be added', async () => {
    mockApi({
      'GET /api/events': { status: 200, body: [makeEvent()] },
      'POST /api/events/7/add-seats': apiError(400, 'invalid_seat_count', 'Seats to add must be a whole number, 1 or more.'),
    })
    renderScreen(<AdminPage />, { role: 'admin' })
    const user = userEvent.setup()

    await user.type(await screen.findByLabelText(/Seats to add/), '0')
    await user.click(screen.getByRole('button', { name: 'Add seats' }))

    expect(await screen.findByRole('alert')).toHaveTextContent('Seats to add must be a whole number, 1 or more.')
  })
})
