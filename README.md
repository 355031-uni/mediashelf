# MediaShelf

> Nome provvisorio: sostituiscilo con quello definitivo.

Applicazione web per catalogare in un unico posto i propri **film, album musicali e libri**, con stato di fruizione, voto, tag e commenti personali.

Progetto individuale (tesina) del corso di [DA COMPLETARE: nome corso], A.A. [DA COMPLETARE].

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

### Requisiti funzionali
| ID | Requisito |
|----|-----------|
| RF1 | L'utente si autentica con il proprio account Google (OAuth2) |
| RF2 | L'utente cerca un titolo e lo aggiunge alla propria libreria |
| RF3 | L'utente visualizza, modifica ed elimina gli elementi della libreria |
| RF4 | L'utente inserisce, modifica ed elimina commenti su un elemento |
| RF5 | L'utente filtra la libreria per tipo, stato, tag e testo |
| RF6 | Ogni utente vede esclusivamente la propria libreria |

### Requisiti non funzionali
- Le chiavi delle API esterne non sono mai esposte al client.
- Il sistema resta utilizzabile (con dati in cache) se un'API esterna non risponde.
- Aggiungere un nuovo tipo di media non richiede modifiche al resto dell'applicazione.

---

## 2. Architettura e stack tecnologico

```
┌──────────────┐   HTTPS/JSON    ┌──────────────────────────────┐
│   Frontend   │ ──────────────▶ │          Backend             │
│ React + Vite │ ◀────────────── │ Flask (API REST)             │
└──────────────┘   cookie sess.  │  ├─ routes (auth, library…)  │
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

### Stack e motivazioni

| Componente | Scelta | Motivazione |
|------------|--------|-------------|
| Backend | Flask | [DA COMPLETARE: es. leggero, scelte architetturali esplicite, già conosciuto] |
| ORM / DB | SQLAlchemy + SQLite | Dati fortemente relazionali (utente → voci → commenti, tag many-to-many): un database relazionale garantisce integrità e vincoli. SQLite per semplicità di avvio; il codice è portabile su PostgreSQL. |
| Frontend | React + React Router + Vite | [DA COMPLETARE] |
| Autenticazione | OAuth2 (Google), flusso *authorization code* | Il frontend non gestisce mai le credenziali né i token: lo scambio avviene lato server e la sessione è un cookie `httpOnly`. |
| API esterne | TMDB (film), Open Library (libri), MusicBrainz (album) | Fonti pubbliche gratuite e complementari. |

### Scelte progettuali principali

- **Separazione `Media` / `LibraryEntry`.** `Media` è il catalogo condiviso (metadati e cache delle API); `LibraryEntry` è il dato personale dell'utente (stato, voto). Evita duplicazioni e rende naturale la cache.
- **Pattern Adapter per i provider.** Ogni API esterna implementa la stessa interfaccia (`search`, `get_details`) e restituisce un formato normalizzato. Aggiungere un provider non tocca il resto del codice.
- **Cache dei metadati.** I risultati sono salvati nel database con `fetched_at` e rinfrescati alla scadenza; in caso di errore del provider si servono i dati in cache.
- **Chiamate alle API esterne solo dal backend.** Nasconde le chiavi e centralizza gestione di errori e rate limit.
- **Una sola tabella `Media` con campo `type`** invece di tre tabelle: la struttura dei dati è comune e le query trasversali sono semplici. [DA COMPLETARE: eventuali limiti riscontrati]

### Modello dati

| Tabella | Campi principali |
|---------|------------------|
| `User` | id, email, name, google_id, avatar_url, created_at |
| `Media` | id, type, title, creator, year, cover_url, description, external_source, external_id, raw_json, fetched_at |
| `LibraryEntry` | id, user_id, media_id, status, rating, added_at |
| `Comment` | id, entry_id, text, created_at, updated_at |
| `Tag` | id, user_id, name |
| `entry_tags` | entry_id, tag_id |

[DA COMPLETARE: inserire diagramma ER in `docs/`]

### API REST (sintesi)

| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| GET | `/api/health` | Verifica stato del server |
| GET | `/api/auth/google/login` | Avvia il login OAuth2 |
| GET | `/api/auth/me` | Utente corrente |
| GET | `/api/search` | Ricerca su API esterne |
| GET/POST | `/api/library` | Elenco (filtri, paginazione) / aggiunta |
| GET/PATCH/DELETE | `/api/library/<id>` | Dettaglio / modifica / eliminazione |
| GET/POST | `/api/library/<id>/comments` | Commenti di un elemento |
| PATCH/DELETE | `/api/comments/<id>` | Modifica / eliminazione commento |
| GET/POST/DELETE | `/api/tags` | Gestione tag |

---

## 3. Approfondimenti autonomi (non trattati a lezione)

- **OAuth2 con Google**: [DA COMPLETARE: libreria usata, flusso implementato, gestione sessione]
- **Integrazione di API esterne multiple**: adapter, cache con scadenza, gestione di timeout, errori e rate limit (MusicBrainz richiede uno `User-Agent` identificativo e un limite di richieste).
- [DA COMPLETARE: eventuali altri approfondimenti, es. statistiche, test automatici]

---

## 4. Installazione e avvio

### Prerequisiti
- Python 3.11+ [DA COMPLETARE: verifica versione usata]
- Node.js 20+ [DA COMPLETARE]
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

### Variabili d'ambiente (`backend/.env`)
| Variabile | Descrizione |
|-----------|-------------|
| `SECRET_KEY` | Chiave per la firma delle sessioni |
| `DATABASE_URL` | URI del database (default SQLite) |
| `TMDB_API_KEY` | Chiave API di TMDB |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Credenziali OAuth2 |

### Test
```bash
cd backend
pytest
```

---

## 5. Struttura del repository

```
backend/    API Flask, modelli, servizi, test
frontend/   Applicazione React
docs/       Presentazione (PDF) e diagramma ER
```

---

## 6. Dichiarazione sull'uso di strumenti di AI

[DA COMPLETARE: indicare in modo preciso quali strumenti sono stati usati (es. Claude), per quali parti (es. brainstorming dell'architettura, scaffolding, debug) e quali parti sono state scritte direttamente dall'autore.]

---

## 7. Crediti e licenze dei dati

- Dati film forniti da TMDB. *This product uses the TMDB API but is not endorsed or certified by TMDB.* [DA COMPLETARE: verifica i termini di attribuzione attuali]
- Dati libri: Open Library. Dati album: MusicBrainz / Cover Art Archive.

## Autore

[Nome Cognome] – [matricola] – [email]
