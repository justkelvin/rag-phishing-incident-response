def retrieve_context(query, collection, embedding_model, top_k=3):
    """
    Retrieve top-k chunks from Chroma using dense vector similarity.
    """
    query_embedding = embedding_model.encode(
        [query],
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    retrieved_items = []

    for i in range(len(results["documents"][0])):
        metadata = results["metadatas"][0][i]

        retrieved_items.append({
            "rank": i + 1,
            "chunk_id": results["ids"][0][i],
            "distance": results["distances"][0][i],
            "source_id": metadata["source_id"],
            "title": metadata["title"],
            "organization": metadata["organization"],
            "url": metadata["url"],
            "chunk_index": metadata["chunk_index"],
            "text": results["documents"][0][i],
        })

    return retrieved_items
