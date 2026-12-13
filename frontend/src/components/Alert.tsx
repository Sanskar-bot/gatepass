import type { ReactNode } from 'react'

export function Alert({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="border-l-4 border-stamp bg-paper-deep px-3 py-2 text-sm font-semibold">
      {children}
    </p>
  )
}
