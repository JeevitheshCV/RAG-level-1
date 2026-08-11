from src.loader import load_pdf


pdf_path = "data/sample.pdf"

document = load_pdf(pdf_path)

print("Document successfully parsed.")
print(f"Document type: {type(document)}")

print("\n" + "=" * 80)
print("DOCUMENT AS MARKDOWN")
print("=" * 80)

markdown = document.export_to_markdown()

print(markdown)