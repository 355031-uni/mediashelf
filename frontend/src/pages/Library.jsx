import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { STATUS_LABELS, TYPE_LABELS } from '../labels'

export default function Library() {
  const [filters, setFilters] = useState({ type: '', status: '', tag: '', q: '' })
  const [page, setPage] = useState(1)
  const [data, setData] = useState(null)
  const [tags, setTags] = useState([])
  const [error, setError] = useState('')

  // Elenco dei tag dell'utente, per il menu dei filtri
  useEffect(() => {
    api.getTags().then(setTags).catch(() => {})
  }, [])

  useEffect(() => {
    let cancelled = false
    api
      .listEntries({ ...filters, page, per_page: 12 })
      .then((d) => {
        if (!cancelled) {
          setData(d)
          setError('')
        }
      })
      .catch((e) => !cancelled && setError(e.message))
    return () => {
      cancelled = true
    }
  }, [filters, page])

  function updateFilter(name, value) {
    setFilters((f) => ({ ...f, [name]: value }))
    setPage(1)
  }

  return (
    <section>
      <div className="filters">
        <input
          placeholder="Cerca per titolo…"
          value={filters.q}
          onChange={(e) => updateFilter('q', e.target.value)}
        />
        <select value={filters.type} onChange={(e) => updateFilter('type', e.target.value)}>
          <option value="">Tutti i tipi</option>
          {Object.entries(TYPE_LABELS).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
        <select value={filters.status} onChange={(e) => updateFilter('status', e.target.value)}>
          <option value="">Tutti gli stati</option>
          {Object.entries(STATUS_LABELS).map(([v, l]) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
        <select value={filters.tag} onChange={(e) => updateFilter('tag', e.target.value)}>
          <option value="">Tutti i tag</option>
          {tags.map((t) => (
            <option key={t.id} value={t.name}>{t.name} ({t.count})</option>
          ))}
        </select>
      </div>

      {error && <p className="error">{error}</p>}
      {!data && !error && <p>Caricamento…</p>}
      {data && data.items.length === 0 && (
        <p>Nessun elemento. <Link to="/search">Cercane uno</Link> o <Link to="/add">aggiungilo a mano</Link>.</p>
      )}

      <div className="grid">
        {data?.items.map((e) => (
          <Link key={e.id} to={`/library/${e.id}`} className="card">
            {e.media.cover_url && (
              <img
                src={e.media.cover_url}
                alt=""
                referrerPolicy="no-referrer"
                onError={(ev) => (ev.currentTarget.style.display = 'none')}
              />
            )}
            <h3>{e.media.title}</h3>
            <p className="muted">
              {TYPE_LABELS[e.media.type]}
              {e.media.creator && ` · ${e.media.creator}`}
              {e.media.year && ` · ${e.media.year}`}
            </p>
            <p>
              <span className="badge">{STATUS_LABELS[e.status]}</span>
              {e.rating && ` ★ ${e.rating}/10`}
              {e.comments_count > 0 && ` · 💬 ${e.comments_count}`}
            </p>
            {e.tags.length > 0 && (
              <p className="muted">{e.tags.map((t) => `#${t}`).join(' ')}</p>
            )}
          </Link>
        ))}
      </div>

      {data && data.pages > 1 && (
        <div className="pager">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)}>← Precedente</button>
          <span>Pagina {data.page} di {data.pages}</span>
          <button disabled={page >= data.pages} onClick={() => setPage(page + 1)}>Successiva →</button>
        </div>
      )}
    </section>
  )
}