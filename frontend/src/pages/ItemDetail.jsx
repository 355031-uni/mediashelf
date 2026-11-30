import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api/client'
import { STATUS_LABELS, TYPE_LABELS } from '../labels'

export default function ItemDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [entry, setEntry] = useState(null)
  const [error, setError] = useState('')
  const [newComment, setNewComment] = useState('')
  const [editingId, setEditingId] = useState(null)
  const [editText, setEditText] = useState('')

  const load = useCallback(
    () => api.getEntry(id).then(setEntry).catch((e) => setError(e.message)),
    [id]
  )
  useEffect(() => {
    load()
  }, [load])

  // Esegue un'azione sul server, poi ricarica i dati aggiornati
  async function run(action) {
    try {
      await action()
      setError('')
      await load()
    } catch (e) {
      setError(e.message)
    }
  }

  async function removeEntry() {
    if (!window.confirm('Eliminare questo elemento e i suoi commenti?')) return
    try {
      await api.deleteEntry(id)
      navigate('/')
    } catch (e) {
      setError(e.message)
    }
  }

  if (!entry) return error ? <p className="error">{error}</p> : <p>Caricamento…</p>
  const { media } = entry

  return (
    <section>
      <Link to="/">← Torna alla libreria</Link>
      {error && <p className="error">{error}</p>}

      <div className="detail">
        {media.cover_url && <img src={media.cover_url} alt="" />}
        <div>
          <h2>{media.title}</h2>
          <p className="muted">
            {TYPE_LABELS[media.type]}
            {media.creator && ` · ${media.creator}`}
            {media.year && ` · ${media.year}`}
          </p>
          {media.description && <p>{media.description}</p>}

          <label>
            Stato{' '}
            <select
              value={entry.status}
              onChange={(e) => run(() => api.updateEntry(id, { status: e.target.value }))}
            >
              {Object.entries(STATUS_LABELS).map(([v, l]) => (
                <option key={v} value={v}>{l}</option>
              ))}
            </select>
          </label>{' '}
          <label>
            Voto{' '}
            <select
              value={entry.rating ?? ''}
              onChange={(e) =>
                run(() =>
                  api.updateEntry(id, {
                    rating: e.target.value === '' ? null : Number(e.target.value),
                  })
                )
              }
            >
              <option value="">—</option>
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((n) => (
                <option key={n} value={n}>{n}</option>
              ))}
            </select>
          </label>
          <p>
            <button className="danger" onClick={removeEntry}>Elimina elemento</button>
          </p>
        </div>
      </div>

      <h3>Commenti ({entry.comments.length})</h3>
      <form
        className="row"
        onSubmit={(e) => {
          e.preventDefault()
          run(async () => {
            await api.addComment(id, newComment)
            setNewComment('')
          })
        }}
      >
        <textarea
          rows={2}
          placeholder="Scrivi un commento…"
          value={newComment}
          onChange={(e) => setNewComment(e.target.value)}
        />
        <button type="submit" disabled={!newComment.trim()}>Pubblica</button>
      </form>

      <ul className="comments">
        {entry.comments.map((c) => (
          <li key={c.id}>
            {editingId === c.id ? (
              <>
                <textarea rows={2} value={editText} onChange={(e) => setEditText(e.target.value)} />
                <button
                  disabled={!editText.trim()}
                  onClick={() =>
                    run(async () => {
                      await api.updateComment(c.id, editText)
                      setEditingId(null)
                    })
                  }
                >
                  Salva
                </button>
                <button onClick={() => setEditingId(null)}>Annulla</button>
              </>
            ) : (
              <>
                <p>{c.text}</p>
                <p className="muted">
                  {new Date(c.created_at).toLocaleString('it-IT')}
                  {c.updated_at !== c.created_at && ' (modificato)'}
                </p>
                <button onClick={() => { setEditingId(c.id); setEditText(c.text) }}>Modifica</button>
                <button className="danger" onClick={() => run(() => api.deleteComment(c.id))}>
                  Elimina
                </button>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}