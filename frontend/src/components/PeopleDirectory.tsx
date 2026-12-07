import { useState } from 'react'
import {
  personKinds,
  type JobSite,
  type PersonInput,
  type PersonKind,
  type PersonWithTotals,
} from '../api'
import { money } from '../format'
import PersonForm from './PersonForm'

interface Props {
  people: PersonWithTotals[]
  sites: JobSite[]
  onCreate: (data: PersonInput) => Promise<boolean>
  onDelete: (person: PersonWithTotals) => void
  onOpenSite: (siteId: number) => void
}

export default function PeopleDirectory({ people, sites, onCreate, onDelete, onOpenSite }: Props) {
  const [kind, setKind] = useState<PersonKind | 'all'>('all')
  const siteName = (id: number) => sites.find((s) => s.id === id)?.name ?? `#${id}`
  const shown = kind === 'all' ? people : people.filter((p) => p.kind === kind)

  return (
    <>
      <section className="panel">
        <h2>Add a person</h2>
        <PersonForm submitLabel="Add person" onSubmit={onCreate} />
      </section>

      <section className="panel">
        <div className="panel-header">
          <h2>Everyone</h2>
          <div className="filters">
            {[{ value: 'all' as const, label: 'All' }, ...personKinds].map((k) => (
              <button
                key={k.value}
                className={`chip ${kind === k.value ? 'selected' : ''}`}
                onClick={() => setKind(k.value)}
              >
                {k.label}
              </button>
            ))}
          </div>
        </div>

        {shown.length === 0 ? (
          <p className="muted">No people yet.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Type</th>
                <th>Contact</th>
                <th>Job sites</th>
                <th className="num">Total paid</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {shown.map((p) => (
                <tr key={p.id}>
                  <td>
                    {p.name}
                    {p.company && <div className="muted small">{p.company}</div>}
                  </td>
                  <td>
                    <span className={`kind kind-${p.kind}`}>{p.kind}</span>
                  </td>
                  <td className="small">
                    {[p.phone, p.email].filter(Boolean).join(' · ') || (
                      <span className="muted">—</span>
                    )}
                  </td>
                  <td>
                    {p.site_ids.length === 0 ? (
                      <span className="muted">None</span>
                    ) : (
                      p.site_ids.map((id) => (
                        <button key={id} className="tag tag-link" onClick={() => onOpenSite(id)}>
                          {siteName(id)}
                        </button>
                      ))
                    )}
                  </td>
                  <td className="num">
                    {money(p.total_paid)}
                    <div className="muted small">
                      {p.entry_count} {p.entry_count === 1 ? 'expense' : 'expenses'}
                    </div>
                  </td>
                  <td className="num">
                    {p.entry_count === 0 && (
                      <button className="link" onClick={() => onDelete(p)}>
                        Delete
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  )
}
