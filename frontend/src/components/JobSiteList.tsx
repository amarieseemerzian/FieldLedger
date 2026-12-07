import { useState, type FormEvent } from 'react'
import type { JobSite, JobSiteInput } from '../api'
import { money } from '../format'

interface Props {
  sites: JobSite[]
  selectedId: number | null
  onSelect: (id: number | null) => void
  peopleOpen: boolean
  onOpenPeople: () => void
  onCreate: (data: JobSiteInput) => Promise<boolean>
}

const emptySite: JobSiteInput = { name: '', client: '', address: '', status: 'active' }

export default function JobSiteList({
  sites,
  selectedId,
  onSelect,
  peopleOpen,
  onOpenPeople,
  onCreate,
}: Props) {
  const [adding, setAdding] = useState(false)
  const [form, setForm] = useState<JobSiteInput>(emptySite)
  const [saving, setSaving] = useState(false)

  const allTotal = sites.reduce((sum, s) => sum + Number(s.total_cost), 0)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true)
    try {
      const ok = await onCreate({
        ...form,
        client: form.client || null,
        address: form.address || null,
      })
      if (ok) {
        setForm(emptySite)
        setAdding(false)
      }
    } finally {
      setSaving(false)
    }
  }

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <h2>Job sites</h2>
        <button className="small-btn" onClick={() => setAdding(!adding)}>
          {adding ? 'Cancel' : '+ New'}
        </button>
      </div>

      {adding && (
        <form className="site-form" onSubmit={handleSubmit}>
          <input
            required
            autoFocus
            placeholder="Site name"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
          <input
            placeholder="Client (optional)"
            value={form.client ?? ''}
            onChange={(e) => setForm({ ...form, client: e.target.value })}
          />
          <input
            placeholder="Address (optional)"
            value={form.address ?? ''}
            onChange={(e) => setForm({ ...form, address: e.target.value })}
          />
          <button type="submit" disabled={saving}>
            {saving ? 'Saving...' : 'Add job site'}
          </button>
        </form>
      )}

      <ul className="site-list">
        <li>
          <button
            className={`site-item ${!peopleOpen && selectedId === null ? 'selected' : ''}`}
            onClick={() => onSelect(null)}
          >
            <span className="site-name">All sites</span>
            <span className="site-total">{money(allTotal)}</span>
          </button>
        </li>
        {sites.map((site) => (
          <li key={site.id}>
            <button
              className={`site-item ${!peopleOpen && selectedId === site.id ? 'selected' : ''}`}
              onClick={() => onSelect(site.id)}
            >
              <span className="site-name">
                {site.name}
                {site.status === 'completed' && <span className="badge done">Done</span>}
              </span>
              <span className="site-total">{money(site.total_cost)}</span>
            </button>
          </li>
        ))}
      </ul>

      {sites.length === 0 && !adding && (
        <p className="muted small">Add your first job site to start tracking expenses.</p>
      )}

      <div className="sidebar-header">
        <h2>Directory</h2>
      </div>
      <button className={`nav-item ${peopleOpen ? 'selected' : ''}`} onClick={onOpenPeople}>
        People
      </button>
    </aside>
  )
}
