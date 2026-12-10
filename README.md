# MediaShelf

---

## 1. Obiettivo e problema risolto

### Problema
Chi consuma contenuti culturali tiene la propria "storia" sparsa su servizi diversi (una app per i film, una per i libri, una per la musica), ciascuno con dati non esportabili e non confrontabili. Manca un unico punto in cui catalogare tutto, annotare impressioni e ritrovare ciò che si è visto, letto o ascoltato.

### Soluzione
MediaShelf offre una libreria personale unificata:

- ricerca di un titolo tramite API esterne e **compilazione automatica dei metadati** (titolo, autore/regista/artista, anno, copertina);
- inserimento manuale quando l'elemento non è presente nelle API;
- stato (`da fare` / `in corso` / `completato`), voto da 1 a 10 e **commenti** per ogni elemento;
- organizzazione con **tag**, filtri e paginazione;
- statistiche aggregate sulla propria libreria. [DA COMPLETARE: se implementate]


## 2. Architettura e stack tecnologico

```
┌──────────────┐   HTTPS/JSON    ┌──────────────────────────────┐
│   Frontend   │ ──────────────▶ │          Backend             │
│ React + Vite │ ◀────────────── │ Flask (API REST)             │
└──────────────┘                 │  ├─ routes (auth, library…)  │
                                 │  ├─ services (cache, adapter)│
                                 │  └─ models (SQLAlchemy)      │
                                 └───────┬──────────────┬───────┘
                                         │              │
                                  ┌──────▼─────┐   ┌────▼────────────────┐
                                  │  Database  │   │ API esterne         │
                                  │  SQLite    │   │ TMDB, Open Library, │
                                  └────────────┘   │ MusicBrainz, Google │
                                                   └─────────────────────┘
```


### Modello dati

| Tabella | Campi principali |
|---------|------------------|
| `User` | id, email, name, google_id, avatar_url, created_at |
| `Media` | id, type, title, creator, year, cover_url, description, external_source, external_id, raw_json, fetched_at |
| `LibraryEntry` | id, user_id, media_id, status, rating, added_at |
| `Comment` | id, entry_id, text, created_at, updated_at |
| `Tag` | id, user_id, name |
| `entry_tags` | entry_id, tag_id |




---

## 3. Approfondimenti autonomi (non trattati a lezione)

- **OAuth2 con Google**
- **Integrazione di API esterne multiple**

---

## 4. Installazione e avvio

### Prerequisiti
- Python 3.12
- Node.js 20+
- Chiavi/credenziali: TMDB API key, Google OAuth Client ID e Secret

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # poi compila le variabili
python run.py
```
Il server parte su `http://localhost:5001`.

### Frontend
```bash
cd frontend
npm install
npm run dev
```
L'applicazione è disponibile su `http://localhost:5173`.

```

---

## 5. Struttura del repository

```
backend/    API Flask, modelli, servizi, test
frontend/   Applicazione React
docs/       Presentazione (PDF) e diagramma ER
```

---
