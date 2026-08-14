from sentence_transformers import SentenceTransformer


MODEL_NAME = "BAAI/bge-m3"

# Load once when this module is imported.
model = SentenceTransformer(MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """
    Convert multiple texts into normalized dense BGE-M3 embeddings.
    """

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    return embeddings.tolist()


def embed_query(query: str) -> list[float]:
    """
    Convert one search query into a dense embedding.
    """

    embedding = model.encode(
        query,
        normalize_embeddings=True,
    )

    return embedding.tolist()


def get_embedding_dimension() -> int:
    """
    Return the dimensionality of BGE-M3 embeddings.
    """

    return model.get_embedding_dimension()