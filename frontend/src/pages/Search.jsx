import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import { TYPE_LABELS } from '../labels'

const SEARCHABLE = ['movie', 'book', 'album']

export default function Search() {
  const navigate = useNavigate()
  const [type, setType] = useState('movie')
  const [q, setQ] = useState('')
  const [results, setResults] = useState(null)
  const [cached, setCached] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [addingId, setAddingId] = useState(null)

  async function submit(e) {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const d = await api.search(type, q.trim())
      setResults(d.results)
      setCached(d.cached)
    } catch (err) {
      setError(err.message)
      setResults(null)
    } finally {
      setLoading(false)
    }
  }

  async function add(r) {
    setAddingId(r.external_id)
    setError('')
    try {
      const created = await api.createEntry({ type: r.type, external_id: r.external_id })
      navigate(`/library/${created.id}`)
    } catch (err) {
      setError(err.message)
      setAddingId(null)
    }
  }

  return (
    <section>
      <h2>Cerca</h2>
      <form className="filters" onSubmit={submit}>
        <select value={type} onChange={(e) => setType(e.target.value)}>
          {SEARCHABLE.map((t) => (
            <option key={t} value={t}>{TYPE_LABELS[t]}</option>
          ))}
        </select>
        <input
          placeholder="Titolo da cercare…"
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <button type="submit" disabled={loading || q.trim().length < 2}>
          {loading ? 'Cerco…' : 'Cerca'}
        </button>
      </form>

      {error && <p className="error">{error}</p>}
      {cached && (
        <p className="muted">Servizio esterno non disponibile: risultati dalla cache locale.</p>
      )}
      {results && results.length === 0 && <p>Nessun risultato.</p>}

      <ul className="results">
        {results?.map((r) => (
          <li key={r.external_id}>
            {r.cover_url ? <img src={r.cover_url} alt="" referrerPolicy="no-referrer"
            onError={(ev) => (ev.currentTarget.style.visibility = 'hidden')} /> : <div className="nocover" />}
            <div>
              <h3>{r.title}{r.year && ` (${r.year})`}</h3>
              {r.creator && <p className="muted">{r.creator}</p>}
              {r.description && (
                <p className="muted">
                  {r.description.length > 180 ? `${r.description.slice(0, 180)}…` : r.description}
                </p>
              )}
              <button disabled={addingId === r.external_id} onClick={() => add(r)}>
                {addingId === r.external_id ? 'Aggiungo…' : 'Aggiungi alla libreria'}
              </button>
            </div>
          </li>
        ))}
      </ul>
      <p className="muted">Non lo trovi? <a href="/add">Inseriscilo a mano</a>.</p>
    </section>
  )
}