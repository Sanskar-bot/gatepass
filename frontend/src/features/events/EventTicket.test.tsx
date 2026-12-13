import { screen } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'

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
})
