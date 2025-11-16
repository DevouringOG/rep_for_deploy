from datetime import datetime
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base class for all models"""


class User(Base):
    """User model"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True
    )  # Telegram user ID
    username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(
        String(255), nullable=True
    )

    # User profile
    nickname: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    voice_preference: Mapped[str] = mapped_column(
        String(50), default="Nec_24000", nullable=False
    )  # Preferred voice for TTS

    # Permissions
    can_save_dreams: Mapped[bool] = mapped_column(Boolean, default=True)
    can_process_voice: Mapped[bool] = mapped_column(Boolean, default=True)

    # Onboarding
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    dreams: Mapped[list["Dream"]] = relationship(
        "Dream", back_populates="user", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username})>"


class Dream(Base):
    """Dream model"""

    __tablename__ = "dreams"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Dream content
    dream_text: Mapped[str] = mapped_column(Text, nullable=False)
    mode: Mapped[str] = mapped_column(
        String(20), nullable=False
    )  # 'short' or 'detailed'

    # Context fields
    emotions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    memorable_scene: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recurring: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    life_themes: Mapped[Optional[str]] = mapped_column(
        String(500), nullable=True
    )  # Comma-separated
    most_memorable: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # AI Response - stored as JSON
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interpretation: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # JSON string
    recommendations: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True
    )  # JSON string

    # Rating
    rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="dreams")

    # Indexes
    __table_args__ = (Index("idx_user_created", "user_id", "created_at"),)

    def __repr__(self):
        return f"<Dream(id={self.id}, user_id={self.user_id}, created_at={self.created_at})>"
