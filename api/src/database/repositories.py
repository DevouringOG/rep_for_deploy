from datetime import datetime
from typing import Optional

from sqlalchemy import delete, select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Dream, User


class UserRepository:
    """Repository for User operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID"""
        result = await self.session.execute(
            select(User).where(User.id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def create(
        self,
        telegram_id: int,
        username: Optional[str] = None,
        **kwargs
    ) -> User:
        """Create new user"""
        user = User(
            id=telegram_id,
            username=username,
            **kwargs
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user

    async def get_or_create(
        self, telegram_id: int, username: Optional[str] = None, **kwargs
    ) -> tuple[User, bool]:
        """Get existing user or create new one. Returns (user, created)"""
        user = await self.get_by_telegram_id(telegram_id)
        
        if user is None:
            user = await self.create(telegram_id, username, **kwargs)
            return user, True
        
        return user, False

    async def update(
        self,
        telegram_id: int,
        **kwargs
    ) -> Optional[User]:
        """Update user profile"""
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        update_data["updated_at"] = datetime.utcnow()
        
        await self.session.execute(
            update(User)
            .where(User.id == telegram_id)
            .values(**update_data)
        )
        await self.session.commit()
        
        return await self.get_by_telegram_id(telegram_id)


class DreamRepository:
    """Repository for Dream operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self, user_id: int, dream_text: str, mode: str, **kwargs
    ) -> Dream:
        """Create new dream and return object"""
        dream = Dream(
            user_id=user_id, dream_text=dream_text, mode=mode, **kwargs
        )
        self.session.add(dream)
        await self.session.commit()
        await self.session.refresh(dream)
        return dream

    async def get_by_id(self, dream_id: int) -> Optional[Dream]:
        """Get dream by ID"""
        result = await self.session.execute(
            select(Dream).where(Dream.id == dream_id)
        )
        return result.scalar_one_or_none()

    async def get_user_dreams(
        self, user_id: int, limit: int = 10, offset: int = 0
    ) -> tuple[list[Dream], int]:
        """Get user's dreams with pagination. Returns (dreams, total_count)"""
        # Get total count
        count_result = await self.session.execute(
            select(func.count()).select_from(Dream).where(Dream.user_id == user_id)
        )
        total = count_result.scalar_one()
        
        # Get dreams
        result = await self.session.execute(
            select(Dream)
            .where(Dream.user_id == user_id)
            .order_by(Dream.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        dreams = list(result.scalars().all())
        
        return dreams, total

    async def update(
        self,
        dream_id: int,
        **kwargs
    ) -> Optional[Dream]:
        """Update dream"""
        update_data = {k: v for k, v in kwargs.items() if v is not None}
        update_data["updated_at"] = datetime.utcnow()
        
        await self.session.execute(
            update(Dream)
            .where(Dream.id == dream_id)
            .values(**update_data)
        )
        await self.session.commit()
        
        return await self.get_by_id(dream_id)

    async def delete(self, dream_id: int) -> bool:
        """Delete dream. Returns True if deleted, False if not found"""
        result = await self.session.execute(
            delete(Dream).where(Dream.id == dream_id)
        )
        await self.session.commit()
        return result.rowcount > 0
