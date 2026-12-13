import type { ReactNode } from 'react'
import { Link, Navigate, useLocation } from 'react-router'

import { useAuth } from './context'

export function RequireAuth({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  const location = useLocation()
  if (!user) {
    // Remember where they were going, so login can send them back.
    return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />
  }
  return <>{children}</>
}

export function RequireAdmin({ children }: { children: ReactNode }) {
  const { user } = useAuth()
  if (!user) return <RequireAuth>{children}</RequireAuth>
  if (user.role !== 'admin') {
    return (
      <section className="mx-auto max-w-xl px-4 py-16 text-center">
        <h1 className="font-display text-4xl font-bold uppercase">Staff only</h1>
        <p className="mt-3 text-ink-soft">This counter is only for admins.</p>
        <Link className="mt-6 inline-block underline" to="/">
          Back to the events
        </Link>
      </section>
    )
  }
  return <>{children}</>
}
