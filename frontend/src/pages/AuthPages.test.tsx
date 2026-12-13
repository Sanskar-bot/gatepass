import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { AuthProvider } from '../auth/AuthProvider'
import { apiError, mockApi } from '../test/http'
import { LoginPage, RegisterPage } from './AuthPages'

const ASHA = { id: 1, email: 'asha@example.com', role: 'user' }
const LOGGED_IN = { status: 200, body: { access_token: 'tok', token_type: 'bearer', user: ASHA } }

function renderAt(path: string, state?: unknown) {
  render(
    <AuthProvider baseUrl="http://api.test">
      <MemoryRouter initialEntries={[{ pathname: path, state }]}>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/" element={<p>Events page</p>} />
          <Route path="/bookings" element={<p>My bookings</p>} />
        </Routes>
      </MemoryRouter>
    </AuthProvider>,
  )
}

async function fillAndSubmit(button: string, email = 'asha@example.com', password = 'correct horse') {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Email'), email)
  await user.type(screen.getByLabelText('Password'), password)
  await user.click(screen.getByRole('button', { name: button }))
}

afterEach(() => vi.unstubAllGlobals())

describe('register', () => {
  it('shows a rule broken by the password next to the password input', async () => {
    mockApi({
      'POST /api/auth/register': apiError(400, 'invalid_password', 'Password must be at least 8 characters.'),
    })
    renderAt('/register')

    await fillAndSubmit('Create account', 'asha@example.com', 'short')

    expect(await screen.findByText('Password must be at least 8 characters.')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toHaveAccessibleDescription(
      expect.stringContaining('Password must be at least 8 characters.'),
    )
  })

  it('shows the fields a 422 names next to their inputs', async () => {
    mockApi({
      'POST /api/auth/register': apiError(422, 'validation_error', 'Some fields are missing.', {
        email: 'Input should be a valid string',
      }),
    })
    renderAt('/register')

    await fillAndSubmit('Create account')

    expect(await screen.findByLabelText('Email')).toHaveAccessibleDescription(
      'Input should be a valid string',
    )
  })

  it('logs the new user in and opens the events', async () => {
    mockApi({ 'POST /api/auth/register': { status: 201, body: ASHA }, 'POST /api/auth/login': LOGGED_IN })
    renderAt('/register')

    await fillAndSubmit('Create account')

    expect(await screen.findByText('Events page')).toBeInTheDocument()
  })
})

describe('login', () => {
  it('shows the message for wrong details', async () => {
    mockApi({
      'POST /api/auth/login': apiError(401, 'invalid_credentials', 'Email or password is incorrect.'),
    })
    renderAt('/login')

    await fillAndSubmit('Log in')

    expect(await screen.findByRole('alert')).toHaveTextContent('Email or password is incorrect.')
  })

  it('sends the user back to the page they wanted', async () => {
    mockApi({ 'POST /api/auth/login': LOGGED_IN })
    renderAt('/login', { from: '/bookings' })

    await fillAndSubmit('Log in')

    expect(await screen.findByText('My bookings')).toBeInTheDocument()
  })
})
