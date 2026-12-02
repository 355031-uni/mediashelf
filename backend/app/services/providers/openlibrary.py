import re

from .base import MediaData, Provider, ProviderError, ProviderNotFound
from .http import Throttle, fetch_json

BASE = "https://openlibrary.org"
COVERS = "https://covers.openlibrary.org/b/id"
WORK_ID = re.compile(r"^OL\d+W$")

# Con User-Agent identificativo il limite indicato è di circa 3 richieste/secondo
_throttle = Throttle(0.4)


def _year(text):
    m = re.search(r"\b(\d{4})\b", str(text or ""))
    return int(m.group(1)) if m else None


class OpenLibraryProvider(Provider):
    media_type = "book"
    source = "openlibrary"

    def __init__(self, user_agent):
        self.headers = {"User-Agent": user_agent, "accept": "application/json"}

    def _get(self, path, params=None):
        return fetch_json(
            f"{BASE}{path}",
            service="Open Library",
            params=params,
            headers=self.headers,
            throttle=_throttle,
        )

    def search(self, query):
        data = self._get(
            "/search.json",
            {
                "q": query,
                "limit": 10,
                "fields": "key,title,author_name,first_publish_year,cover_i",
            },
        )
        results = []
        for doc in data.get("docs", []):
            key = doc.get("key", "")
            if not key.startswith("/works/") or not doc.get("title"):
                continue
            cover = doc.get("cover_i")
            results.append(
                MediaData(
                    type=self.media_type,
                    source=self.source,
                    external_id=key.split("/")[-1],
                    title=doc["title"],
                    creator=", ".join(doc.get("author_name", [])[:3]) or None,
                    year=doc.get("first_publish_year"),
                    cover_url=f"{COVERS}/{cover}-M.jpg" if cover else None,
                )
            )
        return results

    def get_details(self, external_id):
        if not WORK_ID.match(str(external_id)):
            raise ProviderNotFound("Identificativo non valido")
        work = self._get(f"/works/{external_id}.json")

        description = work.get("description")
        if isinstance(description, dict):  # a volte è {"type": ..., "value": ...}
            description = description.get("value")

        # Gli autori sono solo riferimenti: ne risolviamo al massimo 3 (best effort)
        names = []
        for a in work.get("authors", [])[:3]:
            author_key = (a.get("author") or {}).get("key")
            if not author_key:
                continue
            try:
                names.append(self._get(f"{author_key}.json").get("name"))
            except ProviderError:
                continue  # senza autore il libro è comunque utilizzabile

        covers = [c for c in work.get("covers", []) if isinstance(c, int) and c > 0]
        return MediaData(
            type=self.media_type,
            source=self.source,
            external_id=str(external_id),
            title=work.get("title") or "Senza titolo",
            creator=", ".join(n for n in names if n) or None,
            year=_year(work.get("first_publish_date")),
            cover_url=f"{COVERS}/{covers[0]}-M.jpg" if covers else None,
            description=description or None,
            raw=work,
        )