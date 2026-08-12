# # from src.loader import load_pdf


# # pdf_path = "data/sample.pdf"

# # document = load_pdf(pdf_path)

# # print("Document successfully parsed.")
# # print(f"Document type: {type(document)}")

# # print("\n" + "=" * 80)
# # print("DOCUMENT AS MARKDOWN")
# # print("=" * 80)

# # markdown = document.export_to_markdown()

# # print(markdown)

# from src.loader import load_pdf


# pdf_path = "data/sample.pdf"

# document = load_pdf(pdf_path)

# print("Document parsed successfully.")
# print(f"Document type: {type(document)}")

# print("\n" + "=" * 80)
# print("DOCUMENT ITEMS")
# print("=" * 80)

# for item, level in document.iterate_items():
#     print(f"\nLEVEL: {level}")
#     print(f"TYPE: {type(item).__name__}")

#     if hasattr(item, "label"):
#         print(f"LABEL: {item.label}")

#     if hasattr(item, "text"):
#         print(f"TEXT: {item.text[:300]}")

#     if hasattr(item, "prov") and item.prov:
#         # print(f"PROVENANCE: {item.prov}")

from src.loader import load_pdf
from src.block_extractor import extract_blocks


pdf_path = "data/sample.pdf"

document = load_pdf(pdf_path)

blocks = extract_blocks(document)

print(f"Blocks extracted: {len(blocks)}")

for block in blocks[:30]:
    print("=" * 80)

    print(f"Block ID: {block['block_id']}")
    print(f"Type: {block['block_type']}")
    print(f"Page: {block['page_start']}")

    print("Heading path:")
    for heading in block["heading_path"]:
        print(f"  - {heading}")

    print("Text:")
    print(block["text"])