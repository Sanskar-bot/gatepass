import { describe, expect, it } from 'vitest'

import { formatMoney, ticketDate, totalFor } from './format'

describe('formatting', () => {
  it('prints rupees the Indian way', () => {
    expect(formatMoney('150000.00')).toBe('₹1,50,000.00')
    expect(formatMoney('0.00')).toBe('₹0.00')
  })

  it('works out totals in whole paise, so 0.10 x 3 is exactly 0.30', () => {
    expect(totalFor('0.10', 3)).toBe('0.30')
    expect(totalFor('1500.00', 2)).toBe('3000.00')
    expect(totalFor('799.99', 7)).toBe('5599.93')
  })

  it('sets the date like a printed ticket, in local time', () => {
    const local = new Date(2027, 1, 7, 19, 30)

    expect(ticketDate(local.toISOString())).toBe('SUN 7 FEB · 19:30')
  })
})
