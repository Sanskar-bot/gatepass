// Mirrors backend/app/api/schemas.py. Money arrives as a string ("1500.00")
// and times as ISO 8601 with an offset.

export type Role = 'user' | 'admin'

export type User = {
  id: number
  email: string
  role: Role
}

export type LoginResponse = {
  access_token: string
  token_type: 'bearer'
  user: User
}

export const CATEGORIES = ['concert', 'conference', 'sports', 'theatre', 'other'] as const
export type Category = (typeof CATEGORIES)[number]

export type GatepassEvent = {
  id: number
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  ticket_price: string
  seats_available: number
  is_sold_out: boolean
  has_started: boolean
}

/** What an admin can edit. Seats are left out: they move only through bookings and add-seats. */
export type EventDetailsInput = {
  code: string
  name: string
  venue: string
  category: Category
  starts_at: string
  ticket_price: string
}

export type NewEventInput = EventDetailsInput & { seats: number }

export type BookingStatus = 'confirmed' | 'cancelled'

export type Booking = {
  id: number
  event_id: number
  tickets: number
  total_price: string
  booked_at: string
  status: BookingStatus
}

export type MyBooking = Booking & {
  event: GatepassEvent
  can_cancel: boolean
}
