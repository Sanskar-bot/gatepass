import { describe, expect, it } from 'vitest'

import { toSearchQuery } from './filters'

describe('toSearchQuery', () => {
  it('is null when no filter is filled in', () => {
    expect(toSearchQuery(new URLSearchParams('name=&category='))).toBeNull()
  })

  it('passes text, category and prices through and skips empty ones', () => {
    const query = toSearchQuery(new URLSearchParams('name=jazz&venue=&category=concert&max_price=700'))

    expect(query?.toString()).toBe('name=jazz&category=concert&max_price=700')
  })

  it('turns a date range into aware times covering both whole days in local time', () => {
    const query = toSearchQuery(new URLSearchParams('from=2027-01-20&to=2027-01-22'))

    expect(query?.get('starts_from')).toBe(new Date(2027, 0, 20, 0, 0, 0).toISOString())
    expect(query?.get('starts_to')).toBe(new Date(2027, 0, 22, 23, 59, 59).toISOString())
  })
})
