import type { ButtonHTMLAttributes } from 'react'

type Variant = 'primary' | 'quiet' | 'danger'

const STYLES: Record<Variant, string> = {
  primary: 'bg-marigold text-ink border-ink hover:bg-marigold-deep',
  quiet: 'bg-transparent text-ink border-ink hover:bg-paper-deep',
  danger: 'bg-ink text-paper border-ink hover:bg-stamp hover:border-stamp',
}

export function Button({
  variant = 'primary',
  className = '',
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }) {
  return (
    <button
      className={`border-2 px-4 py-2 font-mono text-sm font-semibold uppercase tracking-wider transition-colors disabled:cursor-not-allowed disabled:opacity-50 ${STYLES[variant]} ${className}`}
      {...props}
    />
  )
}
