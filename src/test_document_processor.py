
from document_processor import extract_text_from_pdf, chunk_text

pdf_path = "data/raw/sample-business-report.pdf"

# Step 1: Extract PDF text
pages = extract_text_from_pdf(pdf_path)

print("Total PDF pages:", len(pages))

# Step 2: Split extracted text into chunks
chunks = chunk_text(pages)

print("Total chunks created:", len(chunks))

# Step 3: Display first 3 chunks
for i, chunk in enumerate(chunks[:3], start=1):

    print(f"\nChunk {i}")
    print("Page:", chunk["page"])
    print("Text:", chunk["text"][:200])
