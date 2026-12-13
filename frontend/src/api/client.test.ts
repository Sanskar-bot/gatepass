import { afterEach, describe, expect, it, vi } from 'vitest'

import { ApiError, createApiClient } from './client'

function respondWith(status: number, body?: unknown) {
  const fetchMock = vi.fn().mockResolvedValue(
    new Response(body === undefined ? null : JSON.stringify(body), {
      status,
      headers: { 'Content-Type': 'application/json' },
    }),
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function client(overrides: Partial<Parameters<typeof createApiClient>[0]> = {}) {
  return createApiClient({
    baseUrl: 'http://api.test',
    getToken: () => null,
    onUnauthorized: () => {},
    ...overrides,
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('api client', () => {
  it('turns the backend error shape into an ApiError with code, message and fields', async () => {
    respondWith(422, {
      error: {
        code: 'validation_error',
        message: 'Some fields are missing or have the wrong type.',
        fields: { password: 'Field required' },
      },
    })

    const failure = client().request('POST', '/api/auth/register', { email: 'a@b.co' })

    await expect(failure).rejects.toEqual(
      new ApiError(422, 'validation_error', 'Some fields are missing or have the wrong type.', {
        password: 'Field required',
      }),
    )
    await expect(failure).rejects.toMatchObject({ fields: { password: 'Field required' } })
  })

  it('sends the bearer token when the user is logged in', async () => {
    const fetchMock = respondWith(200, [])

    await client({ getToken: () => 'abc.def.ghi' }).request('GET', '/api/events')

    const [url, init] = fetchMock.mock.calls[0]
    expect(url).toBe('http://api.test/api/events')
    expect(new Headers(init.headers).get('Authorization')).toBe('Bearer abc.def.ghi')
  })

  it('calls onUnauthorized on a 401 and still rejects', async () => {
    respondWith(401, { error: { code: 'invalid_token', message: 'Your session has expired.' } })
    const onUnauthorized = vi.fn()

    const failure = client({ getToken: () => 'old.token', onUnauthorized }).request(
      'GET',
      '/api/bookings/me',
    )

    await expect(failure).rejects.toMatchObject({ status: 401, code: 'invalid_token' })
    expect(onUnauthorized).toHaveBeenCalledOnce()
  })

  it('does not log out on a 401 when no token was sent, like a wrong password', async () => {
    respondWith(401, { error: { code: 'invalid_credentials', message: 'Email or password is incorrect.' } })
    const onUnauthorized = vi.fn()

    const failure = client({ onUnauthorized }).request('POST', '/api/auth/login', {})

    await expect(failure).rejects.toMatchObject({ code: 'invalid_credentials' })
    expect(onUnauthorized).not.toHaveBeenCalled()
  })

  it('resolves to undefined for a 204 with no body', async () => {
    respondWith(204)

    await expect(client().request('DELETE', '/api/events/3')).resolves.toBeUndefined()
  })

  it('reports an unreachable server or a non-JSON reply as an ApiError', async () => {
    vi.stubGlobal('fetch', vi.fn().mockRejectedValue(new TypeError('Failed to fetch')))
    await expect(client().request('GET', '/api/events')).rejects.toMatchObject({
      status: 0,
      code: 'unreachable',
    })

    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(new Response('<h1>Bad Gateway</h1>', { status: 502 })))
    await expect(client().request('GET', '/api/events')).rejects.toMatchObject({
      status: 502,
      code: 'unexpected_response',
    })
  })
})
