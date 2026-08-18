import { useState } from 'react'

const PREFERENCE_OPTIONS = ['beaches', 'food', 'museums', 'nightlife', 'culture', 'sightseeing']

export default function TripForm({ onSubmit, loading }) {
  const [form, setForm] = useState({
    origin: 'DEL',
    destination: 'GOI',
    start_date: '',
    end_date: '',
    travelers: 2,
    budget_total: 1200,
    preferences: ['beaches', 'food'],
  })

  const togglePref = (p) => {
    setForm((f) => ({
      ...f,
      preferences: f.preferences.includes(p)
        ? f.preferences.filter((x) => x !== p)
        : [...f.preferences, p],
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    onSubmit(form)
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-sm border border-ink/10 p-6 space-y-5">
      <div className="grid grid-cols-2 gap-4">
        <Field label="From (IATA)">
          <input className="input" value={form.origin}
            onChange={(e) => setForm({ ...form, origin: e.target.value.toUpperCase() })} required />
        </Field>
        <Field label="To (IATA)">
          <input className="input" value={form.destination}
            onChange={(e) => setForm({ ...form, destination: e.target.value.toUpperCase() })} required />
        </Field>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <Field label="Depart">
          <input type="date" className="input" value={form.start_date}
            onChange={(e) => setForm({ ...form, start_date: e.target.value })} required />
        </Field>
        <Field label="Return">
          <input type="date" className="input" value={form.end_date}
            onChange={(e) => setForm({ ...form, end_date: e.target.value })} required />
        </Field>
      </div>

      <div className="grid grid-cols-2 gap-4">
        <Field label="Travelers">
          <input type="number" min={1} className="input" value={form.travelers}
            onChange={(e) => setForm({ ...form, travelers: Number(e.target.value) })} />
        </Field>
        <Field label="Total budget (USD)">
          <input type="number" min={0} className="input" value={form.budget_total}
            onChange={(e) => setForm({ ...form, budget_total: Number(e.target.value) })} />
        </Field>
      </div>

      <div>
        <label className="text-xs uppercase tracking-wide text-ink/50 font-medium">Interests</label>
        <div className="flex flex-wrap gap-2 mt-2">
          {PREFERENCE_OPTIONS.map((p) => (
            <button type="button" key={p} onClick={() => togglePref(p)}
              className={`px-3 py-1.5 rounded-full text-sm border transition
                ${form.preferences.includes(p)
                  ? 'bg-harbor text-white border-harbor'
                  : 'bg-transparent text-ink/70 border-ink/20 hover:border-harbor/50'}`}>
              {p}
            </button>
          ))}
        </div>
      </div>

      <button type="submit" disabled={loading}
        className="w-full bg-clay-accent text-white font-semibold py-3 rounded-xl disabled:opacity-50 transition hover:brightness-105"
        style={{ backgroundColor: '#c98a2e' }}>
        {loading ? 'Coordinating agents…' : 'Plan my trip'}
      </button>
    </form>
  )
}

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="text-xs uppercase tracking-wide text-ink/50 font-medium">{label}</span>
      <div className="mt-1">{children}</div>
    </label>
  )
}
