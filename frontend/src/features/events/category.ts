import type { Category } from '../../api/types'

// Full class names, so Tailwind can see them when it scans the source.
export const CATEGORY_BAND: Record<Category, string> = {
  concert: 'bg-cat-concert',
  conference: 'bg-cat-conference',
  sports: 'bg-cat-sports',
  theatre: 'bg-cat-theatre',
  other: 'bg-cat-other',
}

export const CATEGORY_TEXT: Record<Category, string> = {
  concert: 'text-cat-concert',
  conference: 'text-cat-conference',
  sports: 'text-cat-sports',
  theatre: 'text-cat-theatre',
  other: 'text-cat-other',
}
