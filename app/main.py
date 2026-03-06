from fastapi import FastAPI
from app.api import upload, chat, files
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database.db import init_db
import os


app = FastAPI(title="RAG Chatbot")

init_db()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/upload", tags=["Upload"])
app.include_router(chat.router, prefix="/chat", tags=["Chat"])
app.include_router(files.router, prefix="/files", tags=["Files"])

# Serve the frontend static files
WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web")
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")

@app.get("/")
def root():
    return FileResponse(os.path.join(WEB_DIR, "index.html"))