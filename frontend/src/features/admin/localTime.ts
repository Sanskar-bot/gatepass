// <input type="datetime-local"> works in naive local time; the API wants aware ISO.

export function fromLocalInput(value: string): string {
  return value ? new Date(value).toISOString() : ''
}

export function toLocalInput(iso: string): string {
  const d = new Date(iso)
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}
