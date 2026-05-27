from sentence_transformers import SentenceTransformer


def load_embedding_model(model_name):
    """Load sentence-transformer embedding model."""
    return SentenceTransformer(model_name)


def embed_texts(model, texts, batch_size=32):
    """Create normalized embeddings for text list."""
    return model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        normalize_embeddings=True
    )
