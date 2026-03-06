from sentence_transformers import SentenceTransformer

# Use a stronger embedding model for better accuracy
# bge-base provides better semantic understanding than bge-small
model = SentenceTransformer("BAAI/bge-base-en-v1.5")


def embed_texts(texts: list):
    """
    Convert list of text chunks into embeddings.
    Uses instruction prefix for better retrieval quality.
    """
    # BGE models work better with instruction prefix for queries
    embeddings = model.encode(texts, normalize_embeddings=True)
    return embeddings