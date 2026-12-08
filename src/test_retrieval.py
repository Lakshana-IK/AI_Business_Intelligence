
from document_processor import extract_text_from_pdf, chunk_text
from embedding_generator import model, generate_embeddings
from vector_store import create_vector_store, search_similar_chunks

# Load PDF
pages = extract_text_from_pdf("data/raw/sample_business_report.pdf")

# Create chunks
chunks = chunk_text(pages)

# Generate embeddings
embeddings = generate_embeddings(chunks)

# Create FAISS index
index = create_vector_store(embeddings)

# Ask a question
question = "What was the company's annual revenue?"

# Retrieve relevant PDF content
results = search_similar_chunks(
    question,
    model,
    index,
    chunks
)

print("\nQuestion:", question)
print("\nRetrieved information:")

for result in results:
    print("\nPage:", result["page"])
    print("Distance:", result["distance"])
    print("Text:", result["text"])
