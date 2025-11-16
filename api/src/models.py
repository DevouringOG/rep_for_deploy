from typing import Optional

from pydantic import BaseModel, Field, field_validator


class DreamContext(BaseModel):
    """Additional context for dream interpretation"""

    emotions: Optional[str] = Field(None, max_length=1000)
    memorable_scene: Optional[str] = Field(None, max_length=1000)
    recurring: Optional[str] = Field(None, max_length=1000)
    life_themes: Optional[list[str]] = None
    most_memorable: Optional[str] = Field(None, max_length=1000)

    # Personalization fields
    user_name: Optional[str] = Field(
        None, max_length=100, description="User's name for personalization"
    )
    user_age: Optional[int] = Field(None, description="User's age for context")
    previous_dreams: Optional[list[dict]] = Field(
        None, description="Previous dreams for pattern analysis"
    )

    @field_validator(
        "emotions", "memorable_scene", "recurring", "most_memorable"
    )
    @classmethod
    def clean_string(cls, v: Optional[str]) -> Optional[str]:
        """Remove empty strings"""
        if v and v.strip():
            return v.strip()
        return None

    @field_validator("life_themes")
    @classmethod
    def clean_list(cls, v: Optional[list[str]]) -> Optional[list[str]]:
        """Remove empty items from list"""
        if v:
            cleaned = [item.strip() for item in v if item and item.strip()]
            return cleaned if cleaned else None
        return None


class DreamRequest(BaseModel):
    """Request model for dream interpretation"""

    dream_text: str = Field(..., min_length=20)
    mode: str = Field(default="detailed")
    context: Optional[DreamContext] = None

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, v: str) -> str:
        """Validate mode field"""
        if v not in ["short", "detailed"]:
            return "detailed"
        return v


class InterpretationStructure(BaseModel):
    """Structured interpretation with sections"""

    psychological_meaning: list[str] = Field(..., min_length=2)
    main_symbols: list[str] = Field(..., min_length=2)
    life_themes_connection: list[str] = Field(..., min_length=2)
    previous_dreams_connection: list[str] = Field(
        default_factory=list, description="Связь с предыдущими снами"
    )


class RecommendationsStructure(BaseModel):
    """Structured recommendations with sections"""

    reflection_questions: list[str] = Field(..., min_length=1)
    practical_advice: list[str] = Field(..., min_length=1)
    exercises: list[str] = Field(..., min_length=1)


class DreamResponse(BaseModel):
    """Response model for dream interpretation"""

    interpretation: InterpretationStructure = Field(
        ...,
        description="Структурированная интерпретация с разделами",
    )
    recommendations: RecommendationsStructure = Field(
        ..., description="Структурированные рекомендации с разделами"
    )
