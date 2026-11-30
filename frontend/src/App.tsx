import { useCallback, useEffect, useState } from 'react'
import {
  api,
  type CategorySummary,
  type Entry,
  type EntryInput,
  type JobSite,
  type JobSiteInput,
} from './api'
import EntryForm from './components/EntryForm'
import JobSiteList from './components/JobSiteList'
import { money } from './format'

export default function App() {
  const [sites, setSites] = useState<JobSite[]>([])
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [entries, setEntries] = useState<Entry[]>([])
  const [summary, setSummary] = useState<CategorySummary[]>([])
  const [error, setError] = useState<string | null>(null)

  const selectedSite = sites.find((s) => s.id === selectedId) ?? null
  const siteName = (id: number) => sites.find((s) => s.id === id)?.name ?? `#${id}`

  const refresh = useCallback(async () => {
    try {
      const siteFilter = selectedId ?? undefined
      const [s, e, sum] = await Promise.all([
        api.listJobSites(),
        api.listEntries(siteFilter),
        api.summary(siteFilter),
      ])
      setSites(s)
      setEntries(e)
      setSummary(sum)
      setError(null)
    } catch (err) {
      setError(`Could not reach the API (${(err as Error).message}). Is the backend running?`)
    }
  }, [selectedId])

  useEffect(() => {
    // Loads data from the API; state is only set after the requests resolve.
    // oxlint-disable-next-line react/set-state-in-effect
    refresh()
  }, [refresh])

  // Wraps an action so failures show in the error banner and data reloads on success.
  // Returns true if the action succeeded.
  async function run(action: () => Promise<unknown>, failMessage: string) {
    try {
      await action()
    } catch (err) {
      setError(`${failMessage}: ${(err as Error).message}`)
      return false
    }
    await refresh()
    return true
  }

  function createSite(data: JobSiteInput) {
    return run(async () => {
      const site = await api.createJobSite(data)
      setSelectedId(site.id)
    }, 'Could not add job site')
  }

  async function toggleSiteStatus(site: JobSite) {
    const { name, client, address } = site
    const status = site.status === 'active' ? 'completed' : 'active'
    await run(
      () => api.updateJobSite(site.id, { name, client, address, status }),
      'Could not update job site',
    )
  }

  async function deleteSite(site: JobSite) {
    if (!confirm(`Delete job site "${site.name}"?`)) return
    await run(async () => {
      await api.deleteJobSite(site.id)
      setSelectedId(null)
    }, 'Could not delete job site')
  }

  const createEntry = (data: EntryInput) =>
    run(() => api.createEntry(data), 'Could not save expense')

  const deleteEntry = (id: number) =>
    run(() => api.deleteEntry(id), 'Could not delete expense')

  const total = summary.reduce((sum, s) => sum + Number(s.total), 0)

  return (
    <div className="layout">
      <JobSiteList
        sites={sites}
        selectedId={selectedId}
        onSelect={setSelectedId}
        onCreate={createSite}
      />

      <main className="content">
        <header className="page-header">
          <div>
            <p className="eyebrow">FieldLedger</p>
            <h1>{selectedSite ? selectedSite.name : 'All job sites'}</h1>
            {selectedSite && (
              <p className="muted">
                {[selectedSite.client, selectedSite.address].filter(Boolean).join(' · ') ||
                  'No client or address yet'}
              </p>
            )}
          </div>
          {selectedSite && (
            <div className="header-actions">
              <button className="secondary" onClick={() => toggleSiteStatus(selectedSite)}>
                {selectedSite.status === 'active' ? 'Mark completed' : 'Reopen site'}
              </button>
              {selectedSite.entry_count === 0 && (
                <button className="danger" onClick={() => deleteSite(selectedSite)}>
                  Delete site
                </button>
              )}
            </div>
          )}
        </header>

        {error && (
          <div className="error">
            {error}
            <button className="link" onClick={() => setError(null)}>
              Dismiss
            </button>
          </div>
        )}

        <section className="cards">
          <div className="card total">
            <span className="label">Total cost</span>
            <span className="value">{money(total)}</span>
          </div>
          {summary.map((s) => (
            <div className="card" key={s.category}>
              <span className="label">{s.category}</span>
              <span className="value">{money(s.total)}</span>
              <span className="muted">
                {s.count} {s.count === 1 ? 'expense' : 'expenses'}
              </span>
            </div>
          ))}
        </section>

        {selectedSite?.status !== 'completed' && (
          <section className="panel">
            <h2>Log an expense</h2>
            {sites.some((s) => s.status === 'active') ? (
              <EntryForm sites={sites} selectedSiteId={selectedId} onCreate={createEntry} />
            ) : (
              <p className="muted">Add an active job site first, using "+ New" on the left.</p>
            )}
          </section>
        )}

        <section className="panel">
          <h2>Expenses</h2>
          {entries.length === 0 ? (
            <p className="muted">No expenses yet.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Item</th>
                  {selectedId === null && <th>Job site</th>}
                  <th>Category</th>
                  <th className="num">Amount</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {entries.map((e) => (
                  <tr key={e.id}>
                    <td>{e.occurred_on}</td>
                    <td>
                      {e.title}
                      {e.notes && <div className="muted small">{e.notes}</div>}
                    </td>
                    {selectedId === null && <td>{siteName(e.job_site_id)}</td>}
                    <td>
                      <span className="tag">{e.category}</span>
                    </td>
                    <td className="num">{money(e.amount)}</td>
                    <td className="num">
                      <button className="link" onClick={() => deleteEntry(e.id)}>
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </section>
      </main>
    </div>
  )
}
