import uvicorn
from dotenv import load_dotenv

from config import settings

# Загружаем .env перед импортом config
load_dotenv()


if __name__ == "__main__":
    uvicorn.run(
        "src.api:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=True,
    )
