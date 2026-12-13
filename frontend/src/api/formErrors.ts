import { ApiError } from './client'

// Rule errors from the backend carry only a code and a message. These belong
// next to an input, so the form maps them onto it.
const FIELD_FOR_CODE: Record<string, string> = {
  invalid_email: 'email',
  duplicate_email: 'email',
  invalid_password: 'password',
  duplicate_event_code: 'code',
  event_in_past: 'starts_at',
  invalid_ticket_price: 'ticket_price',
  invalid_seat_count: 'seats',
}

export type FormErrors = { fields: Record<string, string>; general: string | null }

export const NO_ERRORS: FormErrors = { fields: {}, general: null }

export function formErrors(error: unknown): FormErrors {
  if (!(error instanceof ApiError)) {
    return { fields: {}, general: 'Something went wrong. Try again.' }
  }
  const field = FIELD_FOR_CODE[error.code]
  if (field) return { fields: { [field]: error.message }, general: null }
  if (Object.keys(error.fields).length > 0) {
    return { fields: error.fields, general: error.message }
  }
  return { fields: {}, general: error.message }
}

/** One line for places that have no inputs to attach a message to. */
export function errorMessage(error: unknown): string {
  const { general, fields } = formErrors(error)
  return general ?? Object.values(fields)[0] ?? 'Something went wrong. Try again.'
}
