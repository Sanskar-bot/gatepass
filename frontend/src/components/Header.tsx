import { Link, NavLink, useNavigate } from 'react-router'

import { useAuth } from '../auth/context'

const navClass = ({ isActive }: { isActive: boolean }) =>
  `font-mono text-xs font-semibold uppercase tracking-widest underline-offset-4 hover:underline ${
    isActive ? 'underline decoration-marigold decoration-4' : ''
  }`

export function Header() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="border-b-4 border-double border-ink bg-paper">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
        <Link to="/" className="mr-auto flex items-baseline gap-2">
          <span className="font-display text-3xl font-black uppercase tracking-tight">Gatepass</span>
          <span className="hidden font-mono text-[11px] uppercase tracking-widest text-ink-soft sm:inline">
            Box office
          </span>
        </Link>
        {user ? (
          <>
            <nav aria-label="Main" className="flex items-center gap-5">
              <NavLink to="/" end className={navClass}>
                Events
              </NavLink>
              <NavLink to="/bookings" className={navClass}>
                My bookings
              </NavLink>
              {user.role === 'admin' && (
                <NavLink to="/admin" className={navClass}>
                  Admin
                </NavLink>
              )}
            </nav>
            <div className="flex items-center gap-3">
              <span className="max-w-48 truncate font-mono text-xs text-ink-soft">{user.email}</span>
              <button
                type="button"
                onClick={() => {
                  logout()
                  navigate('/login')
                }}
                className="border-2 border-ink px-2 py-1 font-mono text-xs font-semibold uppercase hover:bg-ink hover:text-paper"
              >
                Log out
              </button>
            </div>
          </>
        ) : (
          <nav aria-label="Account" className="flex items-center gap-5">
            <NavLink to="/login" className={navClass}>
              Log in
            </NavLink>
            <NavLink to="/register" className={navClass}>
              Get a pass
            </NavLink>
          </nav>
        )}
      </div>
    </header>
  )
}
