import { screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { apiError, mockApi } from '../test/http'
import { makeEvent, renderScreen } from '../test/render'
import { EventsPage } from './EventsPage'

afterEach(() => vi.unstubAllGlobals())

describe('EventsPage', () => {
  it('lists the upcoming events when no filter is set', async () => {
    mockApi({ 'GET /api/events': { status: 200, body: [makeEvent()] } })
    renderScreen(<EventsPage />)

    expect(await screen.findByText('Jazz Evening at the Courtyard')).toBeInTheDocument()
  })

  it('searches by name and category', async () => {
    const { calls } = mockApi({
      'GET /api/events': { status: 200, body: [] },
      'GET /api/events/search': { status: 200, body: [makeEvent({ name: 'Jazz by the Lake' })] },
    })
    renderScreen(<EventsPage />)
    const user = userEvent.setup()

    await user.type(screen.getByLabelText('Name'), 'jazz')
    await user.selectOptions(screen.getByLabelText('Category'), 'concert')
    await user.click(screen.getByRole('button', { name: 'Search' }))

    expect(await screen.findByText('Jazz by the Lake')).toBeInTheDocument()
    expect(calls.map((c) => c.path)).toContain('/api/events/search?name=jazz&category=concert')
  })

  it('says so when nothing matches, and shows a bad range as an error', async () => {
    mockApi({
      'GET /api/events/search?name=zzz': { status: 200, body: [] },
      'GET /api/events/search?min_price=900&max_price=100': apiError(
        400,
        'invalid_search_range',
        'The minimum price is above the maximum price.',
      ),
    })
    renderScreen(<EventsPage />, { path: '/?name=zzz' })
    expect(await screen.findByText(/Nothing on for those filters/)).toBeInTheDocument()

    renderScreen(<EventsPage />, { path: '/?min_price=900&max_price=100' })
    expect(await screen.findByRole('alert')).toHaveTextContent('The minimum price is above the maximum price.')
  })
})
