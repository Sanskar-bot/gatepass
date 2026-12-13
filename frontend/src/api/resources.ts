import type { ApiClient } from './client'
import type {
  Booking,
  EventDetailsInput,
  GatepassEvent,
  LoginResponse,
  MyBooking,
  NewEventInput,
  User,
} from './types'

export function gatepassApi(client: ApiClient) {
  const { request } = client
  return {
    register: (email: string, password: string) =>
      request<User>('POST', '/api/auth/register', { email, password }),
    login: (email: string, password: string) =>
      request<LoginResponse>('POST', '/api/auth/login', { email, password }),

    listEvents: () => request<GatepassEvent[]>('GET', '/api/events'),
    searchEvents: (query: URLSearchParams) =>
      request<GatepassEvent[]>('GET', `/api/events/search?${query.toString()}`),
    createEvent: (input: NewEventInput) => request<GatepassEvent>('POST', '/api/events', input),
    updateEvent: (id: number, input: EventDetailsInput) =>
      request<GatepassEvent>('PUT', `/api/events/${id}`, input),
    deleteEvent: (id: number) => request<void>('DELETE', `/api/events/${id}`),
    addSeats: (id: number, seats: number) =>
      request<GatepassEvent>('POST', `/api/events/${id}/add-seats`, { seats }),

    book: (eventId: number, tickets: number) =>
      request<Booking>('POST', `/api/events/${eventId}/book`, { tickets }),
    myBookings: () => request<MyBooking[]>('GET', '/api/bookings/me'),
    cancelBooking: (id: number) => request<Booking>('POST', `/api/bookings/${id}/cancel`),
  }
}

export type GatepassApi = ReturnType<typeof gatepassApi>
