/** Filter names as they appear in the page URL. */
export const FILTER_KEYS = ['name', 'venue', 'category', 'from', 'to', 'min_price', 'max_price'] as const

/** Turn the page's URL filters into the API's search query, or null when none are set. */
export function toSearchQuery(_params: URLSearchParams): URLSearchParams | null {
  return null
}
