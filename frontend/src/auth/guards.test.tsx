import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router'
import { describe, expect, it } from 'vitest'

import { AuthProvider } from './AuthProvider'
import { RequireAdmin, RequireAuth } from './guards'
import { saveSession } from './session'

function renderAt(path: string) {
  render(
    <AuthProvider baseUrl="http://api.test">
      <MemoryRouter initialEntries={[path]}>
        <Routes>
          <Route path="/login" element={<p>Login page</p>} />
          <Route path="/" element={<p>Events page</p>} />
          <Route path="/bookings" element={<RequireAuth><p>My bookings</p></RequireAuth>} />
          <Route path="/admin" element={<RequireAdmin><p>Admin desk</p></RequireAdmin>} />
        </Routes>
      </MemoryRouter>
    </AuthProvider>,
  )
}

const asUser = (role: 'user' | 'admin') =>
  saveSession({ token: 't', user: { id: 1, email: 'asha@example.com', role } })

describe('route guards', () => {
  it('sends an anonymous visitor to the login page', () => {
    renderAt('/bookings')

    expect(screen.getByText('Login page')).toBeInTheDocument()
    expect(screen.queryByText('My bookings')).not.toBeInTheDocument()
  })

  it('lets a logged-in user through', () => {
    asUser('user')
    renderAt('/bookings')

    expect(screen.getByText('My bookings')).toBeInTheDocument()
  })

  it('keeps a regular user out of the admin desk', () => {
    asUser('user')
    renderAt('/admin')

    expect(screen.queryByText('Admin desk')).not.toBeInTheDocument()
    expect(screen.getByText(/only for admins/i)).toBeInTheDocument()
  })

  it('lets an admin into the admin desk', () => {
    asUser('admin')
    renderAt('/admin')

    expect(screen.getByText('Admin desk')).toBeInTheDocument()
  })
})
