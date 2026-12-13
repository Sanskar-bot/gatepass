import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { describe, expect, it } from 'vitest'

import { AuthProvider } from '../auth/AuthProvider'
import { loadSession, saveSession } from '../auth/session'
import { Header } from './Header'

function renderHeader() {
  render(
    <AuthProvider baseUrl="http://api.test">
      <MemoryRouter>
        <Header />
        <Routes>
          <Route path="/" element={<p>Events page</p>} />
          <Route path="/login" element={<p>Login page</p>} />
        </Routes>
      </MemoryRouter>
    </AuthProvider>,
  )
}

describe('header', () => {
  it('shows who is logged in and logs them out', async () => {
    saveSession({ token: 't', user: { id: 1, email: 'asha@example.com', role: 'user' } })
    renderHeader()

    expect(screen.getByText('asha@example.com')).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Admin' })).not.toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Log out' }))

    expect(loadSession()).toBeNull()
    expect(screen.getByText('Login page')).toBeInTheDocument()
  })

  it('shows the admin link only to admins', () => {
    saveSession({ token: 't', user: { id: 2, email: 'admin@gatepass.dev', role: 'admin' } })
    renderHeader()

    expect(screen.getByRole('link', { name: 'Admin' })).toBeInTheDocument()
  })
})
