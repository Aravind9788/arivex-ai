import re
from typing import List


def chunk_text(text: str, chunk_size: int = 300, overlap: int = 80) -> List[str]:
    """
    Splits text into smaller chunks with overlap for better retrieval accuracy.
    Uses paragraph and sentence boundaries to keep context intact.
    Smaller chunks = more precise retrieval.
    """

    # Clean up text
    text = re.sub(r'\n{3,}', '\n\n', text.strip())

    # First split by paragraphs (double newlines)
    paragraphs = re.split(r'\n\n+', text)

    chunks = []

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        # If paragraph fits in one chunk, keep it whole
        if len(paragraph) <= chunk_size:
            chunks.append(paragraph)
        else:
            # Split long paragraphs by sentences
            sentences = re.split(r'(?<=[.!?])\s+', paragraph)
            current_chunk = ""

            for sentence in sentences:
                if len(current_chunk) + len(sentence) + 1 > chunk_size and current_chunk:
                    chunks.append(current_chunk.strip())
                    # Overlap: keep last sentence(s) for context
                    overlap_sentences = current_chunk.split('. ')
                    keep = max(1, len(overlap_sentences) // 3)
                    current_chunk = '. '.join(overlap_sentences[-keep:]) + " " + sentence
                else:
                    current_chunk += (" " + sentence) if current_chunk else sentence

            if current_chunk.strip():
                chunks.append(current_chunk.strip())

    # Fallback for text without paragraphs/sentences
    if not chunks and text.strip():
        start = 0
        while start < len(text):
            end = start + chunk_size
            chunks.append(text[start:end].strip())
            start += chunk_size - overlap

    # Remove very short chunks (noise)
    chunks = [c for c in chunks if len(c) > 20]

    return chunks