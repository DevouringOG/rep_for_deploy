import json
import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from config import parse_config
from src.database.engine import get_session
from src.database.repositories import DreamRepository, UserRepository
from src.gigachat_client import call_gigachat
from src.models import DreamRequest as GigaChatDreamRequest
from src.prompt_builder import build_prompt
from src.schemas import (
    DreamCreate,
    DreamListResponse,
    DreamResponse,
    DreamUpdate,
)

settings = parse_config()

router = APIRouter(prefix="/api/v1/dreams", tags=["dreams"])


@router.post("", response_model=DreamResponse, status_code=201)
async def create_dream(
    dream_data: DreamCreate,
    session: AsyncSession = Depends(get_session),
):
    """Create a new dream with AI interpretation"""
    # Check if user exists
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(dream_data.telegram_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Get user's previous dreams for pattern analysis (last 5)
    dream_repo = DreamRepository(session)
    previous_dreams_data, _ = await dream_repo.get_user_dreams(
        user.id, limit=5, offset=0
    )

    # Format previous dreams for context
    previous_dreams = []
    for prev_dream in previous_dreams_data:
        previous_dreams.append(
            {
                "dream_text": prev_dream.dream_text or "",
                "emotions": prev_dream.emotions or "",
                "life_themes": prev_dream.life_themes or "",
                "recurring": prev_dream.recurring or "",
            }
        )

    # Create dream request for GigaChat with proper context
    from src.models import DreamContext

    dream_context = DreamContext(
        emotions=dream_data.emotions,
        memorable_scene=dream_data.memorable_scene,
        recurring=dream_data.recurring,
        life_themes=(
            dream_data.life_themes.split(", ")
            if dream_data.life_themes
            else None
        ),
        most_memorable=dream_data.most_memorable,
        # Add personalization
        user_name=user.nickname,
        user_age=user.age,
        previous_dreams=previous_dreams if previous_dreams else None,
    )

    gigachat_request = GigaChatDreamRequest(
        dream_text=dream_data.dream_text,
        mode=dream_data.mode,
        context=dream_context,
    )

    # Get AI interpretation
    try:
        user_prompt = build_prompt(gigachat_request)
        response_text = await call_gigachat(
            system_prompt=settings.prompts.system_base,
            user_message=user_prompt,
        )

        # Extract JSON from response
        json_text = response_text.strip()
        if json_text.startswith("```"):
            match = re.search(
                r"```(?:json)?\s*(\{.*\})\s*```", json_text, re.DOTALL
            )
            if match:
                json_text = match.group(1)
            else:
                match = re.search(r"\{.*\}", json_text, re.DOTALL)
                if match:
                    json_text = match.group(0)

        parsed_response = json.loads(json_text)

        # Validate required fields (summary removed)
        required_fields = ["interpretation", "recommendations"]
        missing_fields = [
            field for field in required_fields if field not in parsed_response
        ]
        if missing_fields:
            raise HTTPException(
                status_code=500,
                detail=f"AI response missing required fields: {', '.join(missing_fields)}",
            )

    except HTTPException:
        raise
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Не удалось обработать ответ AI (некорректный JSON): {str(e)}",
        )
    except Exception as e:
        error_msg = str(e)
        if "timeout" in error_msg.lower():
            raise HTTPException(
                status_code=504,
                detail="AI сервис не успел обработать запрос. Попробуйте еще раз.",
            )
        raise HTTPException(
            status_code=500, detail=f"Ошибка при анализе сна: {error_msg}"
        )

    # Create dream in database with AI response (save as JSON strings)
    import json as json_module

    dream_repo = DreamRepository(session)
    dream = await dream_repo.create(
        user_id=user.id,
        dream_text=dream_data.dream_text,
        mode=dream_data.mode,
        emotions=dream_data.emotions,
        memorable_scene=dream_data.memorable_scene,
        recurring=dream_data.recurring,
        life_themes=dream_data.life_themes,
        most_memorable=dream_data.most_memorable,
        interpretation=json_module.dumps(
            parsed_response["interpretation"], ensure_ascii=False
        ),
        recommendations=json_module.dumps(
            parsed_response["recommendations"], ensure_ascii=False
        ),
    )

    return dream


@router.get("/{dream_id}", response_model=DreamResponse)
async def get_dream(
    dream_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get dream by ID"""
    repo = DreamRepository(session)
    dream = await repo.get_by_id(dream_id)

    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")

    return dream


@router.get("/user/{telegram_id}", response_model=DreamListResponse)
async def get_user_dreams(
    telegram_id: int,
    limit: int = 10,
    offset: int = 0,
    session: AsyncSession = Depends(get_session),
):
    """Get user's dreams with pagination"""
    # Check if user exists
    user_repo = UserRepository(session)
    user = await user_repo.get_by_telegram_id(telegram_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    repo = DreamRepository(session)
    dreams, total = await repo.get_user_dreams(
        user.id, limit=limit, offset=offset
    )

    return DreamListResponse(
        dreams=dreams,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.patch("/{dream_id}", response_model=DreamResponse)
async def update_dream(
    dream_id: int,
    dream_data: DreamUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update dream (e.g., reanalyze with different mode)"""
    repo = DreamRepository(session)

    # Check if dream exists
    dream = await repo.get_by_id(dream_id)
    if not dream:
        raise HTTPException(status_code=404, detail="Dream not found")

    # If mode changed, reanalyze
    if dream_data.mode and dream_data.mode != dream.mode:
        gigachat_request = GigaChatDreamRequest(
            dream_text=dream.dream_text,
            mode=dream_data.mode,
            emotions=dream.emotions,
            memorable_scene=dream.memorable_scene,
            recurring=dream.recurring,
            life_themes=(
                dream.life_themes.split(", ") if dream.life_themes else None
            ),
            most_memorable=dream.most_memorable,
        )

        try:
            user_prompt = build_prompt(gigachat_request)
            response_text = await call_gigachat(
                system_prompt=settings.prompts.system_base,
                user_message=user_prompt,
            )

            # Extract JSON
            json_text = response_text.strip()
            if json_text.startswith("```"):
                match = re.search(
                    r"```(?:json)?\s*(\{.*\})\s*```", json_text, re.DOTALL
                )
                if match:
                    json_text = match.group(1)
                else:
                    match = re.search(r"\{.*\}", json_text, re.DOTALL)
                    if match:
                        json_text = match.group(0)

            parsed_response = json.loads(json_text)

            # Update with new analysis
            update_data = {
                "mode": dream_data.mode,
                "interpretation": parsed_response.get("interpretation"),
                "recommendations": parsed_response.get("recommendations"),
            }
        except Exception as e:
            raise HTTPException(
                status_code=500, detail=f"Failed to reanalyze dream: {str(e)}"
            )
    else:
        # Just update provided fields
        update_data = dream_data.model_dump(exclude_unset=True)

    updated_dream = await repo.update(dream_id, **update_data)
    return updated_dream


@router.delete("/{dream_id}", status_code=204)
async def delete_dream(
    dream_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Delete dream"""
    repo = DreamRepository(session)
    deleted = await repo.delete(dream_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Dream not found")

    return None
