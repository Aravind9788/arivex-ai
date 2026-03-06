from fastapi import APIRouter, HTTPException
import os
import json
import numpy as np

from app.database.db import get_connection
from app.services.embedder import embed_texts
from app.services.vector_store import save_index
import faiss

router = APIRouter()

UPLOAD_DIR = "app/uploads"
VECTOR_DIR = "app/vector_store"
INDEX_PATH = os.path.join(VECTOR_DIR, "index.faiss")
CHUNK_IDS_PATH = os.path.join(VECTOR_DIR, "chunk_ids.json")


@router.get("/")
async def list_files():
    """List all uploaded files with their chunk count."""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT file_name, COUNT(*) as chunk_count
            FROM chunks
            GROUP BY file_name
            ORDER BY file_name
        """)

        files = []
        for row in cursor.fetchall():
            file_path = os.path.join(UPLOAD_DIR, row[0])
            file_size = os.path.getsize(file_path) if os.path.exists(file_path) else 0

            # Get file extension for type
            ext = os.path.splitext(row[0])[1].lower()

            files.append({
                "name": row[0],
                "chunks": row[1],
                "size": file_size,
                "type": ext.replace(".", "").upper()
            })

        conn.close()

        return {"files": files, "total": len(files)}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{filename}")
async def delete_file(filename: str):
    """Delete a file and rebuild the FAISS index without it."""
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Check if file exists in DB
        cursor.execute("SELECT COUNT(*) FROM chunks WHERE file_name = ?", (filename,))
        count = cursor.fetchone()[0]

        if count == 0:
            conn.close()
            raise HTTPException(status_code=404, detail=f"File '{filename}' not found.")

        # Delete chunks from SQLite
        cursor.execute("DELETE FROM chunks WHERE file_name = ?", (filename,))
        conn.commit()

        # Delete physical file
        file_path = os.path.join(UPLOAD_DIR, filename)
        if os.path.exists(file_path):
            os.remove(file_path)

        # Rebuild FAISS index from remaining chunks
        cursor.execute("SELECT id, content FROM chunks ORDER BY id")
        remaining = cursor.fetchall()
        conn.close()

        if remaining:
            chunk_ids = [row[0] for row in remaining]
            texts = [row[1] for row in remaining]

            embeddings = embed_texts(texts)
            dimension = embeddings.shape[1]

            new_index = faiss.IndexFlatL2(dimension)
            new_index.add(np.array(embeddings))

            save_index(new_index)

            with open(CHUNK_IDS_PATH, "w") as f:
                json.dump(chunk_ids, f)
        else:
            # No remaining chunks — delete index files
            if os.path.exists(INDEX_PATH):
                os.remove(INDEX_PATH)
            if os.path.exists(CHUNK_IDS_PATH):
                os.remove(CHUNK_IDS_PATH)

        return {
            "message": f"'{filename}' deleted successfully.",
            "remaining_files": count
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
