
import faiss
import numpy as np


def create_vector_store(embeddings):

    # Step 1: Convert embeddings into float32 format
    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    # Step 2: Validate embeddings
    if embeddings.ndim != 2 or embeddings.shape[0] == 0:
        raise ValueError(
            "Embeddings must be a non-empty 2D array."
        )

    if not np.isfinite(embeddings).all():
        raise ValueError(
            "Embeddings contain invalid numerical values."
        )

    # Step 3: Get embedding dimensions
    dimension = embeddings.shape[1]

    # Step 4: Normalize embeddings
    faiss.normalize_L2(embeddings)

    # Step 5: Create cosine-similarity index
    index = faiss.IndexFlatIP(dimension)

    # Step 6: Store embeddings
    index.add(embeddings)

    print("FAISS vector database created!")
    print("Similarity method: Cosine similarity")
    print("Total vectors stored:", index.ntotal)

    return index


def search_similar_chunks(
    query,
    model,
    index,
    chunks,
    top_k=5,
    min_similarity=0.20
):

    # Step 1: Validate input
    if not query or not query.strip():
        return []

    if index is None or not chunks or index.ntotal == 0:
        return []

    if index.ntotal != len(chunks):
        raise ValueError(
            "The number of FAISS vectors does not match "
            "the number of document chunks."
        )

    # Step 2: Generate query embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).astype("float32")

    # Step 3: Validate query embedding
    if query_embedding.ndim != 2:
        raise ValueError("Invalid query embedding dimensions.")

    if not np.isfinite(query_embedding).all():
        raise ValueError("Query embedding contains invalid values.")

    # Step 4: Normalize query embedding
    faiss.normalize_L2(query_embedding)

    # Step 5: Search FAISS
    search_count = min(top_k * 3, index.ntotal)

    similarities, indices = index.search(
        query_embedding,
        search_count
    )

    results = []
    used_pages = set()

    # Step 6: Select relevant chunks
    for rank, chunk_index in enumerate(indices[0]):

        if chunk_index == -1:
            continue

        similarity = float(similarities[0][rank])

        # Ignore chunks below the relevance threshold
        if similarity < min_similarity:
            continue

        chunk = chunks[chunk_index]

        page = chunk.get("page", "Unknown")
        text = chunk.get("text", "")

        if not text.strip():
            continue

        # Avoid selecting multiple chunks from the same page
        if page in used_pages:
            continue

        used_pages.add(page)

        results.append({
            "text": text,
            "page": page,
            "similarity": similarity
        })

        if len(results) >= top_k:
            break

    print("Relevant chunks retrieved:", len(results))

    return results
