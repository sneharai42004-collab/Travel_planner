const STAGES = ['Planner', 'Flight', 'Hotel', 'Weather', 'Budget', 'Itinerary', 'PDF Export']

export default function AgentPipeline({ activeIndex, log }) {
  return (
    <div className="bg-harbor rounded-2xl p-6 text-sand">
      <p className="text-xs uppercase tracking-widest text-amber-300/80 mb-4">Agent pipeline</p>
      <div className="flex flex-wrap gap-y-3">
        {STAGES.map((s, i) => (
          <div key={s} className="flex items-center">
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-sm border
              ${i < activeIndex ? 'bg-amber-400/20 border-amber-300 text-amber-200' :
                i === activeIndex ? 'bg-amber-400 border-amber-400 text-harbor font-semibold' :
                'border-white/15 text-white/40'}`}>
              <span className="font-mono text-xs">{String(i + 1).padStart(2, '0')}</span>
              {s}
            </div>
            {i < STAGES.length - 1 && <span className="mx-2 text-white/20">→</span>}
          </div>
        ))}
      </div>
      {log?.length > 0 && (
        <div className="mt-4 border-t border-white/10 pt-3 space-y-1 font-mono text-xs text-white/60 max-h-32 overflow-y-auto">
          {log.map((l, i) => <div key={i}>{l}</div>)}
        </div>
      )}
    </div>
  )
}
