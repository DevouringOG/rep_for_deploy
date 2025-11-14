from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.models import DreamRequest, DreamResponse
from src.gigachat_client import call_gigachat
from src.prompt_builder import build_prompt
from config import settings

app = FastAPI(
    title="DreamBook AI",
    description="Dream interpretation API powered by GigaChat",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/v1/interpret-dream", response_model=DreamResponse)
async def interpret_dream(request: DreamRequest):
    """Interpret a dream using GigaChat AI"""
    try:
        user_prompt = build_prompt(request)
        
        response_text = await call_gigachat(
            system_prompt=settings.prompts.system_base,
            user_message=user_prompt,
        )
        
        return DreamResponse(message=response_text)
    
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to interpret dream")


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}
