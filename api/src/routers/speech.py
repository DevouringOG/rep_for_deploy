from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel
import logging

from src.salutespeech_client import recognize_speech, synthesize_speech

router = APIRouter(prefix="/api/v1/speech", tags=["speech"])
logger = logging.getLogger(__name__)


class RecognitionResponse(BaseModel):
    text: str


class SynthesisRequest(BaseModel):
    text: str
    voice: str = "Nec_24000"  # Женский голос по умолчанию
    

@router.post("/recognize", response_model=RecognitionResponse)
async def recognize_voice(
    audio: UploadFile = File(..., description="Audio file (max 2MB, max 1 minute)"),
):
    """
    Recognize speech from audio file
    
    Accepts: audio/ogg, audio/wav, audio/mp3
    Max size: 2 MB
    Max duration: 1 minute
    """
    # Проверка размера файла (2 МБ = 2097152 байт)
    MAX_SIZE = 2 * 1024 * 1024
    
    # Читаем аудио данные
    audio_data = await audio.read()
    
    if len(audio_data) > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Файл слишком большой. Максимальный размер: 2 МБ. Запишите более короткое сообщение."
        )
    
    if len(audio_data) == 0:
        raise HTTPException(
            status_code=400,
            detail="Пустой аудио файл"
        )
    
    # Определяем Content-Type на основе MIME типа файла
    content_type = audio.content_type or "audio/ogg;codecs=opus"
    
    # Распознаем речь
    try:
        logger.info(f"Attempting to recognize speech, audio size: {len(audio_data)} bytes, content_type: {content_type}")
        recognized_text = await recognize_speech(audio_data, content_type)
        logger.info(f"Speech recognized successfully: {recognized_text[:50]}...")
        
        if not recognized_text or recognized_text.strip() == "":
            raise HTTPException(
                status_code=422,
                detail="Не удалось распознать речь. Попробуйте записать сообщение еще раз или напишите текстом."
            )
        
        return RecognitionResponse(text=recognized_text)
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Speech recognition error: {error_msg}", exc_info=True)
        if "timeout" in error_msg.lower():
            raise HTTPException(
                status_code=504,
                detail="Превышено время ожидания. Аудио слишком длинное (максимум 1 минута)."
            )
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при распознавании речи: {error_msg}"
        )


@router.post("/synthesize")
async def synthesize_voice(request: SynthesisRequest):
    """
    Synthesize speech from text
    
    Returns audio file in opus format for Telegram voice messages
    """
    try:
        logger.info(f"Attempting to synthesize speech, text length: {len(request.text)}, voice: {request.voice}")
        
        # Ограничение длины текста (примерно 1000 символов за раз)
        MAX_TEXT_LENGTH = 1000
        
        if len(request.text) > MAX_TEXT_LENGTH:
            raise HTTPException(
                status_code=413,
                detail=f"Текст слишком длинный. Максимум {MAX_TEXT_LENGTH} символов."
            )
        
        # Синтезируем речь
        audio_data = await synthesize_speech(
            text=request.text,
            voice=request.voice,
            format="opus"
        )
        
        logger.info(f"Speech synthesized successfully, audio size: {len(audio_data)} bytes")
        
        # Возвращаем аудио файл
        return Response(
            content=audio_data,
            media_type="audio/ogg",
            headers={
                "Content-Disposition": "attachment; filename=voice.ogg"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Speech synthesis error: {error_msg}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при синтезе речи: {error_msg}"
        )
