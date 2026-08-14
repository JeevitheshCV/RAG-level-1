import re
import unicodedata

from docling_core.types.doc import (
    SectionHeaderItem,
    TextItem,
    ListItem,
    TableItem,
)


def _get_pages(item):
    """
    Return the first and last page associated with a Docling item.
    """

    provenance = getattr(item, "prov", None)

    if not provenance:
        return None, None

    pages = [prov.page_no for prov in provenance]

    return min(pages), max(pages)


def _normalize_text(text: str) -> str:
    """
    Normalize regular prose text.
    """

    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)

    # Collapse unusual/repeated whitespace into single spaces.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _normalize_table_text(text: str) -> str:
    """
    Normalize table text while preserving line/row boundaries.
    """

    if not text:
        return ""

    text = unicodedata.normalize("NFKC", text)

    lines = []

    for line in text.splitlines():
        # Normalize spaces inside each row,
        # but do not destroy the row boundaries.
        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            lines.append(line)

    return "\n".join(lines)


def _is_noise(text: str) -> bool:
    """
    Detect empty strings and obvious PDF extraction artifacts.
    """

    text = _normalize_text(text)

    if not text:
        return True

    if text.startswith("--``"):
        return True

    return False


def _is_furniture(text: str) -> bool:
    """
    Detect obvious repeated document furniture
    that should not become semantic headings.
    """

    furniture_patterns = [
        r"^ISO/IEC 27001:2022\(E\)$",
        r"^©\s*ISO/IEC\s*2022$",
    ]

    return any(
        re.match(pattern, text, flags=re.IGNORECASE)
        for pattern in furniture_patterns
    )


def _table_to_text(table: TableItem, document) -> str:
    """
    Convert a Docling table into CSV-like readable text.
    """

    dataframe = table.export_to_dataframe(doc=document)

    if dataframe.empty:
        return ""

    return dataframe.to_csv(index=False)


def extract_blocks(document):
    """
    Convert Docling-specific document items into
    our normalized RAG block representation.
    """

    blocks = []

    heading_stack = []

    block_id = 0

    for item, level in document.iterate_items():

        # --------------------------------------------------
        # Section headings
        # --------------------------------------------------
        if isinstance(item, SectionHeaderItem):
            heading_text = _normalize_text(item.text)

            if _is_noise(heading_text):
                continue

            if _is_furniture(heading_text):
                continue

            # Maintain document hierarchy.
            while len(heading_stack) >= level:
                heading_stack.pop()

            heading_stack.append(heading_text)

            continue

        # --------------------------------------------------
        # Paragraphs and list items
        # --------------------------------------------------
        if isinstance(item, (TextItem, ListItem)):
            text = _normalize_text(item.text)

            if _is_noise(text):
                continue

            page_start, page_end = _get_pages(item)

            block_type = (
                "list_item"
                if isinstance(item, ListItem)
                else "paragraph"
            )

            blocks.append(
                {
                    "block_id": block_id,
                    "block_type": block_type,
                    "text": text,
                    "page_start": page_start,
                    "page_end": page_end,
                    "heading_path": heading_stack.copy(),
                }
            )

            block_id += 1

            continue

        # --------------------------------------------------
        # Tables
        # --------------------------------------------------
        if isinstance(item, TableItem):
            table_text = _table_to_text(item, document)

            table_text = _normalize_table_text(table_text)

            if _is_noise(table_text):
                continue

            page_start, page_end = _get_pages(item)

            blocks.append(
                {
                    "block_id": block_id,
                    "block_type": "table",
                    "text": table_text,
                    "page_start": page_start,
                    "page_end": page_end,
                    "heading_path": heading_stack.copy(),
                }
            )

            block_id += 1

    return blocks