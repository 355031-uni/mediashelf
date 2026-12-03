async function request(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(data.error || `Errore ${res.status}`)
  return data
}

const send = (method, body) => ({ method, body: JSON.stringify(body) })

export const api = {
  listEntries: (params = {}) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v !== '' && v != null)
    ).toString()
    return request(`/library${qs ? `?${qs}` : ''}`)
  },
  getEntry: (id) => request(`/library/${id}`),
  createEntry: (body) => request('/library', send('POST', body)),
  updateEntry: (id, body) => request(`/library/${id}`, send('PATCH', body)),
  deleteEntry: (id) => request(`/library/${id}`, { method: 'DELETE' }),
  addComment: (entryId, text) =>
    request(`/library/${entryId}/comments`, send('POST', { text })),
  updateComment: (id, text) => request(`/comments/${id}`, send('PATCH', { text })),
  deleteComment: (id) => request(`/comments/${id}`, { method: 'DELETE' }),
  me: () => request('/auth/me'),
  logout: () => request('/auth/logout', { method: 'POST' }),
  search: (type, q) => request(`/search?type=${type}&q=${encodeURIComponent(q)}`),
  getTags: () => request('/tags'),
  setEntryTags: (id, tags) => request(`/library/${id}/tags`, send('PUT', { tags })),
  stats: () => request('/stats'),
}