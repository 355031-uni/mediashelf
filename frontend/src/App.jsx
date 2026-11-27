import { useEffect, useState } from 'react'

export default function App() {
  const [status, setStatus] = useState('...')

  useEffect(() => {
    fetch('/api/health')
      .then((r) => r.json())
      .then((d) => setStatus(d.status))
      .catch(() => setStatus('backend non raggiungibile'))
  }, [])

  return <h1>MediaShelf – backend: {status}</h1>
}