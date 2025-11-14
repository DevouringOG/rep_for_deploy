from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.models import DreamRequest, DreamResponse
from src.gigachat_client import call_gigachat
from src.prompt_builder import build_prompt
from config import parse_config
import json
import re

settings = parse_config()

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
        
        # Extract JSON from response (handle markdown code blocks)
        json_text = response_text.strip()
        
        # Remove markdown code blocks if present
        if json_text.startswith("```"):
            # Extract content between ``` markers
            match = re.search(r'```(?:json)?\s*(\{.*\})\s*```', json_text, re.DOTALL)
            if match:
                json_text = match.group(1)
            else:
                # Try to find JSON object
                match = re.search(r'\{.*\}', json_text, re.DOTALL)
                if match:
                    json_text = match.group(0)
        
        # Parse JSON response
        try:
            parsed_response = json.loads(json_text)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=500, 
                detail="Failed to parse AI response as JSON"
            )
        
        # Validate required fields
        required_fields = ["summary", "interpretation", "recommendations"]
        missing_fields = [field for field in required_fields if field not in parsed_response]
        
        if missing_fields:
            raise HTTPException(
                status_code=500,
                detail=f"AI response missing required fields: {', '.join(missing_fields)}"
            )
        
        return DreamResponse(
            summary=parsed_response["summary"],
            interpretation=parsed_response["interpretation"],
            recommendations=parsed_response["recommendations"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to interpret dream: {str(e)}")


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}
