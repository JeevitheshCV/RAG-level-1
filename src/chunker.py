import re

from transformers import AutoTokenizer


MODEL_NAME = "BAAI/bge-m3"

TARGET_CHUNK_TOKENS = 512
MAX_CHUNK_TOKENS = 768


tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)


def count_tokens(text: str) -> int:
    """
    Count BGE-M3 tokens in a text string.
    """

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False,
    )

    return len(token_ids)


def hard_token_split(text: str, max_tokens: int):
    """
    Last-resort splitting method.

    Used only when a sentence or other logical unit
    is itself larger than the allowed token limit.
    """

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=False,
    )

    pieces = []

    for start in range(0, len(token_ids), max_tokens):
        piece_ids = token_ids[
            start:start + max_tokens
        ]

        piece_text = tokenizer.decode(
            piece_ids,
            skip_special_tokens=True,
        ).strip()

        if piece_text:
            pieces.append(piece_text)

    return pieces


def split_text_block(text: str, max_tokens: int):
    """
    Split oversized prose while preferring sentence boundaries.
    """

    if count_tokens(text) <= max_tokens:
        return [text]

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text,
    )

    pieces = []
    current_sentences = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        # A single sentence itself is too large.
        if count_tokens(sentence) > max_tokens:

            if current_sentences:
                pieces.append(
                    " ".join(current_sentences)
                )

                current_sentences = []

            pieces.extend(
                hard_token_split(
                    sentence,
                    max_tokens,
                )
            )

            continue

        candidate = " ".join(
            current_sentences + [sentence]
        )

        if count_tokens(candidate) <= max_tokens:
            current_sentences.append(sentence)

        else:
            if current_sentences:
                pieces.append(
                    " ".join(current_sentences)
                )

            current_sentences = [sentence]

    if current_sentences:
        pieces.append(
            " ".join(current_sentences)
        )

    return pieces


def split_table_block(text: str, max_tokens: int):
    """
    Split oversized CSV-like tables while preserving rows.

    The first row is treated as the table header and
    repeated in each generated table piece.
    """

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    if not lines:
        return []

    if count_tokens(text) <= max_tokens:
        return [text]

    header = lines[0]
    rows = lines[1:]

    pieces = []
    current_rows = []

    for row in rows:

        candidate_lines = [
            header,
            *current_rows,
            row,
        ]

        candidate = "\n".join(
            candidate_lines
        )

        if count_tokens(candidate) <= max_tokens:
            current_rows.append(row)
            continue

        if current_rows:
            pieces.append(
                "\n".join(
                    [header, *current_rows]
                )
            )

            current_rows = []

        # One row by itself is still too large.
        row_with_header = (
            f"{header}\n{row}"
        )

        if count_tokens(row_with_header) > max_tokens:
            pieces.extend(
                hard_token_split(
                    row_with_header,
                    max_tokens,
                )
            )

        else:
            current_rows.append(row)

    if current_rows:
        pieces.append(
            "\n".join(
                [header, *current_rows]
            )
        )

    return pieces


def split_oversized_block(block):
    """
    Split one oversized logical block while retaining
    its original metadata.
    """

    text = block["text"]

    if count_tokens(text) <= MAX_CHUNK_TOKENS:
        return [block]

    if block["block_type"] == "table":
        pieces = split_table_block(
            text,
            MAX_CHUNK_TOKENS,
        )
    else:
        pieces = split_text_block(
            text,
            MAX_CHUNK_TOKENS,
        )

    split_blocks = []

    for index, piece in enumerate(pieces):
        new_block = block.copy()

        new_block["text"] = piece
        new_block["split_index"] = index
        new_block["was_split"] = True

        split_blocks.append(
            new_block
        )

    return split_blocks


def prepare_blocks(blocks):
    """
    Ensure that no individual logical block is too large
    before normal chunk grouping begins.
    """

    prepared = []

    for block in blocks:
        prepared.extend(
            split_oversized_block(block)
        )

    return prepared


def build_chunk_text(
    heading_path,
    blocks,
):
    """
    Build the text that will later be embedded.

    Heading hierarchy is included because it gives the
    embedding model semantic context.
    """

    parts = []

    if heading_path:
        parts.append(
            "\n".join(heading_path)
        )

    for block in blocks:
        parts.append(
            block["text"]
        )

    return "\n\n".join(parts)


def create_chunk(
    chunk_id,
    heading_path,
    blocks,
):
    """
    Convert a group of normalized blocks into one
    retrieval chunk.
    """

    text = build_chunk_text(
        heading_path,
        blocks,
    )

    page_starts = [
        block["page_start"]
        for block in blocks
        if block["page_start"] is not None
    ]

    page_ends = [
        block["page_end"]
        for block in blocks
        if block["page_end"] is not None
    ]

    return {
        "chunk_id": chunk_id,
        "text": text,
        "heading_path": heading_path.copy(),
        "page_start": (
            min(page_starts)
            if page_starts
            else None
        ),
        "page_end": (
            max(page_ends)
            if page_ends
            else None
        ),
        "source_block_ids": [
            block["block_id"]
            for block in blocks
        ],
        "token_count": count_tokens(text),
    }


def chunk_blocks(blocks):
    """
    Build structure-aware and token-bounded
    retrieval chunks.
    """

    # First guarantee that individual blocks are manageable.
    blocks = prepare_blocks(blocks)

    chunks = []

    current_blocks = []
    current_heading_path = None

    chunk_id = 0

    for block in blocks:

        block_heading_path = (
            block["heading_path"]
        )

        # --------------------------------------------------
        # First block
        # --------------------------------------------------
        if not current_blocks:
            current_blocks = [block]
            current_heading_path = (
                block_heading_path
            )

            continue

        # --------------------------------------------------
        # Structure changed
        # --------------------------------------------------
        if (
            block_heading_path
            != current_heading_path
        ):

            chunks.append(
                create_chunk(
                    chunk_id,
                    current_heading_path,
                    current_blocks,
                )
            )

            chunk_id += 1

            current_blocks = [block]
            current_heading_path = (
                block_heading_path
            )

            continue

        # --------------------------------------------------
        # Try adding block to current chunk
        # --------------------------------------------------
        candidate_blocks = (
            current_blocks + [block]
        )

        candidate_text = build_chunk_text(
            current_heading_path,
            candidate_blocks,
        )

        candidate_token_count = (
            count_tokens(candidate_text)
        )

        # --------------------------------------------------
        # Target size not reached yet
        # --------------------------------------------------
        if (
            candidate_token_count
            <= TARGET_CHUNK_TOKENS
        ):
            current_blocks.append(block)
            continue

        # --------------------------------------------------
        # Current chunk is ready.
        # --------------------------------------------------
        chunks.append(
            create_chunk(
                chunk_id,
                current_heading_path,
                current_blocks,
            )
        )

        chunk_id += 1

        current_blocks = [block]

    # --------------------------------------------------
    # Flush final chunk
    # --------------------------------------------------
    if current_blocks:
        chunks.append(
            create_chunk(
                chunk_id,
                current_heading_path,
                current_blocks,
            )
        )

    return chunks