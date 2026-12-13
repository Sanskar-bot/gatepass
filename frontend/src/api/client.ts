export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly fields: Record<string, string>

  constructor(status: number, code: string, message: string, fields: Record<string, string> = {}) {
    super(message)
    this.status = status
    this.code = code
    this.fields = fields
  }
}

type ClientOptions = {
  baseUrl: string
  getToken: () => string | null
  onUnauthorized: () => void
}

type ErrorBody = {
  error?: { code?: string; message?: string; fields?: Record<string, string> }
}

export type ApiClient = ReturnType<typeof createApiClient>

export function createApiClient({ baseUrl, getToken, onUnauthorized }: ClientOptions) {
  async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const headers = new Headers()
    if (body !== undefined) headers.set('Content-Type', 'application/json')
    const token = getToken()
    if (token) headers.set('Authorization', `Bearer ${token}`)

    let response: Response
    try {
      response = await fetch(`${baseUrl}${path}`, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
      })
    } catch {
      throw new ApiError(0, 'unreachable', "We can't reach the box office. Check your connection.")
    }

    // A 401 with a token means the session died. Without one it is a failed
    // login, which the form shows itself.
    if (response.status === 401 && token) onUnauthorized()
    if (response.status === 204) return undefined as T

    const parsed: unknown = await response.json().catch(() => undefined)
    if (!response.ok) throw toApiError(response.status, parsed)
    return parsed as T
  }

  return { request }
}

function toApiError(status: number, parsed: unknown): ApiError {
  const error = (parsed as ErrorBody | undefined)?.error
  if (!error?.code) {
    return new ApiError(status, 'unexpected_response', 'Something went wrong on our side. Try again.')
  }
  return new ApiError(status, error.code, error.message ?? '', error.fields)
}
