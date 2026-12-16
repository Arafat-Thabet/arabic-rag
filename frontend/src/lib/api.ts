import type { AskResponse, DocumentItem, Paginated, TokenResponse, User, UserPayload } from '../types/api'

const REFRESH_KEY = 'sanad_refresh_token'
let accessToken: string | null = null
let refreshPromise: Promise<string> | null = null

export class ApiError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = (await response.json()) as {
      detail?: string | string[]
      file?: string | string[]
      files?: string | string[]
      non_field_errors?: string[]
    }
    const detail = body.detail ?? body.file ?? body.files ?? body.non_field_errors
    if (Array.isArray(detail)) return detail.join(' ')
    if (detail) return detail
  } catch {
    // Use the HTTP status fallback when the response has no JSON body.
  }
  if (response.status === 401) return 'انتهت الجلسة أو بيانات الدخول غير صحيحة.'
  if (response.status === 403) return 'ليست لديك صلاحية لتنفيذ هذا الإجراء.'
  return `تعذر إكمال الطلب (${response.status}).`
}

function saveTokens(tokens: TokenResponse): string {
  accessToken = tokens.access
  sessionStorage.setItem(REFRESH_KEY, tokens.refresh)
  return tokens.access
}

export function clearTokens(): void {
  accessToken = null
  sessionStorage.removeItem(REFRESH_KEY)
}

export function refreshAccessToken(): Promise<string> {
  const refresh = sessionStorage.getItem(REFRESH_KEY)
  if (!refresh) return Promise.reject(new ApiError(401, 'لا توجد جلسة محفوظة.'))
  if (refreshPromise) return refreshPromise

  refreshPromise = fetch('/api/auth/refresh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  })
    .then(async (response) => {
      if (!response.ok) throw new ApiError(response.status, await errorMessage(response))
      return saveTokens((await response.json()) as TokenResponse)
    })
    .finally(() => {
      refreshPromise = null
    })
  return refreshPromise
}

async function request<T>(path: string, options: RequestInit = {}, retry = true): Promise<T> {
  const headers = new Headers(options.headers)
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`)
  if (options.body && !(options.body instanceof FormData)) headers.set('Content-Type', 'application/json')

  const response = await fetch(path, { ...options, headers })
  if (response.status === 401 && retry) {
    try {
      await refreshAccessToken()
    } catch (error) {
      clearTokens()
      window.dispatchEvent(new Event('sanad:unauthorized'))
      throw error
    }
    return request<T>(path, options, false)
  }
  if (!response.ok) throw new ApiError(response.status, await errorMessage(response))
  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export async function login(email: string, password: string): Promise<User> {
  const response = await fetch('/api/auth/token/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  })
  if (!response.ok) throw new ApiError(response.status, await errorMessage(response))
  saveTokens((await response.json()) as TokenResponse)
  return request<User>('/api/auth/me/')
}

export const restoreSession = async (): Promise<User> => {
  await refreshAccessToken()
  return request<User>('/api/auth/me/')
}

export const askQuestion = (question: string) =>
  request<AskResponse>('/api/ask/', {
    method: 'POST',
    body: JSON.stringify({ question }),
  })

export const listDocuments = () => request<Paginated<DocumentItem>>('/api/documents/')

export const uploadDocument = (file: File, title: string) => {
  const body = new FormData()
  body.append('file', file)
  if (title.trim()) body.append('title', title.trim())
  return request<DocumentItem>('/api/documents/', { method: 'POST', body })
}

export const deleteDocument = (id: number) =>
  request<void>(`/api/documents/${id}/`, { method: 'DELETE' })

export const reindexDocuments = () =>
  request<{ files: number; indexed: number; skipped: number; chunks: number }>(
    '/api/documents/reindex/',
    { method: 'POST', body: JSON.stringify({}) },
  )

export const listUsers = () => request<Paginated<User>>('/api/users/')

export const createUser = (payload: UserPayload) =>
  request<User>('/api/users/', { method: 'POST', body: JSON.stringify(payload) })

export const updateUser = (id: number, payload: Partial<UserPayload>) =>
  request<User>(`/api/users/${id}/`, { method: 'PATCH', body: JSON.stringify(payload) })
