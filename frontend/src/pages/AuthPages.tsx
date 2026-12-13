import { useState, type FormEvent, type ReactNode } from 'react'
import { Link, useLocation, useNavigate } from 'react-router'

import { formErrors, NO_ERRORS, type FormErrors } from '../api/formErrors'
import { useAuth } from '../auth/context'
import { Alert } from '../components/Alert'
import { Button } from '../components/Button'
import { Field } from '../components/Field'

function useCredentialsForm(onSubmit: (email: string, password: string) => Promise<void>) {
  const [errors, setErrors] = useState<FormErrors>(NO_ERRORS)
  const [busy, setBusy] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    setBusy(true)
    setErrors(NO_ERRORS)
    try {
      await onSubmit(String(data.get('email')), String(data.get('password')))
    } catch (error) {
      setErrors(formErrors(error))
      setBusy(false)
    }
  }

  return { errors, busy, handleSubmit }
}

function AuthCard({ title, intro, children }: { title: string; intro: string; children: ReactNode }) {
  return (
    <section className="mx-auto max-w-md px-4 py-12">
      <div className="border-2 border-ink bg-paper shadow-[6px_6px_0_var(--color-ink)]">
        <div className="border-b-2 border-dashed border-ink px-6 py-4">
          <p className="font-mono text-xs uppercase tracking-widest text-ink-soft">Box office</p>
          <h1 className="font-display text-4xl font-bold uppercase leading-none">{title}</h1>
          <p className="mt-2 text-ink-soft">{intro}</p>
        </div>
        <div className="px-6 py-5">{children}</div>
      </div>
    </section>
  )
}

export function LoginPage() {
  const { login, notice } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const from = (location.state as { from?: string } | null)?.from ?? '/'

  const { errors, busy, handleSubmit } = useCredentialsForm(async (email, password) => {
    await login(email, password)
    navigate(from, { replace: true })
  })

  return (
    <AuthCard title="Log in" intro="Show your pass to pick your seats.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {notice && <Alert>{notice}</Alert>}
        {errors.general && <Alert>{errors.general}</Alert>}
        <Field label="Email" name="email" type="email" autoComplete="email" required error={errors.fields.email} />
        <Field
          label="Password"
          name="password"
          type="password"
          autoComplete="current-password"
          required
          error={errors.fields.password}
        />
        <Button type="submit" disabled={busy} className="w-full">
          {busy ? 'Checking…' : 'Log in'}
        </Button>
        <p className="text-sm">
          New here?{' '}
          <Link to="/register" className="underline">
            Get a pass
          </Link>
        </p>
      </form>
    </AuthCard>
  )
}

export function RegisterPage() {
  const { api, login } = useAuth()
  const navigate = useNavigate()

  const { errors, busy, handleSubmit } = useCredentialsForm(async (email, password) => {
    await api.register(email, password)
    // Asking for the same details twice adds nothing, so log straight in.
    await login(email, password)
    navigate('/', { replace: true })
  })

  return (
    <AuthCard title="Get a pass" intro="One account for every show on the board.">
      <form onSubmit={handleSubmit} className="space-y-4" noValidate>
        {errors.general && <Alert>{errors.general}</Alert>}
        <Field label="Email" name="email" type="email" autoComplete="email" required error={errors.fields.email} />
        <Field
          label="Password"
          name="password"
          type="password"
          autoComplete="new-password"
          required
          hint="At least 8 characters."
          error={errors.fields.password}
        />
        <Button type="submit" disabled={busy} className="w-full">
          {busy ? 'Issuing…' : 'Create account'}
        </Button>
        <p className="text-sm">
          Already have one?{' '}
          <Link to="/login" className="underline">
            Log in
          </Link>
        </p>
      </form>
    </AuthCard>
  )
}
