/** Filter names as they appear in the page URL. */
export const FILTER_KEYS = ['name', 'venue', 'category', 'from', 'to', 'min_price', 'max_price'] as const

const PASSED_THROUGH = ['name', 'venue', 'category', 'min_price', 'max_price'] as const

/** Turn the page's URL filters into the API's search query, or null when none are set. */
export function toSearchQuery(params: URLSearchParams): URLSearchParams | null {
  const query = new URLSearchParams()
  for (const key of PASSED_THROUGH) {
    const value = params.get(key)?.trim()
    if (value) query.set(key, value)
  }
  // The URL keeps plain dates so a shared link stays readable. The API needs
  // aware times, so a date becomes the start or end of that day where the user is.
  const from = params.get('from')
  if (from) query.set('starts_from', localDay(from, 0, 0, 0).toISOString())
  const to = params.get('to')
  if (to) query.set('starts_to', localDay(to, 23, 59, 59).toISOString())
  return query.size > 0 ? query : null
}

function localDay(date: string, hours: number, minutes: number, seconds: number): Date {
  const [year, month, day] = date.split('-').map(Number)
  return new Date(year, month - 1, day, hours, minutes, seconds)
}
