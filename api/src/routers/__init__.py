from .dreams import router as dreams_router
from .users import router as users_router
from .speech import router as speech_router

__all__ = ["users_router", "dreams_router", "speech_router"]
