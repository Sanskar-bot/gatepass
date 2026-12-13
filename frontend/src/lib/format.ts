const rupees = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' })

// Prices arrive as strings like "1500.00". Maths happens on whole paise so a
// float never rounds a total.
function toPaise(amount: string): number {
  const [whole, fraction = ''] = amount.split('.')
  return Number(whole) * 100 + Number(fraction.padEnd(2, '0').slice(0, 2))
}

function fromPaise(paise: number): string {
  return `${Math.floor(paise / 100)}.${String(paise % 100).padStart(2, '0')}`
}

export function formatMoney(amount: string): string {
  return rupees.format(toPaise(amount) / 100)
}

export function totalFor(price: string, tickets: number): string {
  return fromPaise(toPaise(price) * tickets)
}

const DAYS = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
const MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']

export function ticketDate(iso: string): string {
  const date = new Date(iso)
  const time = `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
  return `${DAYS[date.getDay()]} ${date.getDate()} ${MONTHS[date.getMonth()]} · ${time}`
}
