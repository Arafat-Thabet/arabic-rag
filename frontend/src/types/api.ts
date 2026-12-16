export type Role = 'reader' | 'editor' | 'admin'

export type User = {
  id: number
  email: string
  role: Role
  is_active: boolean
  created_at?: string
  updated_at?: string
}

export type TokenResponse = {
  access: string
  refresh: string
}

export type AskResponse = {
  answer: string
  source: string
  source_file: string
  score: number
  latency_ms: number
  query_id: number
}

export type DocumentItem = {
  id: number
  filename: string
  title: string
  uploaded_by: string | null
  chunk_count: number
  created_at: string
  updated_at: string
}

export type Paginated<T> = {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export type UserPayload = {
  email: string
  password?: string
  role: Role
  is_active: boolean
}
