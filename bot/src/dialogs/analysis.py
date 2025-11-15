import os
import hashlib
from io import BytesIO

from aiogram.types import CallbackQuery, BufferedInputFile
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.kbd import Button, Cancel, Row, Start, SwitchTo
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import DreamAnalysisSG, MainMenuSG
from src.texts import PROCESSING_TEXT


# Кэш для озвученных текстов (в памяти)
voice_cache = {}


def format_interpretation(data: dict) -> str:
    """Format structured interpretation to HTML"""
    if not data:
        return "Интерпретация не найдена"
    
    parts = ["🧠 <b>ПСИХОЛОГИЧЕСКАЯ ИНТЕРПРЕТАЦИЯ</b>\n"]
    
    # Psychological meaning
    parts.append("\n<b>🔮 Психологическое значение</b>")
    for item in data.get("psychological_meaning", []):
        parts.append(f"• {item}")
    
    # Main symbols
    parts.append("\n<b>🎭 Основные символы</b>")
    for item in data.get("main_symbols", []):
        parts.append(f"• {item}")
    
    # Life themes connection
    parts.append("\n<b>🌟 Связь с жизненными темами</b>")
    for item in data.get("life_themes_connection", []):
        parts.append(f"• {item}")
    
    # Previous dreams connection (if exists)
    previous_connection = data.get("previous_dreams_connection", [])
    if previous_connection:
        parts.append("\n<b>🔄 Связь с предыдущими снами</b>")
        for item in previous_connection:
            parts.append(f"• {item}")
    
    return "\n".join(parts)


def format_recommendations(data: dict) -> str:
    """Format structured recommendations to HTML"""
    if not data:
        return "Рекомендации не найдены"
    
    parts = ["💡 <b>РЕКОМЕНДАЦИИ ДЛЯ САМОРЕФЛЕКСИИ</b>\n"]
    
    # Reflection questions
    parts.append("\n<b>❓ Вопросы для рефлексии</b>")
    for item in data.get("reflection_questions", []):
        parts.append(f"• {item}")
    
    # Practical advice
    parts.append("\n<b>💡 Практические советы</b>")
    for item in data.get("practical_advice", []):
        parts.append(f"• {item}")
    
    # Exercises
    parts.append("\n<b>🧘 Упражнения</b>")
    for item in data.get("exercises", []):
        parts.append(f"• {item}")
    
    return "\n".join(parts)


async def get_analysis_data(dialog_manager: DialogManager, **kwargs):
    """Get analysis result data"""
    result = dialog_manager.start_data.get("result", {})
    mode = dialog_manager.start_data.get("mode", "short")
    
    # Button text based on current mode
    mode_switch_text = (
        "🔍 Развернутый анализ" if mode == "short" 
        else "⚡ Краткий анализ"
    )
    
    # Format structured data
    interpretation = format_interpretation(result.get("interpretation", {}))
    recommendations = format_recommendations(result.get("recommendations", {}))

    return {
        "interpretation": interpretation,
        "recommendations": recommendations,
        "mode": mode,
        "mode_switch_text": mode_switch_text,
    }


