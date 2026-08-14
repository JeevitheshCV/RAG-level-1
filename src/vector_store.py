from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
)


COLLECTION_NAME = "rag_level_1"

QDRANT_PATH = "qdrant_storage"


client = QdrantClient(
    path=QDRANT_PATH,
)


def create_collection(
    vector_size: int,
    recreate: bool = False,
):
    """
    Create the local Qdrant collection.

    recreate=True deletes the previous collection first.
    """

    exists = client.collection_exists(
        COLLECTION_NAME
    )

    if exists and recreate:
        client.delete_collection(
            COLLECTION_NAME
        )

        exists = False

    if not exists:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )


def store_chunks(
    chunks: list[dict],
    embeddings: list[list[float]],
):
    """
    Store chunk vectors and metadata in Qdrant.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    points = []

    for chunk, embedding in zip(
        chunks,
        embeddings,
    ):

        payload = {
            "text": chunk["text"],
            "heading_path": chunk["heading_path"],
            "page_start": chunk["page_start"],
            "page_end": chunk["page_end"],
            "source_block_ids": chunk[
                "source_block_ids"
            ],
            "token_count": chunk["token_count"],
        }

        point = PointStruct(
            id=chunk["chunk_id"],
            vector=embedding,
            payload=payload,
        )

        points.append(point)

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True,
    )
def close_client():
    """
    Explicitly close the local Qdrant client.
    """
    client.close()

def search(
    query_vector: list[float],
    limit: int = 5,
):
    """
    Retrieve the most similar chunks from Qdrant.
    """

    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=limit,
        with_payload=True,
    )

    return result.points