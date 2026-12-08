
from document_processor import extract_text_from_pdf, chunk_text
from embedding_generator import generate_embeddings
from vector_store import create_vector_store
from rag_chatbot import answer_question

# Step 1: Load PDF
print("Loading PDF...")
pages = extract_text_from_pdf("data/raw/sample_business_report.pdf")

# Step 2: Create chunks
chunks = chunk_text(pages)

# Step 3: Generate embeddings
print("Generating embeddings...")
embeddings = generate_embeddings(chunks)

# Step 4: Create FAISS vector database
index = create_vector_store(embeddings)

print("\nRAG CHATBOT READY!")
print("Ask questions about your PDF.")
print("Type 'exit' to stop.\n")

# Step 5: Interactive question loop
while True:

    question = input("You: ")

    if question.lower().strip() == "exit":
        print("Chatbot closed. Goodbye!")
        break

    if not question.strip():
        print("Please enter a question.")
        continue

    print("\nAI is thinking...")

    try:
        answer = answer_question(question, index, chunks)
        print("\nAI:", answer, "\n")

    except Exception as error:
        print("\nError:", error, "\n")
