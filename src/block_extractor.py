from docling_core.types.doc import (
    SectionHeaderItem,
    TextItem,
    ListItem,
    TableItem,
)


def _get_page(item):
    if not getattr(item, "prov", None):
        return None

    return item.prov[0].page_no


def _is_noise(text: str) -> bool:
    if not text:
        return True

    cleaned = text.strip()

    if not cleaned:
        return True

    if cleaned.startswith("--``"):
        return True

    return False


def extract_blocks(document):
    blocks = []

    heading_stack = []

    block_id = 0

    for item, level in document.iterate_items():

        # -----------------------------
        # 1. Section headings
        # -----------------------------
        if isinstance(item, SectionHeaderItem):
            heading_text = item.text.strip()

            if not heading_text:
                continue

            while len(heading_stack) >= level:
                heading_stack.pop()

            heading_stack.append(heading_text)

            continue

        # -----------------------------
        # 2. Normal text / list items
        # -----------------------------
        if isinstance(item, (TextItem, ListItem)):
            text = item.text.strip()

            if _is_noise(text):
                continue

            block_type = (
                "list_item"
                if isinstance(item, ListItem)
                else "paragraph"
            )

            page = _get_page(item)

            blocks.append(
                {
                    "block_id": block_id,
                    "block_type": block_type,
                    "text": text,
                    "page_start": page,
                    "page_end": page,
                    "heading_path": heading_stack.copy(),
                }
            )

            block_id += 1

            continue

        # -----------------------------
        # 3. Tables
        # -----------------------------
        if isinstance(item, TableItem):
            page = _get_page(item)

            blocks.append(
                {
                    "block_id": block_id,
                    "block_type": "table",
                    "text": "[TABLE]",
                    "page_start": page,
                    "page_end": page,
                    "heading_path": heading_stack.copy(),
                }
            )

            block_id += 1

    return blocks