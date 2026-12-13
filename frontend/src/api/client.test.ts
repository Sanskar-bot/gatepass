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
})
