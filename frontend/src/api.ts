export interface Entry {
  id: number
  title: string
  amount: string
  category: string
  occurred_on: string
  notes: string | null
  created_at: string
}

export type EntryInput = Omit<Entry, 'id' | 'created_at'>

export interface CategorySummary {
  category: string
  total: string
  count: number
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

export const api = {
  listEntries: () => request<Entry[]>('/entries'),
  summary: () => request<CategorySummary[]>('/entries/summary'),
  createEntry: (data: EntryInput) =>
    request<Entry>('/entries', { method: 'POST', body: JSON.stringify(data) }),
  deleteEntry: (id: number) =>
    request<void>(`/entries/${id}`, { method: 'DELETE' }),
}
