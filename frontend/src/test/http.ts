import { vi } from 'vitest'

type Reply = { status: number; body?: unknown }
type Handler = Reply | ((body: unknown) => Reply)

/**
 * Replace fetch with a table of "METHOD /path" -> reply. Unlisted calls fail
 * loudly, so a test never passes because of a request it didn't expect.
 */
export function mockApi(routes: Record<string, Handler>) {
  const calls: { method: string; path: string; body: unknown }[] = []
  const fetchMock = vi.fn(async (url: string, init: RequestInit = {}) => {
    const method = init.method ?? 'GET'
    const { pathname, search } = new URL(url)
    const body = init.body ? JSON.parse(String(init.body)) : undefined
    calls.push({ method, path: pathname + search, body })
    const handler = routes[`${method} ${pathname + search}`] ?? routes[`${method} ${pathname}`]
    if (!handler) throw new Error(`Unexpected request: ${method} ${pathname}${search}`)
    const reply = typeof handler === 'function' ? handler(body) : handler
    return new Response(reply.body === undefined ? null : JSON.stringify(reply.body), {
      status: reply.status,
      headers: { 'Content-Type': 'application/json' },
    })
  })
  vi.stubGlobal('fetch', fetchMock)
  return { calls }
}

export function apiError(status: number, code: string, message: string, fields?: Record<string, string>): Reply {
  return { status, body: { error: { code, message, ...(fields ? { fields } : {}) } } }
}
