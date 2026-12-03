import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { STATUS_LABELS, TYPE_LABELS } from '../labels'

// Barre disegnate con CSS: nessuna libreria di grafici
function Bars({ items }) {
  const max = Math.max(1, ...items.map((i) => i.value))
  return (
    <ul className="bars">
      {items.map((i) => (
        <li key={i.label}>
          <span className="bar-label">{i.label}</span>
          <span className="bar-track">
            <span className="bar-fill" style={{ width: `${(i.value / max) * 100}%` }} />
          </span>
          <span className="bar-value">{i.value}</span>
        </li>
      ))}
    </ul>
  )
}

export default function Stats() {
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.stats().then(setData).catch((e) => setError(e.message))
  }, [])

  if (error) return <p className="error">{error}</p>
  if (!data) return <p>Caricamento…</p>
  if (data.total === 0) {
    return <p>Nessun dato. <Link to="/search">Aggiungi qualcosa alla libreria</Link>.</p>
  }

  return (
    <section>
      <h2>Statistiche</h2>
      <p>Elementi in libreria: <strong>{data.total}</strong></p>

      <h3>Per tipo e stato</h3>
      <table className="stats-table">
        <thead>
          <tr>
            <th></th>
            {Object.values(STATUS_LABELS).map((l) => <th key={l}>{l}</th>)}
          </tr>
        </thead>
        <tbody>
          {Object.entries(data.by_type).map(([type, statuses]) => (
            <tr key={type}>
              <th>{TYPE_LABELS[type]}</th>
              {Object.keys(STATUS_LABELS).map((s) => <td key={s}>{statuses[s]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>

      <h3>Voto medio</h3>
      {Object.keys(data.avg_rating).length === 0 ? (
        <p className="muted">Nessun elemento votato.</p>
      ) : (
        <ul>
          {Object.entries(data.avg_rating).map(([type, v]) => (
            <li key={type}>{TYPE_LABELS[type]}: {v.avg} su 10 ({v.rated} votati)</li>
          ))}
        </ul>
      )}

      <h3>Distribuzione dei voti</h3>
      <Bars items={data.rating_distribution.map((r) => ({ label: String(r.rating), value: r.count }))} />

      <h3>Aggiunti per mese</h3>
      <Bars items={data.added_by_month.map((m) => ({ label: m.month, value: m.count }))} />

      {data.top_creators.length > 0 && (
        <>
          <h3>Più presenti</h3>
          <Bars items={data.top_creators.map((c) => ({ label: c.creator, value: c.count }))} />
        </>
      )}
    </section>
  )
}