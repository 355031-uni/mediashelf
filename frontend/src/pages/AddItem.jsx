import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api/client'
import { STATUS_LABELS, TYPE_LABELS } from '../labels'

const EMPTY = { type: 'movie', title: '', creator: '', year: '', cover_url: '', status: 'planned' }

export default function AddItem() {
  const navigate = useNavigate()
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')

  const set = (name) => (e) => setForm((f) => ({ ...f, [name]: e.target.value }))

  async function submit(e) {
    e.preventDefault()
    const body = { ...form }
    body.year = form.year ? Number(form.year) : null
    if (!body.creator) delete body.creator
    if (!body.cover_url) delete body.cover_url
    try {
      const created = await api.createEntry(body)
      navigate(`/library/${created.id}`)
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section>
      <h2>Aggiungi un elemento</h2>
      <p className="muted">Inserimento manuale. La ricerca automatica arriverà più avanti.</p>
      <form className="form" onSubmit={submit}>
        <label>Tipo
          <select value={form.type} onChange={set('type')}>
            {Object.entries(TYPE_LABELS).map(([v, l]) => (
              <option key={v} value={v}>{l}</option>
            ))}
          </select>
        </label>
        <label>Titolo *
          <input value={form.title} onChange={set('title')} required />
        </label>
        <label>Autore / regista / artista
          <input value={form.creator} onChange={set('creator')} />
        </label>
        <label>Anno
          <input type="number" value={form.year} onChange={set('year')} />
        </label>
        <label>URL copertina
          <input value={form.cover_url} onChange={set('cover_url')} />
        </label>
        <label>Stato
          <select value={form.status} onChange={set('status')}>
            {Object.entries(STATUS_LABELS).map(([v, l]) => (
              <option key={v} value={v}>{l}</option>
            ))}
          </select>
        </label>
        {error && <p className="error">{error}</p>}
        <button type="submit">Salva</button>
      </form>
    </section>
  )
}