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
  const [tagInput, setTagInput] = useState('')
  const [editingMedia, setEditingMedia] = useState(false)
  const [form, setForm] = useState({})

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

  function startEditMedia() {
    const m = entry.media
    setForm({
      title: m.title,
      creator: m.creator ?? '',
      year: m.year ?? '',
      cover_url: m.cover_url ?? '',
      description: m.description ?? '',
    })
    setEditingMedia(true)
  }

  const setField = (name) => (e) => setForm((f) => ({ ...f, [name]: e.target.value }))

  function saveMedia(e) {
    e.preventDefault()
    run(async () => {
      await api.updateEntry(id, {
        title: form.title,
        creator: form.creator || null,
        year: form.year === '' ? null : Number(form.year),
        cover_url: form.cover_url || null,
        description: form.description || null,
      })
      setEditingMedia(false)
    })
  }

  function addTag(e) {
    e.preventDefault()
    const name = tagInput.trim()
    if (!name) return
    run(async () => {
      await api.setEntryTags(id, [...entry.tags, name])
      setTagInput('')
    })
  }

  if (!entry) return error ? <p className="error">{error}</p> : <p>Caricamento…</p>
  const { media } = entry
  const isManual = media.external_source === 'manual'

  return (
    <section>
      <Link to="/">← Torna alla libreria</Link>
      {error && <p className="error">{error}</p>}

      <div className="detail">
        {media.cover_url && (
          <img
            src={media.cover_url}
            alt=""
            referrerPolicy="no-referrer"
            onError={(ev) => (ev.currentTarget.style.display = 'none')}
          />
        )}
        <div>
          {editingMedia ? (
            <form className="form" onSubmit={saveMedia}>
              <label>Titolo *
                <input value={form.title} onChange={setField('title')} required />
              </label>
              <label>Autore / regista / artista
                <input value={form.creator} onChange={setField('creator')} />
              </label>
              <label>Anno
                <input type="number" value={form.year} onChange={setField('year')} />
              </label>
              <label>URL copertina
                <input value={form.cover_url} onChange={setField('cover_url')} />
              </label>
              <label>Descrizione
                <textarea rows={3} value={form.description} onChange={setField('description')} />
              </label>
              <div className="row">
                <button type="submit">Salva</button>
                <button type="button" onClick={() => setEditingMedia(false)}>Annulla</button>
              </div>
            </form>
          ) : (
            <>
              <h2>{media.title}</h2>
              <p className="muted">
                {TYPE_LABELS[media.type]}
                {media.creator && ` · ${media.creator}`}
                {media.year && ` · ${media.year}`}
              </p>
              {media.description && <p>{media.description}</p>}
            </>
          )}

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

          <div className="tags">
            {entry.tags.map((t) => (
              <span key={t} className="chip">
                {t}
                <button
                  aria-label={`Rimuovi ${t}`}
                  onClick={() =>
                    run(() => api.setEntryTags(id, entry.tags.filter((x) => x !== t)))
                  }
                >
                  ×
                </button>
              </span>
            ))}
            <form onSubmit={addTag}>
              <input
                placeholder="Nuovo tag…"
                maxLength={50}
                value={tagInput}
                onChange={(e) => setTagInput(e.target.value)}
              />
            </form>
          </div>

          <p>
            {isManual && !editingMedia && (
              <button onClick={startEditMedia}>Modifica dati</button>
            )}{' '}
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