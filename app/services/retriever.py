import faiss
import numpy as np
import os
import json
from app.services.embedder import embed_texts
from app.database.db import get_connection

INDEX_PATH = "app/vector_store/index.faiss"
CHUNK_IDS_PATH = "app/vector_store/chunk_ids.json"


def retrieve_similar_chunks(query: str, top_k: int = 15):
    """
    Retrieve similar chunks with re-ranking and deduplication.
    Handles multi-file scenarios by ensuring diverse source coverage.
    """

    if not os.path.exists(INDEX_PATH):
        raise Exception("Vector index not found. Upload documents first.")

    if not os.path.exists(CHUNK_IDS_PATH):
        raise Exception("Chunk ID mapping not found. Upload documents first.")

    # Load FAISS index
    index = faiss.read_index(INDEX_PATH)

    # Load chunk ID mapping
    with open(CHUNK_IDS_PATH, "r") as f:
        chunk_ids = json.load(f)

    # Embed query
    query_embedding = embed_texts([query])

    # Fetch more candidates for better re-ranking
    actual_k = min(top_k, index.ntotal)
    if actual_k == 0:
        return []

    distances, indices = index.search(np.array(query_embedding), actual_k)

    conn = get_connection()
    cursor = conn.cursor()

    candidates = []
    query_lower = query.lower()
    query_words = set(w for w in query_lower.split() if len(w) > 2)  # skip tiny words
    seen_content = set()  # for deduplication

    for i, faiss_idx in enumerate(indices[0]):
        faiss_idx = int(faiss_idx)

        if faiss_idx < 0 or faiss_idx >= len(chunk_ids):
            continue

        db_id = chunk_ids[faiss_idx]

        cursor.execute(
            "SELECT content, file_name FROM chunks WHERE id = ?",
            (db_id,)
        )

        result = cursor.fetchone()
        if not result:
            continue

        content = result[0]
        file_name = result[1]

        # Skip near-duplicate chunks
        content_key = content[:100].lower().strip()
        if content_key in seen_content:
            continue
        seen_content.add(content_key)

        content_lower = content.lower()

        # Semantic score (lower distance = better)
        semantic_score = 1.0 / (1.0 + float(distances[0][i]))

        # Keyword overlap score
        content_words = set(content_lower.split())
        keyword_overlap = len(query_words & content_words) / max(len(query_words), 1)

        # Exact phrase bonus
        phrase_bonus = 0.3 if query_lower in content_lower else 0.0

        # Combined score
        final_score = (semantic_score * 0.5) + (keyword_overlap * 0.3) + phrase_bonus

        candidates.append({
            "content": content,
            "file_name": file_name,
            "score": final_score
        })

    conn.close()

    # Sort by score
    candidates.sort(key=lambda x: x["score"], reverse=True)

    # Smart selection: ensure we get chunks from relevant files, not just one
    selected = []
    file_counts = {}
    max_per_file = 5  # limit chunks from any single file

    for c in candidates:
        fname = c["file_name"]
        file_counts[fname] = file_counts.get(fname, 0)

        if file_counts[fname] < max_per_file:
            selected.append({"content": c["content"], "file_name": c["file_name"]})
            file_counts[fname] += 1

        if len(selected) >= 8:
            break

    # Fallback: if we got very few results, lower the threshold
    if len(selected) < 3 and len(candidates) > len(selected):
        for c in candidates:
            if {"content": c["content"], "file_name": c["file_name"]} not in selected:
                selected.append({"content": c["content"], "file_name": c["file_name"]})
            if len(selected) >= 5:
                break

    return selected