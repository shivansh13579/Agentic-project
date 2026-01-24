
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.threads import router as threads_router
from app.api.routes.chat import router as chat_router
from app.api.routes.websocket import router as ws_router
from app.api.routes.auth import router as auth_router
from app.api.routes.documents import router as documents_router
from app.db.database import init_db
from dotenv import load_dotenv
import os
from app.core.lifespan import lifespan

load_dotenv()


app = FastAPI(
    title="LangGraph Chat API",
    description="Chatbot with LangGraph and OpenAI",
    version="1.0.0",
    lifespan=lifespan
)

init_db()

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", 
    "http://localhost:5174,http://localhost:3000,http://localhost:5173"
).split(",")

print(f"🔧 Allowed CORS origins: {ALLOWED_ORIGINS}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "Accept",
        "Origin",
        "X-Requested-With",
        "Access-Control-Allow-Headers",
        "Access-Control-Allow-Origin",
    ],
    expose_headers=["Content-Disposition"],
)

app.include_router(auth_router,prefix="/api/v1/auth",tags=["Auth"])
app.include_router(threads_router,prefix="/api/v1/threads", tags=["Threads"])
app.include_router(chat_router, prefix="/api/v1/chat", tags=["Chat"])
app.include_router(ws_router,prefix="/api/v1/websocket",tags=["web"])
app.include_router(documents_router,prefix="/api/v1/documents",tags=["Documents"])


@app.get("/")
def root():
      return {
        "message": "LangGraph RAG Backend API",
        "available_endpoints": {
            "home": "/",
            "health": "/health",
            "threads": "/api/v1/threads/",
             "documents": "/api/v1/documents",
            "swagger_docs": "/docs",
            "redoc": "/redoc"
        }
    }

@app.get("/health")
def health():
    return {"status": "healthy"}