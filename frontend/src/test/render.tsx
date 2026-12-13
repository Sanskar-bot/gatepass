import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render } from '@testing-library/react'
import type { ReactNode } from 'react'
import { MemoryRouter, Route, Routes } from 'react-router'

import type { GatepassEvent, Role } from '../api/types'
import { AuthProvider } from '../auth/AuthProvider'
import { saveSession } from '../auth/session'

/** Render a screen with the same providers as the app, logged in as `role`. */
export function renderScreen(ui: ReactNode, { path = '/', role = 'user' as Role } = {}) {
  saveSession({ token: 'tok', user: { id: 1, email: `${role}@example.com`, role } })
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider baseUrl="http://api.test">
        <MemoryRouter initialEntries={[path]}>
          <Routes>
            <Route path="*" element={ui} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>
    </QueryClientProvider>,
  )
}

export function makeEvent(overrides: Partial<GatepassEvent> = {}): GatepassEvent {
  return {
    id: 7,
    code: 'PUN-JAZZ-0207',
    name: 'Jazz Evening at the Courtyard',
    venue: 'The Courtyard, Koregaon Park, Pune',
    category: 'concert',
    starts_at: '2027-02-07T14:00:00+00:00',
    ticket_price: '650.00',
    seats_available: 10,
    is_sold_out: false,
    has_started: false,
    ...overrides,
  }
}
