import { Navigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../auth/AuthContext'

export default function Login() {
  const { user } = useAuth()
  const [params] = useSearchParams()

  if (user) return <Navigate to="/" replace />

  return (
    <section>
      <h2>Accedi</h2>
      {params.get('error') && <p className="error">Accesso non riuscito, riprova.</p>}
      {/* Link normale, non fetch: il login richiede una navigazione completa verso Google */}
      <a className="button" href="/api/auth/google/login">Accedi con Google</a>
    </section>
  )
}