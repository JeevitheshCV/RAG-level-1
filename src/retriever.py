from src.embeddings import embed_query
from src.vector_store import search


def retrieve(
    query: str,
    top_k: int = 5,
):
    """
    Retrieve the top-k semantically similar chunks.
    """

    query_vector = embed_query(
        query
    )

    results = search(
        query_vector=query_vector,
        limit=top_k,
    )

    return results