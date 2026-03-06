from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
import os
import numpy as np
import json

from app.services.file_processor import process_file
from app.services.chunker import chunk_text
from app.services.embedder import embed_texts
from app.services.vector_store import create_or_load_index, save_index
from app.database.db import get_connection

router = APIRouter()

UPLOAD_DIR = "app/uploads"
VECTOR_DIR = "app/vector_store"
CHUNK_IDS_PATH = os.path.join(VECTOR_DIR, "chunk_ids.json")


@router.post("/")
async def upload_file(file: UploadFile = File(...)):
    try:
        # 1️⃣ Ensure directories exist
        os.makedirs(UPLOAD_DIR, exist_ok=True)
        os.makedirs(VECTOR_DIR, exist_ok=True)

        # 2️⃣ Save uploaded file
        file_path = os.path.join(UPLOAD_DIR, file.filename)

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 3️⃣ Extract text
        extracted_text = process_file(file_path)

        if not extracted_text.strip():
            raise Exception("No text extracted from file.")

        # 4️⃣ Chunk text
        chunks = chunk_text(extracted_text)

        if not chunks:
            raise Exception("Chunking failed. No chunks created.")

        # 5️⃣ Store chunks in SQLite and capture their IDs
        conn = get_connection()
        cursor = conn.cursor()

        new_chunk_ids = []
        for chunk in chunks:
            cursor.execute(
                "INSERT INTO chunks (file_name, content) VALUES (?, ?)",
                (file.filename, chunk)
            )
            new_chunk_ids.append(cursor.lastrowid)

        conn.commit()
        conn.close()

        # 6️⃣ Generate embeddings
        embeddings = embed_texts(chunks)
        dimension = embeddings.shape[1]

        # 7️⃣ Load or create FAISS index
        index = create_or_load_index(dimension)

        # 8️⃣ Load existing chunk ID mapping
        existing_chunk_ids = []
        if os.path.exists(CHUNK_IDS_PATH):
            with open(CHUNK_IDS_PATH, "r") as f:
                existing_chunk_ids = json.load(f)

        # 9️⃣ Add embeddings to FAISS
        index.add(np.array(embeddings))

        # 🔟 Save updated chunk ID mapping
        existing_chunk_ids.extend(new_chunk_ids)
        with open(CHUNK_IDS_PATH, "w") as f:
            json.dump(existing_chunk_ids, f)

        # 1️⃣1️⃣ Save FAISS index
        save_index(index)

        return {
            "filename": file.filename,
            "status": "uploaded_and_indexed",
            "total_chunks_added": len(chunks),
            "message": f"'{file.filename}' processed and indexed successfully! ({len(chunks)} chunks created)"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
