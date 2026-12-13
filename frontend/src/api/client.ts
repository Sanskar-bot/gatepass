export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    readonly fields: Record<string, string> = {},
  ) {
    super(message)
  }
}

type ClientOptions = {
  baseUrl: string
  getToken: () => string | null
  onUnauthorized: () => void
}

export function createApiClient(_options: ClientOptions) {
  async function request<T>(_method: string, _path: string, _body?: unknown): Promise<T> {
    return undefined as T
  }
  return { request }
}
