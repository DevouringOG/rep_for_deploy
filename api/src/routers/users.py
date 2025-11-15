from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.engine import get_session
from src.database.repositories import UserRepository
from src.schemas import UserCreate, UserResponse, UserUpdate

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=201)
async def create_or_get_user(
    user_data: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    """Create a new user or get existing one"""
    repo = UserRepository(session)
    
    user, created = await repo.get_or_create(
        telegram_id=user_data.telegram_id,
        username=user_data.username,
        nickname=user_data.nickname,
        age=user_data.age,
        can_save_dreams=user_data.can_save_dreams,
        can_process_voice=user_data.can_process_voice,
        onboarding_completed=user_data.onboarding_completed,
    )
    
    return user


@router.get("/{telegram_id}", response_model=UserResponse)
async def get_user(
    telegram_id: int,
    session: AsyncSession = Depends(get_session),
):
    """Get user by Telegram ID"""
    repo = UserRepository(session)
    user = await repo.get_by_telegram_id(telegram_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.patch("/{telegram_id}", response_model=UserResponse)
async def update_user(
    telegram_id: int,
    user_data: UserUpdate,
    session: AsyncSession = Depends(get_session),
):
    """Update user profile"""
    repo = UserRepository(session)
    
    # Check if user exists
    user = await repo.get_by_telegram_id(telegram_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update user
    update_data = user_data.model_dump(exclude_unset=True)
    updated_user = await repo.update(telegram_id, **update_data)
    
    return updated_user
