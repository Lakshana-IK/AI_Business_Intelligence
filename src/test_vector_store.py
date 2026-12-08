
from document_processor import extract_text_from_pdf, chunk_text
from embedding_generator import generate_embeddings
from vector_store import create_vector_store

# Extract PDF text
pages = extract_text_from_pdf("data/raw/sample_business_report.pdf")

# Split text into chunks
chunks = chunk_text(pages)

# Generate embeddings
embeddings = generate_embeddings(chunks)

# Create FAISS vector database
index = create_vector_store(embeddings)