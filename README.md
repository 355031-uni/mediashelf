# MediaShelf

Applicazione web per catalogare in un unico posto i propri **film, libri e album musicali**, con stato di fruizione, voto, tag, commenti e statistiche. I metadati (titolo, autore, anno, copertina) si compilano da soli cercando su servizi esterni.

---

## 1. Obiettivo e problema risolto

### Problema
Chi consuma contenuti culturali tiene la propria "storia" sparsa su servizi diversi (una app per i film, una per i libri, una per la musica), ciascuno con dati non facilmente confrontabili. Manca un unico punto in cui catalogare tutto, annotare impressioni e ritrovare ciò che si è visto, letto o ascoltato.

### Soluzione
MediaShelf offre una libreria personale unificata:

- ricerca di un titolo tramite API esterne e **compilazione automatica dei metadati** (titolo, autore/regista/artista, anno, copertina);
- inserimento manuale quando l'elemento non è presente nelle API;
- stato (da fare / in corso / completato), voto da 1 a 10 e **commenti** per ogni elemento;
- organizzazione con **tag**, filtri e paginazione;
- statistiche aggregate sulla propria libreria. [DA COMPLETARE: se implementate]


---

## 2. Architettura e stack tecnologico

```
┌───────────────┐   JSON su HTTP    ┌──────────────────────────────────┐
│   Frontend    │ ────────────────▶ │            Backend               │
│ React + Vite  │ ◀──────────────── │  Flask (API REST)                │
│ (porta 5173)  │   cookie sessione │   ├─ routes   (endpoint)         │
└───────────────┘                   │   ├─ services (cache, provider)  │
   Vite inoltra /api                │   └─ models   (SQLAlchemy)       │
   al backend (porta 5001)          └───────┬───────────────┬──────────┘
                                            │               │
                                     ┌──────▼──────┐  ┌─────▼──────────────────┐
                                     │  Database   │  │ Servizi esterni        │
                                     │   SQLite    │  │ Google (login)         │
                                     └─────────────┘  │ TMDB (film)            │
                                                      │ Open Library (libri)   │
                                                      │ MusicBrainz (album)    │
                                                      └────────────────────────┘
```

### Stack e motivazioni

| Componente | Scelta | Motivazione |
|------------|--------|-------------|
| Backend | Flask | leggero, scelte architetturali esplicite. |
| ORM / DB | SQLAlchemy + SQLite | I dati sono fortemente relazionali (utente → voci → commenti, tag many-to-many): un database relazionale garantisce integrità e vincoli. SQLite non richiede installazioni; il codice è portabile su altri database SQL. |
| Frontend | React + React Router + Vite | interfaccia a viste. |
| Autenticazione | OAuth2 con Google (Authlib), sessione con cookie | L'app non gestisce mai le password. Il frontend non vede mai i token: lo scambio avviene lato server. |
| Servizi esterni | TMDB, Open Library, MusicBrainz + Cover Art Archive | Fonti pubbliche e gratuite, una per tipo di media. |


### Tabelle dati

| Tabella | Campi principali | Vincoli |
|---------|------------------|---------|
| `User` | id, email, name, google_id, avatar_url, created_at | email e google_id unici |
| `Media` | id, type (`movie`/`album`/`book`), title, creator, year, cover_url, description, external_source, external_id, raw_json, fetched_at | unico su (external_source, external_id); `external_source = 'manual'` per gli inserimenti a mano |
| `LibraryEntry` | id, user_id, media_id, status (`planned`/`in_progress`/`done`), rating (1-10), added_at | unico su (user_id, media_id) |
| `Comment` | id, entry_id, text, created_at, updated_at | eliminato con la voce |
| `Tag` | id, user_id, name | unico su (user_id, name) |
| `entry_tags` | entry_id, tag_id | tabella di associazione many-to-many |

---

## 3. Approfondimenti autonomi

- **Autenticazione OAuth2 con Google**: flusso *authorization code* con Authlib, validazione di `state`, `nonce` e `id_token`, sessioni con cookie sicuri.
- **Integrazione di API esterne multiple** dietro un'interfaccia comune (pattern Adapter): TMDB, Open Library, MusicBrainz con Cover Art Archive.


## 4. Installazione e avvio

### Prerequisiti
- **Python 3.12 o superiore**, versione stabile (non una beta o una release candidate). 
- **Node.js 20.19 o superiore** (oppure 22.12+). 
- **Git**.
- Un account Google e un account TMDB (gratuiti).

### Backend

Dalla cartella `backend`:

**Windows (PowerShell)**
```powershell
cd backend
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```


Avvia il server:
```bash
python run.py
```
Il backend resta in ascolto su `http://localhost:5001`. Il database SQLite viene creato automaticamente in `backend/instance/` al primo avvio.

### Frontend

```bash
cd frontend
npm install
npm run dev
```
L'applicazione è disponibile su **`http://localhost:5173`**. Il login e il cookie di sessione funzionano solo da lì. Vite inoltra automaticamente le richieste `/api` al backend.

## Struttura del repository
```
README.md
docs/
backend/
  run.py                    avvio del server
  requirements.txt
  .env.example              modello delle variabili d'ambiente
  app/
    __init__.py             app factory
    config.py               configurazione
    extensions.py           db, oauth
    models.py               modelli SQLAlchemy
    auth.py                 controllo di accesso
    serializers.py          da oggetti a JSON
    routes/                 auth, search, library, comments, tags, stats, health
    services/
      media_service.py      cache e scelta del provider
      providers/            base (interfaccia), http (errori, limitatore),
                            tmdb, openlibrary, musicbrainz
frontend/
  vite.config.js            proxy verso il backend
  src/
    api/client.js           client HTTP
    auth/                   contesto di autenticazione, rotte protette
    pages/                  Login, Library, ItemDetail, AddItem, Search, Stats
    App.jsx, main.jsx, labels.js, index.css
```

---

## 5. Dichiarazione sull'uso di strumenti di AI
Si dichiara che per la realizzazione del presente progetto software ci si è avvalsi dell'ausilio dei seguenti strumenti di Intelligenza Artificiale Generativa: 

- Claude: utilizzato come supporto per la scrittura di alcuni blocchi di codice.
- Gemini: come supporto per la scelta delle API esterne.



