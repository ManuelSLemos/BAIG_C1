"""Qdrant tools exposed to the agent.

Each function is a self-contained tool that the LLM can call. They wrap the
shared :func:`jarvis.vector_store.get_client` connection and always return
JSON-serializable data (plain dicts / lists / scalars) so the agent can read
the results directly. Errors are caught and returned as ``{"error": ...}``
instead of raising, so a failed tool call never crashes the agent loop.
"""

from typing import Any

from qdrant_client import models

from ..vector_store import get_client

# 👉 IMPORTANTE para el alumno: el docstring y los type hints de cada función
#    NO son solo documentación para humanos. ADK se los pasa al modelo para que
#    decida cuándo y cómo llamar a la herramienta. Un buen docstring (qué hace,
#    qué parámetros recibe) = el modelo la usa bien; uno malo = la usa mal.


def list_collections() -> list[str]:
    """List the names of all collections in the Qdrant vector database."""
    client = get_client()
    return [c.name for c in client.get_collections().collections]


def collection_exists(collection_name: str) -> bool:
    """Check whether a collection with the given name exists in Qdrant.

    Args:
        collection_name: Name of the collection to look for.
    """
    client = get_client()
    return client.collection_exists(collection_name)


def get_collection_info(collection_name: str) -> dict[str, Any]:
    """Get configuration and statistics for a single Qdrant collection.

    Returns the vector size, distance metric, point count and status.

    Args:
        collection_name: Name of the collection to inspect.
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}

    info = client.get_collection(collection_name)
    vectors = info.config.params.vectors
    vectors_config: Any
    if isinstance(vectors, dict):
        vectors_config = {
            name: {"size": params.size, "distance": str(params.distance)}
            for name, params in vectors.items()
        }
    elif vectors is not None:
        vectors_config = {"size": vectors.size, "distance": str(vectors.distance)}
    else:
        vectors_config = None

    return {
        "name": collection_name,
        "status": str(info.status),
        "points_count": info.points_count,
        "vectors_config": vectors_config,
    }


def count_points(collection_name: str) -> dict[str, Any]:
    """Count how many points are stored in a Qdrant collection.

    Args:
        collection_name: Name of the collection to count.
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}
    result = client.count(collection_name, exact=True)
    return {"collection": collection_name, "count": result.count}


def create_collection(
    collection_name: str, vector_size: int, distance: str = "Cosine"
) -> dict[str, Any]:
    """Create a new collection in Qdrant.

    Args:
        collection_name: Name for the new collection.
        vector_size: Dimensionality of the vectors to store (e.g. 768).
        distance: Distance metric, one of "Cosine", "Euclid", "Dot" or
            "Manhattan". Defaults to "Cosine".
    """
    client = get_client()
    if client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' already exists."}

    try:
        metric = models.Distance[distance.upper()]
    except KeyError:
        valid = ", ".join(d.name.capitalize() for d in models.Distance)
        return {"error": f"Invalid distance '{distance}'. Valid options: {valid}."}

    client.create_collection(
        collection_name=collection_name,
        vectors_config=models.VectorParams(size=vector_size, distance=metric),
    )
    return {"created": collection_name, "vector_size": vector_size, "distance": metric.name}


def delete_collection(collection_name: str) -> dict[str, Any]:
    """Delete a collection and all of its points from Qdrant.

    This is destructive and cannot be undone.

    Args:
        collection_name: Name of the collection to delete.
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}
    client.delete_collection(collection_name)
    return {"deleted": collection_name}


def list_points(collection_name: str, limit: int = 10) -> dict[str, Any]:
    """List points stored in a collection without running a vector search.

    Useful for inspecting the contents of a collection. Returns each point's
    id and payload (vectors are omitted to keep the output small).

    Args:
        collection_name: Name of the collection to read from.
        limit: Maximum number of points to return. Defaults to 10.
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}

    points, _ = client.scroll(
        collection_name=collection_name,
        limit=limit,
        with_payload=True,
        with_vectors=False,
    )
    return {
        "collection": collection_name,
        "points": [{"id": p.id, "payload": p.payload} for p in points],
    }


def get_point(collection_name: str, point_id: str) -> dict[str, Any]:
    """Retrieve a single point by id, including its payload.

    Args:
        collection_name: Name of the collection.
        point_id: Id of the point to retrieve (integer ids should be passed
            as their string form, e.g. "42").
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}

    pid: Any = int(point_id) if point_id.isdigit() else point_id
    records = client.retrieve(
        collection_name=collection_name,
        ids=[pid],
        with_payload=True,
        with_vectors=False,
    )
    if not records:
        return {"error": f"Point '{point_id}' not found in '{collection_name}'."}
    record = records[0]
    return {"id": record.id, "payload": record.payload}


def search_points(
    collection_name: str, vector: list[float], limit: int = 5
) -> dict[str, Any]:
    """Run a similarity search in a collection using a raw query vector.

    Returns the most similar points with their id, score and payload.

    Args:
        collection_name: Name of the collection to search.
        vector: The query embedding as a list of floats. Its length must
            match the collection's configured vector size.
        limit: Maximum number of results to return. Defaults to 5.
    """
    client = get_client()
    if not client.collection_exists(collection_name):
        return {"error": f"Collection '{collection_name}' does not exist."}

    results = client.query_points(
        collection_name=collection_name,
        query=vector,
        limit=limit,
        with_payload=True,
    ).points
    return {
        "collection": collection_name,
        "results": [
            {"id": p.id, "score": p.score, "payload": p.payload} for p in results
        ],
    }
