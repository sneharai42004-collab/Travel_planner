export default function ItineraryView({ plan }) {
  if (!plan) return null
  const { flights, hotels, weather, budget, itinerary, pdf_path } = plan

  return (
    <div className="space-y-6">
      <section className="grid grid-cols-2 gap-4">
        <Card title="Best flight">
          {flights?.[0] ? (
            <p className="text-sm">
              <b>{flights[0].airline} {flights[0].flight_number}</b><br />
              {flights[0].departure_time} → {flights[0].arrival_time}<br />
              <span className="text-clay font-semibold">${flights[0].price}</span> · {flights[0].stops} stop(s)
            </p>
          ) : <Empty />}
        </Card>
        <Card title="Best hotel">
          {hotels?.[0] ? (
            <p className="text-sm">
              <b>{hotels[0].name}</b> {hotels[0].rating && `★ ${hotels[0].rating}`}<br />
              {hotels[0].address}<br />
              <span className="text-clay font-semibold">${hotels[0].total_price}</span> total
            </p>
          ) : <Empty />}
        </Card>
      </section>

      <Card title="Budget breakdown">
        <div className="grid grid-cols-3 gap-3 text-sm">
          <Stat label="Flights" value={budget?.flights} />
          <Stat label="Hotel" value={budget?.hotel} />
          <Stat label="Food (est.)" value={budget?.food_estimate} />
          <Stat label="Activities (est.)" value={budget?.activities_estimate} />
          <Stat label="Buffer" value={budget?.misc_buffer} />
          <Stat label="Total" value={budget?.total_estimate} bold />
        </div>
        <p className={`mt-3 text-sm font-medium ${budget?.within_budget ? 'text-emerald-700' : 'text-red-600'}`}>
          {budget?.within_budget
            ? `Within budget — $${budget.remaining} remaining`
            : `Over budget by $${Math.abs(budget?.remaining ?? 0)}`}
        </p>
      </Card>

      <Card title="Day-by-day itinerary">
        <div className="space-y-4">
          {itinerary?.map((d) => (
            <div key={d.day_number} className="border-l-2 border-harbor/20 pl-4">
              <p className="text-sm font-semibold text-harbor">Day {d.day_number} · {d.date}</p>
              <p className="text-sm text-ink/60 mb-1">{d.summary}</p>
              <ul className="text-sm list-disc list-inside text-ink/80">
                {d.activities.map((a, i) => <li key={i}>{a}</li>)}
              </ul>
              {weather?.find((w) => w.date === d.date) && (
                <p className="text-xs text-ink/40 mt-1">
                  {weather.find((w) => w.date === d.date).condition},
                  {' '}{weather.find((w) => w.date === d.date).temp_low_c}°–{weather.find((w) => w.date === d.date).temp_high_c}°C
                </p>
              )}
            </div>
          ))}
        </div>
      </Card>

      {pdf_path && (
        <a href={`/api/download-pdf?path=${encodeURIComponent(pdf_path)}`}
           className="inline-block bg-harbor text-white px-5 py-2.5 rounded-xl text-sm font-medium hover:brightness-110">
          Download PDF itinerary
        </a>
      )}
    </div>
  )
}

function Card({ title, children }) {
  return (
    <div className="bg-white rounded-2xl border border-ink/10 shadow-sm p-5">
      <p className="text-xs uppercase tracking-widest text-ink/40 mb-3">{title}</p>
      {children}
    </div>
  )
}

function Stat({ label, value, bold }) {
  return (
    <div>
      <p className="text-ink/40 text-xs">{label}</p>
      <p className={bold ? 'font-bold' : ''}>${value ?? 0}</p>
    </div>
  )
}

function Empty() {
  return <p className="text-sm text-ink/40">No data yet</p>
}
