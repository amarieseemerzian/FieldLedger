export type JobSiteStatus = 'active' | 'completed'

export interface JobSite {
  id: number
  name: string
  client: string | null
  address: string | null
  status: JobSiteStatus
  created_at: string
  total_cost: string
  entry_count: number
}

export type JobSiteInput = Pick<JobSite, 'name' | 'client' | 'address' | 'status'>

export interface Entry {
  id: number
  job_site_id: number
  person_id: number | null
  title: string
  amount: string
  category: string
  occurred_on: string
  notes: string | null
  created_at: string
}

export type EntryInput = Omit<Entry, 'id' | 'created_at'>

export type PersonKind = 'worker' | 'client' | 'vendor'

export const personKinds: { value: PersonKind; label: string }[] = [
  { value: 'worker', label: 'Worker' },
  { value: 'client', label: 'Client' },
  { value: 'vendor', label: 'Vendor' },
]

export interface Person {
  id: number
  name: string
  kind: PersonKind
  company: string | null
  phone: string | null
  email: string | null
  notes: string | null
  created_at: string
}

export type PersonInput = Omit<Person, 'id' | 'created_at'>

export interface PersonWithTotals extends Person {
  total_paid: string
  entry_count: number
  site_ids: number[]
}

export interface SitePerson {
  person: Person
  role: string | null
  total_paid: string
  entry_count: number
}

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
    let detail = `${res.status} ${res.statusText}`
    try {
      const body = await res.json()
      if (typeof body.detail === 'string') detail = body.detail
    } catch {
      // response had no JSON body; keep the status text
    }
    throw new Error(detail)
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

function query(params: Record<string, string | number | undefined>) {
  const qs = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) qs.set(key, String(value))
  }
  const s = qs.toString()
  return s ? `?${s}` : ''
}

export const api = {
  listJobSites: () => request<JobSite[]>('/job-sites'),
  createJobSite: (data: JobSiteInput) =>
    request<JobSite>('/job-sites', { method: 'POST', body: JSON.stringify(data) }),
  updateJobSite: (id: number, data: JobSiteInput) =>
    request<JobSite>(`/job-sites/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteJobSite: (id: number) => request<void>(`/job-sites/${id}`, { method: 'DELETE' }),

  listEntries: (jobSiteId?: number) =>
    request<Entry[]>(`/entries${query({ job_site_id: jobSiteId })}`),
  summary: (jobSiteId?: number) =>
    request<CategorySummary[]>(`/entries/summary${query({ job_site_id: jobSiteId })}`),
  createEntry: (data: EntryInput) =>
    request<Entry>('/entries', { method: 'POST', body: JSON.stringify(data) }),
  deleteEntry: (id: number) => request<void>(`/entries/${id}`, { method: 'DELETE' }),

  listPeople: () => request<PersonWithTotals[]>('/people'),
  createPerson: (data: PersonInput) =>
    request<Person>('/people', { method: 'POST', body: JSON.stringify(data) }),
  updatePerson: (id: number, data: PersonInput) =>
    request<Person>(`/people/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deletePerson: (id: number) => request<void>(`/people/${id}`, { method: 'DELETE' }),

  listSitePeople: (siteId: number) => request<SitePerson[]>(`/job-sites/${siteId}/people`),
  addSitePerson: (siteId: number, personId: number, role: string | null) =>
    request<void>(`/job-sites/${siteId}/people`, {
      method: 'PUT',
      body: JSON.stringify({ person_id: personId, role }),
    }),
  removeSitePerson: (siteId: number, personId: number) =>
    request<void>(`/job-sites/${siteId}/people/${personId}`, { method: 'DELETE' }),
}
