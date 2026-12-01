from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass


class ProviderError(Exception):
    """Errore del provider esterno (rete, credenziali, rate limit...)."""


class ProviderNotFound(ProviderError):
    """L'elemento richiesto non esiste sul provider."""


@dataclass
class MediaData:
    """Formato normalizzato: ogni provider traduce la propria risposta in questo."""

    type: str
    source: str
    external_id: str
    title: str
    creator: str | None = None
    year: int | None = None
    cover_url: str | None = None
    description: str | None = None
    raw: dict | None = None

    def public(self):
        data = asdict(self)
        data.pop("raw")
        return data


class Provider(ABC):
    media_type: str
    source: str

    @abstractmethod
    def search(self, query: str) -> list[MediaData]: ...

    @abstractmethod
    def get_details(self, external_id: str) -> MediaData: ...