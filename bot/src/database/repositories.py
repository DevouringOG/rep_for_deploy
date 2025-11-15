from typing import Optional
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.models import User, Dream
from datetime import datetime


class UserRepository:
    """Repository for User operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by Telegram ID"""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def create(self, user_id: int, username: Optional[str] = None, first_name: Optional[str] = None) -> User:
        """Create new user"""
        user = User(
            id=user_id,
            username=username,
            first_name=first_name,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user
    
    async def get_or_create(
        self, 
        telegram_id: int, 
        username: Optional[str] = None,
        **kwargs
    ) -> User:
        """Get existing user or create new one"""
        result = await self.session.execute(
            select(User).where(User.id == telegram_id)
        )
        user = result.scalar_one_or_none()
        
        if user is None:
            user = User(
                id=telegram_id,
                username=username,
                **kwargs
            )
            self.session.add(user)
            await self.session.commit()
            await self.session.refresh(user)
        
        return user
    
    async def update_profile(
        self, 
        user_id: int, 
        nickname: Optional[str] = None,
        age: Optional[int] = None,
    ) -> None:
        """Update user profile"""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                nickname=nickname,
                age=age,
                updated_at=datetime.utcnow(),
            )
        )
        await self.session.commit()
    
    async def update_permissions(
        self,
        user_id: int,
        can_save_dreams: Optional[bool] = None,
        can_process_voice: Optional[bool] = None,
    ) -> None:
        """Update user permissions"""
        values = {"updated_at": datetime.utcnow()}
        if can_save_dreams is not None:
            values["can_save_dreams"] = can_save_dreams
        if can_process_voice is not None:
            values["can_process_voice"] = can_process_voice
        
        await self.session.execute(
            update(User).where(User.id == user_id).values(**values)
        )
        await self.session.commit()
    
    async def mark_onboarding_completed(self, user_id: int) -> None:
        """Mark onboarding as completed"""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(onboarding_completed=True, updated_at=datetime.utcnow())
        )
        await self.session.commit()


class DreamRepository:
    """Repository for Dream operations"""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_dream(
        self,
        user_id: int,
        dream_text: str,
        mode: str,
        **kwargs
    ) -> int:
        """Create new dream and return ID"""
        dream = Dream(
            user_id=user_id,
            dream_text=dream_text,
            mode=mode,
            **kwargs
        )
        self.session.add(dream)
        await self.session.commit()
        await self.session.refresh(dream)
        return dream.id
    
    async def get_dream(self, dream_id: int) -> Optional[Dream]:
        """Get dream by ID"""
        result = await self.session.execute(
            select(Dream).where(Dream.id == dream_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_dreams(self, user_id: int, limit: int = 10, offset: int = 0) -> list[Dream]:
        """Get user's dreams with pagination"""
        result = await self.session.execute(
            select(Dream)
            .where(Dream.user_id == user_id)
            .order_by(Dream.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())
    
    async def update_analysis(
        self,
        dream_id: int,
        summary: str,
        interpretation: str,
        recommendations: str,
    ) -> None:
        """Update dream analysis"""
        await self.session.execute(
            update(Dream)
            .where(Dream.id == dream_id)
            .values(
                summary=summary,
                interpretation=interpretation,
                recommendations=recommendations,
                updated_at=datetime.utcnow(),
            )
        )
        await self.session.commit()
    
    async def update_rating(self, dream_id: int, rating: int) -> None:
        """Update dream rating"""
        await self.session.execute(
            update(Dream)
            .where(Dream.id == dream_id)
            .values(rating=rating, updated_at=datetime.utcnow())
        )
        await self.session.commit()
    
    async def update_dream_text(self, dream_id: int, dream_text: str) -> None:
        """Update dream text"""
        await self.session.execute(
            update(Dream)
            .where(Dream.id == dream_id)
            .values(dream_text=dream_text, updated_at=datetime.utcnow())
        )
        await self.session.commit()
    
    async def delete(self, dream_id: int) -> None:
        """Delete dream"""
        await self.session.execute(
            delete(Dream).where(Dream.id == dream_id)
        )
        await self.session.commit()
