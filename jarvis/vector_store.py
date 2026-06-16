"""Qdrant vector database connection helper.

Reads QDRANT_URL from the environment (set in docker-compose) and falls back
to localhost for local development outside of Docker.
"""

import os
from functools import lru_cache

from qdrant_client import QdrantClient

QDRANT_URL = os.environ.get("QDRANT_URL", "http://localhost:6333")


# @lru_cache(maxsize=1) hace que el cliente se cree UNA sola vez: la primera
# llamada abre la conexión y las siguientes reutilizan ese mismo objeto. Así
# evitamos abrir una conexión nueva cada vez que una herramienta necesita Qdrant.
@lru_cache(maxsize=1)
def get_client() -> QdrantClient:
    """Return a cached Qdrant client connected to QDRANT_URL."""
    return QdrantClient(url=QDRANT_URL)
