import { useState } from 'react'
import TripForm from './components/TripForm.jsx'
import AgentPipeline from './components/AgentPipeline.jsx'
import ItineraryView from './components/ItineraryView.jsx'

const API_BASE = import.meta.env.VITE_API_BASE || ''

export default function App() {
  const [plan, setPlan] = useState(null)
  const [loading, setLoading] = useState(false)
  const [activeStage, setActiveStage] = useState(-1)
  const [error, setError] = useState(null)

  const handleSubmit = async (form) => {
    setLoading(true)
    setError(null)
    setPlan(null)
    setActiveStage(0)

    // simple visual progression while the real request runs server-side
    const interval = setInterval(() => {
      setActiveStage((s) => (s < 6 ? s + 1 : s))
    }, 500)

    try {
      const resp = await fetch(`${API_BASE}/api/plan-trip`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      })
      if (!resp.ok) throw new Error(`Request failed: ${resp.status}`)
      const data = await resp.json()
      setPlan(data)
      setActiveStage(7)
    } catch (err) {
      setError(err.message)
    } finally {
      clearInterval(interval)
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen">
      <header className="bg-harbor text-sand">
        <div className="max-w-5xl mx-auto px-6 py-10">
          <p className="text-xs uppercase tracking-[0.2em] text-amber-300/80">Multi-agent orchestration</p>
          <h1 className="font-display text-4xl mt-2">Voyage</h1>
          <p className="text-white/60 mt-2 max-w-xl">
            Seven specialized agents — planning, flights, hotels, weather, budget,
            itinerary and PDF export — coordinate through LangGraph to build your trip.
          </p>
        </div>
      </header>

      <main className="max-w-5xl mx-auto px-6 -mt-6 pb-16 space-y-6">
        <TripForm onSubmit={handleSubmit} loading={loading} />

        {(loading || plan) && <AgentPipeline activeIndex={activeStage} log={plan?.agent_log} />}

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 rounded-xl p-4 text-sm">
            {error}
          </div>
        )}

        <ItineraryView plan={plan} />
      </main>
    </div>
  )
}
