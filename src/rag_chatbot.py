
import ollama
import embedding_generator

from vector_store import search_similar_chunks


def answer_question(question, index, chunks):

    print("Searching PDF for relevant information...")

    # Step 1: Validate the question
    if not question or not question.strip():
        return "Please enter a question about the uploaded PDF."

    if index is None or not chunks:
        return "No PDF document has been processed. Please upload a PDF first."

    # Step 2: Retrieve relevant PDF chunks
    results = search_similar_chunks(
        question,
        embedding_generator.model,
        index,
        chunks,
        top_k=5
    )

    if not results:
        return "I could not find relevant information in the uploaded PDF."

    print(f"Retrieved {len(results)} relevant PDF chunks.")

    # Step 3: Prepare document context and page references
    context_parts = []
    source_pages = set()

    for item in results:

        page_number = item.get("page", "Unknown")
        text = item.get("text", "")

        if text.strip():

            context_parts.append(
                f"Page {page_number}:\n{text}"
            )

            if page_number != "Unknown":
                source_pages.add(page_number)

    context = "\n\n".join(context_parts)

    if not context.strip():
        return "No readable text was retrieved from the PDF."

    # Step 4: Prepare source page information
    sorted_pages = sorted(
        source_pages,
        key=lambda page: (
            not isinstance(page, (int, float)),
            page
        )
    )

    if sorted_pages:
        source_reference = ", ".join(
            str(page) for page in sorted_pages
        )
    else:
        source_reference = "Page numbers unavailable"

    print("PDF retrieval completed!")
    print("Loading Llama model...")

    # Step 5: Generate a grounded answer
    response = ollama.chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": """
You are a careful business document analysis assistant.

Answer the user's question using ONLY the supplied PDF context.

IMPORTANT RULES:

1. Never invent facts, numbers, dates or company information.
2. If the context does not contain the answer, clearly say:
   "The uploaded document does not provide this information."
3. Do not use outside knowledge to fill missing information.
4. Keep the answer clear and easy to understand.
5. If the context contains relevant figures, reproduce them accurately.
6. Distinguish facts from explanations or interpretations.
7. Do not claim that the entire PDF was searched if only retrieved
   sections were provided.
8. Do not invent page numbers or citations.
"""
            },
            {
                "role": "user",
                "content": (
                    f"PDF context:\n{context}\n\n"
                    f"User question: {question}\n\n"
                    "Answer using only the supplied PDF context."
                )
            }
        ],
        options={
            "num_ctx": 1536,
            "num_predict": 250,
            "temperature": 0.1
        }
    )

    # Step 6: Extract AI answer
    ai_answer = response["message"]["content"].strip()

    # Step 7: Attach retrieved source pages
    final_answer = (
        f"{ai_answer}\n\n"
        f"Source pages retrieved: {source_reference}"
    )

    print("RAG answer generated successfully!")

    return final_answer
