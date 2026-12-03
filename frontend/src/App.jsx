import { NavLink, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth/AuthContext'
import ProtectedRoute from './auth/ProtectedRoute'
import AddItem from './pages/AddItem'
import ItemDetail from './pages/ItemDetail'
import Library from './pages/Library'
import Login from './pages/Login'
import Search from './pages/Search'
import Stats from './pages/Stats'



export default function App() {
  const { user, logout } = useAuth()

  return (
    <>
      <header className="topbar">
        <h1>MediaShelf</h1>
        <nav>
          {user && (
            <>
              <NavLink to="/" end>Libreria</NavLink>
              <NavLink to="/add">Aggiungi</NavLink>
              <NavLink to="/search">Cerca</NavLink>
              <NavLink to="/stats">Statistiche</NavLink>
              <span className="who">{user.name || user.email}</span>
              <button onClick={logout}>Esci</button>
            </>
          )}
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<ProtectedRoute><Library /></ProtectedRoute>} />
          <Route path="/add" element={<ProtectedRoute><AddItem /></ProtectedRoute>} />
          <Route path="/search" element={<ProtectedRoute><Search /></ProtectedRoute>} />
          <Route path="/stats" element={<ProtectedRoute><Stats /></ProtectedRoute>} />
          <Route path="/library/:id" element={<ProtectedRoute><ItemDetail /></ProtectedRoute>} />
          <Route path="*" element={<p>Pagina non trovata.</p>} />
        </Routes>
      </main>
      <footer className="footer">
        <p>Book data: Open Library. Music data: MusicBrainz. Cover art: Cover Art Archive.</p>
        This product uses the TMDB API but is not endorsed or certified by TMDB.
      </footer>
    </>
  )
}