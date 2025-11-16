import json
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

# ============= STRUCTURED RESPONSES =============


class InterpretationStructure(BaseModel):
    """Structured interpretation"""

    psychological_meaning: list[str]
    main_symbols: list[str]
    life_themes_connection: list[str]
    previous_dreams_connection: list[str] = Field(default_factory=list)


class RecommendationsStructure(BaseModel):
    """Structured recommendations"""

    reflection_questions: list[str]
    practical_advice: list[str]
    exercises: list[str]


# ============= USER SCHEMAS =============


class UserCreate(BaseModel):
    """Schema for creating a new user"""

    telegram_id: int = Field(..., description="Telegram user ID")
    username: Optional[str] = Field(None, max_length=255)
    nickname: Optional[str] = Field(None, max_length=100)
    age: Optional[int] = Field(None, ge=10, le=100)
    can_save_dreams: bool = True
    can_process_voice: bool = True
    onboarding_completed: bool = False


class UserUpdate(BaseModel):
    """Schema for updating user profile"""

    username: Optional[str] = Field(None, max_length=255)
    nickname: Optional[str] = Field(None, max_length=100)
    age: Optional[int] = Field(None, ge=10, le=100)
    voice_preference: Optional[str] = Field(None, max_length=50)
    can_save_dreams: Optional[bool] = None
    can_process_voice: Optional[bool] = None
    onboarding_completed: Optional[bool] = None


class UserResponse(BaseModel):
    """Schema for user response"""

    id: int
    username: Optional[str]
    first_name: Optional[str]
    nickname: Optional[str]
    age: Optional[int]
    voice_preference: str
    can_save_dreams: bool
    can_process_voice: bool
    onboarding_completed: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ============= DREAM SCHEMAS =============


class DreamCreate(BaseModel):
    """Schema for creating a new dream"""

    telegram_id: int = Field(..., description="Telegram user ID")
    dream_text: str = Field(
        ..., min_length=10, description="Dream description"
    )
    mode: str = Field(..., pattern="^(short|detailed)$")
    emotions: Optional[str] = None
    memorable_scene: Optional[str] = None
    recurring: Optional[str] = None
    life_themes: Optional[str] = None
    most_memorable: Optional[str] = None

    @field_validator("dream_text")
    @classmethod
    def validate_dream_text(cls, v: str) -> str:
        if len(v.strip()) < 10:
            raise ValueError("Dream text must be at least 10 characters")
        return v.strip()


class DreamUpdate(BaseModel):
    """Schema for updating dream analysis"""

    interpretation: Optional[str] = None
    recommendations: Optional[str] = None
    mode: Optional[str] = Field(None, pattern="^(short|detailed)$")
    rating: Optional[int] = Field(None, ge=1, le=5)


class DreamResponse(BaseModel):
    """Schema for dream response"""

    id: int
    user_id: int
    dream_text: str
    mode: str
    emotions: Optional[str]
    memorable_scene: Optional[str]
    recurring: Optional[str]
    life_themes: Optional[str]
    most_memorable: Optional[str]
    interpretation: Optional[InterpretationStructure]
    recommendations: Optional[RecommendationsStructure]
    rating: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}

    @field_validator("interpretation", mode="before")
    @classmethod
    def parse_interpretation(cls, v):
        """Parse interpretation from JSON string"""
        if isinstance(v, str):
            if not v:
                return None
            # Try to parse as JSON, if fails - it's old text format, return None
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # Old text format, skip
                return None
        return v

    @field_validator("recommendations", mode="before")
    @classmethod
    def parse_recommendations(cls, v):
        """Parse recommendations from JSON string"""
        if isinstance(v, str):
            if not v:
                return None
            # Try to parse as JSON, if fails - it's old text format, return None
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                # Old text format, skip
                return None
        return v


class DreamListResponse(BaseModel):
    """Schema for dream list response"""

    dreams: list[DreamResponse]
    total: int
    limit: int
    offset: int
