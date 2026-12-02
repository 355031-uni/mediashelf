import re

from .base import MediaData, Provider, ProviderNotFound
from .http import Throttle, fetch_json

BASE = "https://musicbrainz.org/ws/2"
COVER_ART = "https://coverartarchive.org/release-group"
UUID = re.compile(r"^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
LUCENE_SPECIAL = re.compile(r'([+\-&|!(){}\[\]^"~*?:\\/])')

# Per prudenza progettiamo per 1 richiesta al secondo
_throttle = Throttle(1.1)


def _year(text):
    m = re.match(r"(\d{4})", str(text or ""))
    return int(m.group(1)) if m else None


def _artist(item):
    credit = item.get("artist-credit") or []
    return "".join(c.get("name", "") + c.get("joinphrase", "") for c in credit) or None


class MusicBrainzProvider(Provider):
    media_type = "album"
    source = "musicbrainz"

    def __init__(self, user_agent):
        self.headers = {"User-Agent": user_agent, "accept": "application/json"}

    def _get(self, path, params=None):
        return fetch_json(
            f"{BASE}{path}",
            service="MusicBrainz",
            params={"fmt": "json", **(params or {})},
            headers=self.headers,
            throttle=_throttle,
        )

    def _parse(self, item):
        mbid = item["id"]
        return MediaData(
            type=self.media_type,
            source=self.source,
            external_id=mbid,
            title=item.get("title") or "Senza titolo",
            creator=_artist(item),
            year=_year(item.get("first-release-date")),
            # L'URL viene solo costruito: se la copertina non esiste il browser riceve 404
            cover_url=f"{COVER_ART}/{mbid}/front-250",
        )

    def search(self, query):
        # Il testo dell'utente va "neutralizzato": MusicBrainz usa la sintassi Lucene
        q = LUCENE_SPECIAL.sub(r"\\\1", query)
        lucene = f"(releasegroup:({q}) OR artist:({q})) AND primarytype:album"
        data = self._get("/release-group", {"query": lucene, "limit": 10})
        return [self._parse(i) for i in data.get("release-groups", [])]

    def get_details(self, external_id):
        if not UUID.match(str(external_id)):
            raise ProviderNotFound("Identificativo non valido")
        data = self._get(
            f"/release-group/{external_id}", {"inc": "artist-credits+genres"}
        )
        media = self._parse(data)
        genres = [g["name"] for g in data.get("genres", []) if g.get("name")]
        media.description = f"Generi: {', '.join(genres)}" if genres else None
        media.raw = data
        return media