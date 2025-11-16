import json
import re
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from config import parse_config
from src.database.engine import init_db
from src.gigachat_client import call_gigachat
from src.models import DreamRequest, DreamResponse
from src.prompt_builder import build_prompt
from src.routers import dreams_router, speech_router, users_router

settings = parse_config()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup"""
    await init_db()
    yield


app = FastAPI(
    title="DreamBook AI",
    description="Dream interpretation API powered by GigaChat",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(users_router)
app.include_router(dreams_router)
app.include_router(speech_router)


@app.post("/api/v1/interpret-dream", response_model=DreamResponse)
async def interpret_dream(request: DreamRequest):
    """Interpret a dream using GigaChat AI"""
    try:
        user_prompt = build_prompt(request)

        response_text = await call_gigachat(
            system_prompt=settings.prompts.system_base,
            user_message=user_prompt,
        )

        # Extract JSON from response (handle markdown code blocks)
        json_text = response_text.strip()

        # Remove markdown code blocks if present
        if json_text.startswith("```"):
            # Extract content between ``` markers
            match = re.search(
                r"```(?:json)?\s*(\{.*\})\s*```", json_text, re.DOTALL
            )
            if match:
                json_text = match.group(1)
            else:
                # Try to find JSON object
                match = re.search(r"\{.*\}", json_text, re.DOTALL)
                if match:
                    json_text = match.group(0)

        # Parse JSON response
        try:
            parsed_response = json.loads(json_text)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500, detail="Failed to parse AI response as JSON"
            )

        # Validate structure using Pydantic
        try:
            from src.models import (
                InterpretationStructure,
                RecommendationsStructure,
            )

            interpretation_data = InterpretationStructure(
                **parsed_response["interpretation"]
            )
            recommendations_data = RecommendationsStructure(
                **parsed_response["recommendations"]
            )

            return DreamResponse(
                interpretation=interpretation_data,
                recommendations=recommendations_data,
            )
        except (KeyError, TypeError, ValidationError) as e:
            raise HTTPException(
                status_code=500,
                detail=f"AI response has invalid structure: {str(e)}",
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to interpret dream: {str(e)}"
        )


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}
