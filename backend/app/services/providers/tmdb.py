import requests

from .base import MediaData, Provider, ProviderError, ProviderNotFound

API = "https://api.themoviedb.org/3"
IMAGE = "https://image.tmdb.org/t/p/w342"


class TmdbProvider(Provider):
    media_type = "movie"
    source = "tmdb"

    def __init__(self, token):
        self.token = token

    def _get(self, path, params=None):
        if not self.token:
            raise ProviderError("TMDB non configurato")
        try:
            r = requests.get(
                f"{API}{path}",
                params={"language": "it-IT", **(params or {})},
                headers={
                    "Authorization": f"Bearer {self.token}",
                    "accept": "application/json",
                },
                timeout=8,
            )
        except requests.RequestException as e:
            raise ProviderError("TMDB non raggiungibile") from e

        if r.status_code == 404:
            raise ProviderNotFound("Elemento non trovato su TMDB")
        if r.status_code in (401, 403):
            raise ProviderError("Credenziali TMDB non valide")
        if r.status_code == 429:
            raise ProviderError("Troppe richieste a TMDB, riprova tra poco")
        if not r.ok:
            raise ProviderError(f"Errore TMDB ({r.status_code})")
        return r.json()

    def _parse(self, item):
        date = item.get("release_date") or ""
        poster = item.get("poster_path")
        return MediaData(
            type=self.media_type,
            source=self.source,
            external_id=str(item["id"]),
            title=item.get("title") or item.get("original_title") or "Senza titolo",
            year=int(date[:4]) if date[:4].isdigit() else None,
            cover_url=f"{IMAGE}{poster}" if poster else None,
            description=item.get("overview") or None,
        )

    def search(self, query):
        data = self._get("/search/movie", {"query": query, "include_adult": "false"})
        return [self._parse(i) for i in data.get("results", [])[:10]]

    def get_details(self, external_id):
        if not str(external_id).isdigit():  # evita di costruire URL arbitrari
            raise ProviderNotFound("Identificativo non valido")
        data = self._get(f"/movie/{external_id}", {"append_to_response": "credits"})
        directors = [
            c["name"]
            for c in data.get("credits", {}).get("crew", [])
            if c.get("job") == "Director"
        ]
        media = self._parse(data)
        media.creator = ", ".join(directors) or None
        media.raw = data
        return media