import { NavLink, Route, Routes } from 'react-router-dom'
import Library from './pages/Library'
import ItemDetail from './pages/ItemDetail'
import AddItem from './pages/AddItem'

export default function App() {
  return (
    <>
      <header className="topbar">
        <h1>MediaShelf</h1>
        <nav>
          <NavLink to="/" end>Libreria</NavLink>
          <NavLink to="/add">Aggiungi</NavLink>
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Library />} />
          <Route path="/add" element={<AddItem />} />
          <Route path="/library/:id" element={<ItemDetail />} />
          <Route path="*" element={<p>Pagina non trovata.</p>} />
        </Routes>
      </main>
    </>
  )
}