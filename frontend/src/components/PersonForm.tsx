import { useState, type FormEvent } from 'react'
import { personKinds, type PersonInput, type PersonKind } from '../api'

interface Props {
  defaultKind?: PersonKind
  submitLabel: string
  // Returns true when the person was saved, so the form can clear itself.
  onSubmit: (data: PersonInput) => Promise<boolean>
}

const empty = (kind: PersonKind): PersonInput => ({
  name: '',
  kind,
  company: '',
  phone: '',
  email: '',
  notes: '',
})

export default function PersonForm({ defaultKind = 'worker', submitLabel, onSubmit }: Props) {
  const [form, setForm] = useState<PersonInput>(() => empty(defaultKind))
  const [saving, setSaving] = useState(false)

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true)
    try {
      const ok = await onSubmit({
        ...form,
        company: form.company || null,
        phone: form.phone || null,
        email: form.email || null,
        notes: form.notes || null,
      })
      if (ok) setForm(empty(form.kind))
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="person-form">
      <input
        required
        placeholder="Name"
        value={form.name}
        onChange={(e) => setForm({ ...form, name: e.target.value })}
      />
      <select
        value={form.kind}
        onChange={(e) => setForm({ ...form, kind: e.target.value as PersonKind })}
      >
        {personKinds.map((k) => (
          <option key={k.value} value={k.value}>
            {k.label}
          </option>
        ))}
      </select>
      <input
        placeholder="Company"
        value={form.company ?? ''}
        onChange={(e) => setForm({ ...form, company: e.target.value })}
      />
      <input
        placeholder="Phone"
        value={form.phone ?? ''}
        onChange={(e) => setForm({ ...form, phone: e.target.value })}
      />
      <input
        type="email"
        placeholder="Email"
        value={form.email ?? ''}
        onChange={(e) => setForm({ ...form, email: e.target.value })}
      />
      <button type="submit" disabled={saving}>
        {saving ? 'Saving...' : submitLabel}
      </button>
    </form>
  )
}
