import { useState, type FormEvent } from 'react'
import type { PersonInput, PersonWithTotals, SitePerson } from '../api'
import { money } from '../format'
import PersonForm from './PersonForm'

interface Props {
  sitePeople: SitePerson[]
  allPeople: PersonWithTotals[]
  onAdd: (personId: number, role: string | null) => Promise<boolean>
  onCreateAndAdd: (data: PersonInput, role: string | null) => Promise<boolean>
  onRemove: (personId: number) => void
}

export default function SitePeople({
  sitePeople,
  allPeople,
  onAdd,
  onCreateAndAdd,
  onRemove,
}: Props) {
  const [personId, setPersonId] = useState('')
  const [role, setRole] = useState('')
  const [creating, setCreating] = useState(false)

  const onSite = new Set(sitePeople.map((sp) => sp.person.id))
  const available = allPeople.filter((p) => !onSite.has(p.id))

  async function handleAdd(e: FormEvent) {
    e.preventDefault()
    if (!personId) return
    if (await onAdd(Number(personId), role || null)) {
      setPersonId('')
      setRole('')
    }
  }

  return (
    <section className="panel">
      <div className="panel-header">
        <h2>People on this site</h2>
        <button className="link accent" onClick={() => setCreating(!creating)}>
          {creating ? 'Cancel' : '+ New person'}
        </button>
      </div>

      {creating ? (
        <PersonForm
          submitLabel="Add to site"
          onSubmit={async (data) => {
            const ok = await onCreateAndAdd(data, role || null)
            if (ok) setCreating(false)
            return ok
          }}
        />
      ) : (
        <form className="assign-form" onSubmit={handleAdd}>
          <select required value={personId} onChange={(e) => setPersonId(e.target.value)}>
            <option value="">
              {available.length
                ? 'Add someone you already have...'
                : 'Everyone is already on this site'}
            </option>
            {available.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} ({p.kind})
              </option>
            ))}
          </select>
          <input
            placeholder="Role on this site (optional)"
            value={role}
            onChange={(e) => setRole(e.target.value)}
          />
          <button type="submit" disabled={!personId}>
            Add
          </button>
        </form>
      )}

      {sitePeople.length === 0 ? (
        <p className="muted">Nobody is assigned to this site yet.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Type</th>
              <th>Role</th>
              <th>Contact</th>
              <th className="num">Paid on this site</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {sitePeople.map(({ person, role, total_paid, entry_count }) => (
              <tr key={person.id}>
                <td>
                  {person.name}
                  {person.company && <div className="muted small">{person.company}</div>}
                </td>
                <td>
                  <span className={`kind kind-${person.kind}`}>{person.kind}</span>
                </td>
                <td>{role ?? <span className="muted">—</span>}</td>
                <td className="small">
                  {[person.phone, person.email].filter(Boolean).join(' · ') || (
                    <span className="muted">—</span>
                  )}
                </td>
                <td className="num">
                  {money(total_paid)}
                  <div className="muted small">
                    {entry_count} {entry_count === 1 ? 'expense' : 'expenses'}
                  </div>
                </td>
                <td className="num">
                  <button className="link" onClick={() => onRemove(person.id)}>
                    Remove
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  )
}
