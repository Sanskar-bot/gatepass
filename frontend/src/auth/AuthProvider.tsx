import { useCallback, useMemo, useState, type ReactNode } from 'react'

import { createApiClient } from '../api/client'
import { gatepassApi } from '../api/resources'
import { API_URL } from '../config'
import { AuthContext } from './context'
import { clearSession, loadSession, saveSession, type Session } from './session'

export function AuthProvider({
  children,
  baseUrl = API_URL,
}: {
  children: ReactNode
  baseUrl?: string
}) {
  const [session, setSession] = useState<Session | null>(loadSession)
  const [notice, setNotice] = useState<string | null>(null)

  const logout = useCallback((message?: string) => {
    clearSession()
    setSession(null)
    setNotice(message ?? null)
  }, [])

  const api = useMemo(
    () =>
      gatepassApi(
        createApiClient({
          baseUrl,
          // Read per request, so the client never has to be rebuilt on login.
          getToken: () => loadSession()?.token ?? null,
          onUnauthorized: () => logout('Your session ended. Log in again to carry on.'),
        }),
      ),
    [baseUrl, logout],
  )

  const login = useCallback(
    async (email: string, password: string) => {
      const result = await api.login(email, password)
      const next = { token: result.access_token, user: result.user }
      saveSession(next)
      setSession(next)
      setNotice(null)
      return result.user
    },
    [api],
  )

  const value = useMemo(
    () => ({ user: session?.user ?? null, api, notice, login, logout }),
    [session, api, notice, login, logout],
  )
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