async def on_switch_mode(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Switch between short and detailed analysis mode"""
    # Get current data
    current_mode = manager.start_data.get("mode", "short")
    dream_id = manager.start_data.get("dream_id")
    
    if not dream_id:
        await callback.answer("❌ Не удалось найти сон для переанализа")
        return
    
    # Determine new mode
    new_mode = "detailed" if current_mode == "short" else "short"
    
    # Show processing message
    await manager.event.answer(PROCESSING_TEXT)
    
    # Call API to reanalyze with new mode
    api_client = APIClient()
    try:
        # Update dream with reanalysis (PATCH endpoint triggers reanalysis)
        updated_dream = await api_client.update_dream(
            dream_id=dream_id,
            mode=new_mode,
        )
        
        # Extract result
        result = {
            "interpretation": updated_dream.get("interpretation"),
            "recommendations": updated_dream.get("recommendations"),
        }
        
        # Update dialog data
        manager.start_data["result"] = result
        manager.start_data["mode"] = new_mode
        
        mode_text = "развернутый" if new_mode == "detailed" else "краткий"
        await callback.answer(f"✅ Переключено на {mode_text} анализ!")
        
        # Return to interpretation
        await manager.switch_to(DreamAnalysisSG.interpretation)
        
    except Exception as e:
        await callback.answer(f"❌ Ошибка при анализе: {str(e)}")


def clean_text_for_speech(text: str) -> str:
    """
    Clean text for speech synthesis by removing:
    - HTML tags
    - Header lines (lines starting with emoji)
    - Emojis from remaining text
    - Multiple newlines (replace with pause)
    
    Args:
        text: Original formatted text
        
    Returns:
        Cleaned text ready for speech synthesis
    """
    import re
    
    # 1. Remove HTML tags
    clean_text = re.sub(r'<[^>]+>', '', text)
    
    # 2. Split into lines
    lines = clean_text.split('\n')
    
    # 3. Filter out header lines (lines that start with emoji or are too short)
    content_lines = []
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
            
        # Skip lines that are just emoji and short text (headers)
        # Pattern: starts with emoji, followed by uppercase text
        if re.match(r'^[\U0001F300-\U0001F9FF\u2600-\u26FF\u2700-\u27BF].*[A-ZА-Я]{3,}', line):
            continue
        
        # Skip lines that are ONLY emoji
        if re.match(r'^[\U0001F300-\U0001F9FF\u2600-\u26FF\u2700-\u27BF\s]+$', line):
            continue
            
        # Keep content lines (with bullet points or regular text)
        content_lines.append(line)
    
    # 4. Remove remaining emojis from content
    text_without_emoji = []
    for line in content_lines:
        # Remove all emoji characters
        cleaned_line = re.sub(r'[\U0001F300-\U0001F9FF\u2600-\u26FF\u2700-\u27BF]', '', line)
        cleaned_line = cleaned_line.strip()
        if cleaned_line:
            text_without_emoji.append(cleaned_line)
    
    # 5. Join lines with pauses (periods)
    result = '. '.join(text_without_emoji)
    
    # 6. Clean up multiple spaces and punctuation
    result = re.sub(r'\s+', ' ', result)
    result = re.sub(r'\.\s*\.+', '.', result)  # Remove multiple dots
    
    return result.strip()


def split_text_for_synthesis(text: str, max_length: int = 900) -> list[str]:
    """
    Split text into chunks for synthesis (max 1000 chars per request).
    Splits by sentences to avoid cutting words.
    
    Args:
        text: Text to split
        max_length: Max length per chunk (default 900 for safety margin)
        
    Returns:
        List of text chunks
    """
    import re
    
    # Clean text first (remove headers, emoji, HTML)
    clean_text = clean_text_for_speech(text)
    
    # If text fits in one chunk, return it
    if len(clean_text) <= max_length:
        return [clean_text]
    
    chunks = []
    current_chunk = ""
    
    # Split by sentences (. ! ? followed by space or newline)
    sentences = re.split(r'([.!?]\s+)', clean_text)
    
    for i in range(0, len(sentences), 2):
        sentence = sentences[i]
        separator = sentences[i + 1] if i + 1 < len(sentences) else ""
        full_sentence = sentence + separator
        
        # If adding this sentence exceeds limit, save current chunk
        if len(current_chunk) + len(full_sentence) > max_length:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = full_sentence
            else:
                # Single sentence too long, force add it
                chunks.append(full_sentence.strip())
        else:
            current_chunk += full_sentence
    
    # Add remaining chunk
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


async def on_voice_interpretation(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Generate and send voice message for interpretation"""
    # Show processing message immediately
    await callback.answer("🎵 Генерирую...")
    await manager.event.answer("🎵 Генерирую голосовое сообщение, подожди немного...")
    
    # Get user data for voice preference
    api_client = APIClient()
    telegram_id = callback.from_user.id
    
    try:
        user_data = await api_client.get_user(telegram_id)
        voice = user_data.get("voice_preference", "Nec_24000")
    except Exception:
        voice = "Nec_24000"  # Default female voice
    
    # Get interpretation text
    result = manager.start_data.get("result", {})
    interpretation_text = format_interpretation(result.get("interpretation", {}))
    
    try:
        # Split text into chunks if needed
        text_chunks = split_text_for_synthesis(interpretation_text)
        
        # Store message IDs for cleanup
        voice_message_ids = manager.dialog_data.get("voice_message_ids", [])
        
        # Send each chunk as separate voice message
        for i, chunk in enumerate(text_chunks):
            # Check cache
            cache_key = hashlib.md5(f"{chunk}_{voice}".encode()).hexdigest()
            
            if cache_key in voice_cache:
                audio_data = voice_cache[cache_key]
            else:
                # Synthesize speech
                audio_data = await api_client.synthesize_speech(chunk, voice)
                # Cache it
                voice_cache[cache_key] = audio_data
            
            # Send as voice message
            voice_file = BufferedInputFile(audio_data, filename="interpretation.ogg")
            sent_message = await callback.message.answer_voice(voice=voice_file)
            
            # Save message ID for cleanup
            voice_message_ids.append(sent_message.message_id)
        
        # Save updated list
        manager.dialog_data["voice_message_ids"] = voice_message_ids
        
        await callback.answer("✅ Готово!")
        
    except Exception as e:
        await callback.answer("❌ Ошибка")
        await manager.event.answer("❌ Ошибка при генерации голоса. Попробуйте прочитать текстом.")


async def on_voice_recommendations(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Generate and send voice message for recommendations"""
    # Show processing message immediately
    await callback.answer("🎵 Генерирую...")
    await manager.event.answer("🎵 Генерирую голосовое сообщение, подожди немного...")
    
    # Get user data for voice preference
    api_client = APIClient()
    telegram_id = callback.from_user.id
    
    try:
        user_data = await api_client.get_user(telegram_id)
        voice = user_data.get("voice_preference", "Nec_24000")
    except Exception:
        voice = "Nec_24000"  # Default female voice
    
    # Get recommendations text
    result = manager.start_data.get("result", {})
    recommendations_text = format_recommendations(result.get("recommendations", {}))
    
    try:
        # Split text into chunks if needed
        text_chunks = split_text_for_synthesis(recommendations_text)
        
        # Store message IDs for cleanup
        voice_message_ids = manager.dialog_data.get("voice_message_ids", [])
        
        # Send each chunk as separate voice message
        for i, chunk in enumerate(text_chunks):
            # Check cache
            cache_key = hashlib.md5(f"{chunk}_{voice}".encode()).hexdigest()
            
            if cache_key in voice_cache:
                audio_data = voice_cache[cache_key]
            else:
                # Synthesize speech
                audio_data = await api_client.synthesize_speech(chunk, voice)
                # Cache it
                voice_cache[cache_key] = audio_data
            
            # Send as voice message
            voice_file = BufferedInputFile(audio_data, filename="recommendations.ogg")
            sent_message = await callback.message.answer_voice(voice=voice_file)
            
            # Save message ID for cleanup
            voice_message_ids.append(sent_message.message_id)
        
        # Save updated list
        manager.dialog_data["voice_message_ids"] = voice_message_ids
        
        await callback.answer("✅ Готово!")
        
    except Exception as e:
        await callback.answer("❌ Ошибка")
        await manager.event.answer("❌ Ошибка при генерации голоса. Попробуйте прочитать текстом.")


async def cleanup_voice_messages(manager: DialogManager):
    """Delete all voice messages sent in this dialog"""
    voice_message_ids = manager.dialog_data.get("voice_message_ids", [])
    
    if voice_message_ids:
        for msg_id in voice_message_ids:
            try:
                await manager.event.bot.delete_message(
                    chat_id=manager.event.from_user.id,
                    message_id=msg_id
                )
            except Exception:
                # Message may already be deleted or inaccessible
                pass
        
        # Clear the list
        manager.dialog_data["voice_message_ids"] = []


async def on_to_menu(callback: CallbackQuery, button: Button, manager: DialogManager):
    """Handler for returning to main menu - cleanup voice messages"""
    await cleanup_voice_messages(manager)
    # Continue with default Start behavior
    await manager.start(MainMenuSG.menu)


# Dialog definition
analysis_dialog = Dialog(
    # Window 1: Interpretation
    Window(
        Format("{interpretation}\n"),
        Row(
            Button(
                Const("🔊 Озвучить"),
                id="voice_interpretation",
                on_click=on_voice_interpretation,
            ),
            SwitchTo(
                Const("💡 Рекомендации"),
                id="to_recommendations",
                state=DreamAnalysisSG.recommendations,
            ),
        ),
        Button(
            Const("🏠 Главное меню"),
            id="to_menu_1",
            on_click=on_to_menu,
        ),
        state=DreamAnalysisSG.interpretation,
        getter=get_analysis_data,
    ),
    # Window 2: Recommendations
    Window(
        Format("{recommendations}\n"),
        Row(
            Button(
                Const("🔊 Озвучить"),
                id="voice_recommendations",
                on_click=on_voice_recommendations,
            ),
            SwitchTo(
                Const("🧠 Интерпретация"),
                id="to_interpretation",
                state=DreamAnalysisSG.interpretation,
            ),
        ),
        Button(
            Const("🏠 Главное меню"),
            id="to_menu_2",
            on_click=on_to_menu,
        ),
        state=DreamAnalysisSG.recommendations,
        getter=get_analysis_data,
    ),
)
