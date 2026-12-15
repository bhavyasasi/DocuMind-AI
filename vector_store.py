
import faiss
import numpy as np


def create_faiss_index(embeddings):

    # Convert embeddings into NumPy array
    vectors = np.array(embeddings, dtype="float32")

    # Normalize vectors
    faiss.normalize_L2(vectors)

    # Create FAISS index
    dimension = vectors.shape[1]
    index = faiss.IndexFlatIP(dimension)

    # Store vectors in FAISS
    index.add(vectors)

    return index

def search_similar_chunks(index, query_embedding, chunks, top_k=3):

    import numpy as np
    import faiss

    # Convert question embedding into NumPy array
    query_vector = np.array(
        [query_embedding],
        dtype="float32"
    )

    # Normalize question vector
    faiss.normalize_L2(query_vector)

    # Search for similar vectors
    distances, indices = index.search(query_vector, top_k)

    # Get matching PDF chunks
    results = []

    for i in indices[0]:
        if i != -1:
            results.append(chunks[i])

    return results
