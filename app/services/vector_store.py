import faiss
import numpy as np
import os

INDEX_PATH = "app/vector_store/index.faiss"

# Create directory if not exists
os.makedirs("app/vector_store", exist_ok=True)

def create_or_load_index(dimension):
    if os.path.exists(INDEX_PATH):
        return faiss.read_index(INDEX_PATH)
    else:
        return faiss.IndexFlatL2(dimension)

def save_index(index):
    faiss.write_index(index, INDEX_PATH)