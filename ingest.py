# # from src.loader import load_pdf
# # from src.block_extractor import extract_blocks
# # from src.chunker import chunk_blocks


# # pdf_path = "data/sample.pdf"

# # print(f"Parsing: {pdf_path}")

# # document = load_pdf(pdf_path)

# # print("Document parsed successfully.")

# # blocks = extract_blocks(document)

# # print(f"Blocks extracted: {len(blocks)}")

# # chunks = chunk_blocks(blocks)

# # print(f"Chunks created: {len(chunks)}")

# # for chunk in chunks[:20]:
# #     print("\n" + "=" * 80)

# #     print(f"Chunk ID: {chunk['chunk_id']}")
# #     print(f"Tokens: {chunk['token_count']}")
# #     print(
# #         f"Pages: "
# #         f"{chunk['page_start']} - {chunk['page_end']}"
# #     )

# #     print(
# #         f"Source blocks: "
# #         f"{chunk['source_block_ids']}"
# #     )

# #     print("Heading path:")

# #     for heading in chunk["heading_path"]:
# #         print(f"  > {heading}")

# #     print("\nText:")
# #     print(chunk["text"][:1500])

# from src.loader import load_pdf
# from src.block_extractor import extract_blocks
# from src.chunker import (
#     chunk_blocks,
#     MAX_CHUNK_TOKENS,
# )


# pdf_path = "data/sample.pdf"

# print(f"Parsing: {pdf_path}")

# document = load_pdf(pdf_path)

# print("Document parsed successfully.")

# blocks = extract_blocks(document)

# print(
#     f"Blocks extracted: {len(blocks)}"
# )

# chunks = chunk_blocks(blocks)

# print(
#     f"Chunks created: {len(chunks)}"
# )


# token_counts = [
#     chunk["token_count"]
#     for chunk in chunks
# ]

# print("\nCHUNK STATISTICS")
# print("-" * 40)

# print(
#     f"Total chunks: {len(chunks)}"
# )

# print(
#     f"Smallest chunk: "
#     f"{min(token_counts)} tokens"
# )

# print(
#     f"Largest chunk: "
#     f"{max(token_counts)} tokens"
# )

# print(
#     f"Average chunk: "
#     f"{sum(token_counts) / len(token_counts):.1f} tokens"
# )

# oversized = [
#     chunk
#     for chunk in chunks
#     if chunk["token_count"]
#     > MAX_CHUNK_TOKENS
# ]

# print(
#     f"Chunks over max limit: "
#     f"{len(oversized)}"
# )


# for chunk in chunks[:20]:

#     print(
#         "\n" + "=" * 80
#     )

#     print(
#         f"Chunk ID: "
#         f"{chunk['chunk_id']}"
#     )

#     print(
#         f"Tokens: "
#         f"{chunk['token_count']}"
#     )

#     print(
#         f"Pages: "
#         f"{chunk['page_start']} - "
#         f"{chunk['page_end']}"
#     )

#     print(
#         f"Source blocks: "
#         f"{chunk['source_block_ids']}"
#     )

#     print("Heading path:")

#     for heading in (
#         chunk["heading_path"]
#     ):
#         print(
#             f"  > {heading}"
#         )

#     print("\nText:")

#     print(
#         chunk["text"][:1500]
#     )


from src.loader import load_pdf
from src.block_extractor import extract_blocks
from src.chunker import chunk_blocks
from src.embeddings import (
    embed_texts,
    get_embedding_dimension,
)
from src.vector_store import (
    create_collection,
    store_chunks,
)


PDF_PATH = "data/sample.pdf"


def main():
    try:
        print(f"Parsing: {PDF_PATH}")

        document = load_pdf(PDF_PATH)

        print("Document parsed.")

        blocks = extract_blocks(document)
        print(f"Blocks extracted: {len(blocks)}")

        chunks = chunk_blocks(blocks)
        print(f"Chunks created: {len(chunks)}")

        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        print("\nGenerating embeddings...")

        embeddings = embed_texts(texts)

        dimension = get_embedding_dimension()

        print(f"Embedding dimension: {dimension}")
        print(f"Embeddings created: {len(embeddings)}")

        print("\nCreating Qdrant collection...")

        create_collection(
            vector_size=dimension,
            recreate=True,
        )

        print("Storing chunks in Qdrant...")

        store_chunks(
            chunks,
            embeddings,
        )

        print("\nIngestion complete.")

    finally:
        close_client()


if __name__ == "__main__":
    main()
