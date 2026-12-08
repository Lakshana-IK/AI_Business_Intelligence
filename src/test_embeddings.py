
from document_processor import extract_text_from_pdf, chunk_text
from embedding_generator import generate_embeddings

# Extract PDF text
pages = extract_text_from_pdf("data/raw/sample_business_report.pdf")

# Create chunks
chunks = chunk_text(pages)

print("Total chunks:", len(chunks))

# Generate embeddings
embeddings = generate_embeddings(chunks)

print("\nEmbeddings generated successfully!")
print("Embedding shape:", embeddings.shape)
print("First embedding:", embeddings[0][:10])
