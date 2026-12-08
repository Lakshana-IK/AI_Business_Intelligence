
from document_processor import extract_text_from_pdf, chunk_text
from embedding_generator import generate_embeddings
from vector_store import create_vector_store
from rag_chatbot import answer_question


def process_pdf(pdf_path):

    print("Processing uploaded PDF...")

    # Extract text from PDF
    pages = extract_text_from_pdf(pdf_path)

    # Split text into chunks
    chunks = chunk_text(pages)

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Create FAISS vector database
    index = create_vector_store(embeddings)

    print("PDF processing completed!")

    return index, chunks


def ask_pdf_question(question, index, chunks):

    # Generate an answer using RAG
    answer = answer_question(question, index, chunks)

    return answer
