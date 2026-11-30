import { useState, type FormEvent } from 'react'
import type { EntryInput, JobSite } from '../api'
import { today } from '../format'

interface Props {
  sites: JobSite[]
  selectedSiteId: number | null
  onCreate: (data: EntryInput) => Promise<boolean>
}

type FormState = Omit<EntryInput, 'job_site_id'> & { job_site_id: string }

const emptyForm = (): FormState => ({
  job_site_id: '',
  title: '',
  amount: '',
  category: '',
  occurred_on: today(),
  notes: '',
})

export default function EntryForm({ sites, selectedSiteId, onCreate }: Props) {
  const [form, setForm] = useState<FormState>(emptyForm)
  const [saving, setSaving] = useState(false)

  // When a specific site is selected, expenses go to that site;
  // on "All sites" the user picks one from the dropdown.
  const siteId = selectedSiteId ?? (form.job_site_id ? Number(form.job_site_id) : null)
  const activeSites = sites.filter((s) => s.status === 'active')

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    if (siteId === null) return
    setSaving(true)
    try {
      const ok = await onCreate({ ...form, job_site_id: siteId, notes: form.notes || null })
      if (ok) setForm({ ...emptyForm(), job_site_id: form.job_site_id, occurred_on: form.occurred_on })
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="entry-form">
      {selectedSiteId === null && (
        <select
          required
          className="site-select"
          value={form.job_site_id}
          onChange={(e) => setForm({ ...form, job_site_id: e.target.value })}
        >
          <option value="">Choose a job site...</option>
          {activeSites.map((s) => (
            <option key={s.id} value={s.id}>
              {s.name}
            </option>
          ))}
        </select>
      )}
      <input
        required
        placeholder="What was it?"
        value={form.title}
        onChange={(e) => setForm({ ...form, title: e.target.value })}
      />
      <input
        required
        type="number"
        step="0.01"
        placeholder="Amount"
        value={form.amount}
        onChange={(e) => setForm({ ...form, amount: e.target.value })}
      />
      <input
        required
        list="categories"
        placeholder="Category"
        value={form.category}
        onChange={(e) => setForm({ ...form, category: e.target.value })}
      />
      <datalist id="categories">
        <option value="Materials" />
        <option value="Labor" />
        <option value="Equipment" />
        <option value="Permits" />
        <option value="Subcontractors" />
        <option value="Fuel" />
      </datalist>
      <input
        required
        type="date"
        value={form.occurred_on}
        onChange={(e) => setForm({ ...form, occurred_on: e.target.value })}
      />
      <input
        className="notes"
        placeholder="Notes (optional)"
        value={form.notes ?? ''}
        onChange={(e) => setForm({ ...form, notes: e.target.value })}
      />
      <button type="submit" disabled={saving}>
        {saving ? 'Saving...' : 'Add expense'}
      </button>
    </form>
  )
}
