"""Gestionnaire anti-rejeu atomique des nonces pour Triple S."""
from __future__ import annotations

import secrets
import sqlite3
import threading
import time
from pathlib import Path

TAILLE_NONCE = 32


class GestionnaireNonces:
    """Stocke et consomme de facon atomique et thread-safe les nonces d'authentification."""

    def __init__(self, chemin_db: Path | str = ":memory:") -> None:
        self._chemin = str(chemin_db)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(
            self._chemin,
            timeout=5.0,
            isolation_level=None,
            check_same_thread=False,
        )
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS nonces (
                    nonce_hex TEXT PRIMARY KEY,
                    expires_at INTEGER NOT NULL,
                    consomme INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    def __enter__(self) -> GestionnaireNonces:
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def purger_expires(self, maintenant: int | None = None) -> int:
        """Supprime les nonces expires pour limiter la taille de la base."""
        horloge = int(time.time()) if maintenant is None else maintenant
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                cur = self._conn.execute("DELETE FROM nonces WHERE expires_at < ?", (horloge,))
                self._conn.execute("COMMIT")
                return cur.rowcount
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def emettre(self, duree_secondes: int = 60, maintenant: int | None = None) -> tuple[bytes, int]:
        """Genere et enregistre un nonce de 32 octets avec expiration."""
        if duree_secondes <= 0:
            raise ValueError("duree_secondes doit etre strictement positif.")
        horloge = int(time.time()) if maintenant is None else maintenant
        nonce = secrets.token_bytes(TAILLE_NONCE)
        expires = horloge + duree_secondes
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._conn.execute("DELETE FROM nonces WHERE expires_at < ?", (horloge,))
                self._conn.execute(
                    "INSERT INTO nonces (nonce_hex, expires_at, consomme) VALUES (?, ?, 0)",
                    (nonce.hex(), expires),
                )
                self._conn.execute("COMMIT")
                return nonce, expires
            except Exception:
                self._conn.execute("ROLLBACK")
                raise

    def consommer(self, nonce: bytes, maintenant: int | None = None) -> bool:
        """Consomme le nonce une seule fois. Renvoie False si inconnu, expire ou deja utilise."""
        if not isinstance(nonce, (bytes, bytearray)) or len(nonce) != TAILLE_NONCE:
            return False
        horloge = int(time.time()) if maintenant is None else maintenant
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                cur = self._conn.execute(
                    """
                    UPDATE nonces
                    SET consomme = 1
                    WHERE nonce_hex = ? AND consomme = 0 AND expires_at >= ?
                    """,
                    (bytes(nonce).hex(), horloge),
                )
                self._conn.execute("COMMIT")
                return cur.rowcount == 1
            except Exception:
                self._conn.execute("ROLLBACK")
                raise
