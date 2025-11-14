import os
from dotenv import load_dotenv

# Загружаем .env перед импортом config
load_dotenv()

import uvicorn
from config import settings


if __name__ == "__main__":
    uvicorn.run(
        "src.api:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=True,
    )
