import { useEffect, useState, type FormEvent } from 'react'
import { api, type CategorySummary, type Entry, type EntryInput } from './api'

const money = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })

function today() {
  const d = new Date()
  const pad = (n: number) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

const emptyForm = (): EntryInput => ({
  title: '',
  amount: '',
  category: '',
  occurred_on: today(),
  notes: '',
})

export default function App() {
  const [entries, setEntries] = useState<Entry[]>([])
  const [summary, setSummary] = useState<CategorySummary[]>([])
  const [form, setForm] = useState<EntryInput>(emptyForm)
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)

  async function refresh() {
    try {
      const [e, s] = await Promise.all([api.listEntries(), api.summary()])
      setEntries(e)
      setSummary(s)
      setError(null)
    } catch (err) {
      setError(`Could not reach the API (${(err as Error).message}). Is the backend running?`)
    }
  }

  useEffect(() => {
    refresh()
  }, [])

  async function handleSubmit(e: FormEvent) {
    e.preventDefault()
    setSaving(true)
    try {
      await api.createEntry({ ...form, notes: form.notes || null })
      setForm({ ...emptyForm(), occurred_on: form.occurred_on })
      await refresh()
    } catch (err) {
      setError(`Could not save entry: ${(err as Error).message}`)
    } finally {
      setSaving(false)
    }
  }

  async function handleDelete(id: number) {
    try {
      await api.deleteEntry(id)
      await refresh()
    } catch (err) {
      setError(`Could not delete entry: ${(err as Error).message}`)
    }
  }

  const grandTotal = summary.reduce((sum, s) => sum + Number(s.total), 0)

  return (
    <main className="container">
      <header>
        <h1>FieldLedger</h1>
        <p className="muted">Track every expense in one place.</p>
      </header>

      {error && <div className="error">{error}</div>}

      <section className="cards">
        <div className="card total">
          <span className="label">Total</span>
          <span className="value">{money.format(grandTotal)}</span>
        </div>
        {summary.map((s) => (
          <div className="card" key={s.category}>
            <span className="label">{s.category}</span>
            <span className="value">{money.format(Number(s.total))}</span>
            <span className="muted">
              {s.count} {s.count === 1 ? 'entry' : 'entries'}
            </span>
          </div>
        ))}
      </section>

      <section className="panel">
        <h2>New entry</h2>
        <form onSubmit={handleSubmit} className="entry-form">
          <input
            required
            placeholder="Title"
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
            placeholder="Category"
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
          />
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
            {saving ? 'Saving...' : 'Add entry'}
          </button>
        </form>
      </section>

      <section className="panel">
        <h2>Entries</h2>
        {entries.length === 0 ? (
          <p className="muted">No entries yet. Add your first one above.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Title</th>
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
                  <td>
                    <span className="tag">{e.category}</span>
                  </td>
                  <td className="num">{money.format(Number(e.amount))}</td>
                  <td className="num">
                    <button className="link" onClick={() => handleDelete(e.id)}>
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
  )
}
