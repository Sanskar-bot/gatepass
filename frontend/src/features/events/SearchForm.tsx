import type { FormEvent } from 'react'

import { CATEGORIES } from '../../api/types'
import { Button } from '../../components/Button'
import { FILTER_KEYS } from './filters'

const inputClass = 'mt-1 w-full border-2 border-ink bg-paper px-2 py-1.5 text-sm'
const labelClass = 'block font-mono text-[11px] font-semibold uppercase tracking-widest'

export function SearchForm({
  params,
  onSearch,
}: {
  params: URLSearchParams
  onSearch: (next: URLSearchParams) => void
}) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    const next = new URLSearchParams()
    for (const key of FILTER_KEYS) {
      const value = String(data.get(key) ?? '').trim()
      if (value) next.set(key, value)
    }
    onSearch(next)
  }

  return (
    // Keyed on the URL so Clear and back/forward reset what the inputs show.
    <form
      key={params.toString()}
      onSubmit={handleSubmit}
      role="search"
      className="grid grid-cols-2 gap-3 border-2 border-ink bg-paper-deep p-4 md:grid-cols-4 lg:grid-cols-8"
    >
      <label className="col-span-2 lg:col-span-2">
        <span className={labelClass}>Name</span>
        <input name="name" defaultValue={params.get('name') ?? ''} className={inputClass} />
      </label>
      <label className="col-span-2 lg:col-span-2">
        <span className={labelClass}>Venue</span>
        <input name="venue" defaultValue={params.get('venue') ?? ''} className={inputClass} />
      </label>
      <label className="col-span-2 md:col-span-1">
        <span className={labelClass}>Category</span>
        <select name="category" defaultValue={params.get('category') ?? ''} className={inputClass}>
          <option value="">All</option>
          {CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
      </label>
      <label>
        <span className={labelClass}>From</span>
        <input type="date" name="from" defaultValue={params.get('from') ?? ''} className={inputClass} />
      </label>
      <label>
        <span className={labelClass}>To</span>
        <input type="date" name="to" defaultValue={params.get('to') ?? ''} className={inputClass} />
      </label>
      <div className="col-span-2 grid grid-cols-2 gap-3 md:col-span-1 lg:col-span-1 lg:grid-cols-1">
        <label>
          <span className={labelClass}>Min ₹</span>
          <input type="number" min={0} name="min_price" defaultValue={params.get('min_price') ?? ''} className={inputClass} />
        </label>
        <label>
          <span className={labelClass}>Max ₹</span>
          <input type="number" min={0} name="max_price" defaultValue={params.get('max_price') ?? ''} className={inputClass} />
        </label>
      </div>
      <div className="col-span-2 flex items-end gap-2 md:col-span-4 lg:col-span-8">
        <Button type="submit">Search</Button>
        <Button type="button" variant="quiet" onClick={() => onSearch(new URLSearchParams())}>
          Clear filters
        </Button>
      </div>
    </form>
  )
}
