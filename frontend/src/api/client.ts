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

export function createApiClient({ baseUrl, getToken, onUnauthorized }: ClientOptions) {
  async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const headers = new Headers()
    if (body !== undefined) headers.set('Content-Type', 'application/json')
    const token = getToken()
    if (token) headers.set('Authorization', `Bearer ${token}`)
    const response = await fetch(`${baseUrl}${path}`, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
    })
    // A 401 with a token means the session died. Without one it is a failed
    // login, which the form shows itself.
    if (response.status === 401 && token) onUnauthorized()
    if (!response.ok) {
      const { error } = (await response.json()) as ErrorBody
      throw new ApiError(response.status, error?.code ?? 'unknown', error?.message ?? '', error?.fields)
    }
    return (await response.json()) as T
  }
  return { request }
}
