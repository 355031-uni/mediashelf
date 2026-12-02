import threading
import time

import requests

from .base import ProviderError, ProviderNotFound


class Throttle:
    """Garantisce un intervallo minimo tra due richieste allo stesso servizio."""

    def __init__(self, min_interval):
        self.min_interval = min_interval
        self._lock = threading.Lock()
        self._last = 0.0

    def wait(self):
        with self._lock:
            delay = self._last + self.min_interval - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            self._last = time.monotonic()


def fetch_json(url, *, service, params=None, headers=None, throttle=None, timeout=8):
    """GET che restituisce JSON e traduce gli errori in ProviderError."""
    if throttle:
        throttle.wait()
    try:
        r = requests.get(url, params=params, headers=headers, timeout=timeout)
    except requests.RequestException as e:
        raise ProviderError(f"{service} non raggiungibile") from e

    if r.status_code == 404:
        raise ProviderNotFound(f"Elemento non trovato su {service}")
    if r.status_code in (401, 403):
        raise ProviderError(f"Accesso a {service} negato o credenziali non valide")
    if r.status_code in (429, 503):
        raise ProviderError(f"Troppe richieste a {service}, riprova tra poco")
    if not r.ok:
        raise ProviderError(f"Errore {service} ({r.status_code})")
    try:
        return r.json()
    except ValueError as e:
        raise ProviderError(f"Risposta non valida da {service}") from e