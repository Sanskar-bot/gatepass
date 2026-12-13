import { createContext, useContext } from 'react'

import type { GatepassApi } from '../api/resources'
import type { User } from '../api/types'

export type AuthContextValue = {
  user: User | null
  api: GatepassApi
  notice: string | null
  login: (email: string, password: string) => Promise<User>
  logout: (notice?: string) => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthProvider')
  return value
}
