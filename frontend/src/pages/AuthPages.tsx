import { Field } from '../components/Field'

export function RegisterPage() {
  return (
    <form>
      <Field label="Email" name="email" type="email" />
      <Field label="Password" name="password" type="password" />
      <button type="submit">Create account</button>
    </form>
  )
}

export function LoginPage() {
  return (
    <form>
      <Field label="Email" name="email" type="email" />
      <Field label="Password" name="password" type="password" />
      <button type="submit">Log in</button>
    </form>
  )
}
