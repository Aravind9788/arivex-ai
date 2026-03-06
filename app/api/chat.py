from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.retriever import retrieve_similar_chunks
from app.services.llm_engine import generate_response

router = APIRouter()


class ChatRequest(BaseModel):
    query: str


@router.post("/")
async def chat(request: ChatRequest):
    try:
        query = request.query
        retrieved = retrieve_similar_chunks(query)

        if not retrieved:
            return {
                "query": query,
                "answer": "I don't have enough information to answer this. Please upload relevant documents first.",
                "sources": []
            }

        # Build context without chunk labels (LLM should not reference them)
        context_parts = []
        source_files = set()
        for item in retrieved:
            context_parts.append(item['content'])
            source_files.add(item['file_name'])

        context = "\n\n---\n\n".join(context_parts)

        # Check if multiple files are involved
        multi_file = len(source_files) > 1

        prompt = f"""You are a precise question-answering assistant. Answer the user's question using ONLY the information provided in the context below.

RULES:
1. Answer ONLY using facts from the context. Do NOT add any outside knowledge.
2. Give a direct, clear answer. Do NOT mention chunks, documents, filenames, or sources in your answer.
3. If the answer is clearly found in the context, state it confidently.
4. If the context contains partial or unclear information, give the best answer you can and note what is unclear.
5. If the context does NOT contain the answer at all, say: "This information is not available in the uploaded documents."
6. Use specific details like names, numbers, and dates exactly as they appear.
7. Keep answers concise and well-structured.
8. NEVER say things like "according to the document" or "based on the provided context" — just give the answer directly.

CONTEXT:
{context}

QUESTION: {query}

ANSWER:"""

        answer = generate_response(prompt)

        return {
            "query": query,
            "answer": answer,
            "sources": list(source_files)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))