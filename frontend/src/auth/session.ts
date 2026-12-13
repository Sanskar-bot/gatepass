import type { User } from '../api/types'

// The token lives in localStorage: simple, and it survives a refresh. The cost
// is that any script injected into the page could read it; see docs/decisions.md.
const KEY = 'gatepass.session'

export type Session = { token: string; user: User }

export function loadSession(): Session | null {
  const raw = localStorage.getItem(KEY)
  if (!raw) return null
  try {
    return JSON.parse(raw) as Session
  } catch {
    localStorage.removeItem(KEY)
    return null
  }
}

export function saveSession(session: Session): void {
  localStorage.setItem(KEY, JSON.stringify(session))
}

export function clearSession(): void {
  localStorage.removeItem(KEY)
}
