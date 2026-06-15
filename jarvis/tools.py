def list_collections() -> list[str]:
    """List the available collections in the Qdrant vector database."""
    from .vector_store import get_client

    client = get_client()
    return [c.name for c in client.get_collections().collections]


def choose_random_name():
    """Choose a random name from a predefined list."""
    import random

    names = [
        "Jarvis",
        "Friday",
        "Friday AI",
        "Vision",
        "Cortana",
        "Siri",
        "Alexa",
        "HAL 9000",
        "TARS",
        "KITT",
    ]
    return random.choice(names)