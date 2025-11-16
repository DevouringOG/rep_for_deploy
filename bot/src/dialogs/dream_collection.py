
from aiogram.types import CallbackQuery, Message, ContentType
from aiogram_dialog import Dialog, DialogManager, Window
from aiogram_dialog.widgets.input import MessageInput, TextInput
from aiogram_dialog.widgets.kbd import (
    Button,
    Cancel,
    Column,
    Group,
    Multiselect,
    Row,
    SwitchTo,
)
from aiogram_dialog.widgets.text import Const, Format

from src.api_client import APIClient
from src.states.states import DreamAnalysisSG, DreamCollectionSG
from src.texts import ERROR_TEXT, PROCESSING_TEXT

# Texts
COLLECT_DREAM_TEXT = """
🌙 <b>Расскажи о своём сне</b>
Расскажи всё, что помнишь — любые детали важны.

Можешь написать <b>текстом</b>📝 или записать <b>голосовое сообщение</b>🎤.
"""

CHOOSE_MODE_TEXT = """
⚙️ <b>Выбери режим анализа</b>

<b>- Быстрый и краткий</b> — основные выводы
<b>- Глубокий анализ</b> — подробный разбор
"""

QUESTION_EMOTIONS_TEXT = """
<b>Какие эмоции ты испытывал во сне?</b>

Можешь выбрать несколько вариантов или описать своими словами.
"""

QUESTION_IMAGE_TEXT = """
🖼️ <b>Какой образ или сцена больше всего запомнились?</b>

Опиши самый яркий момент сна.
"""

QUESTION_REPEAT_TEXT = """
🔄 <b>Этот сон повторяется?</b>

Видел ли ты что-то похожее раньше?
"""

QUESTION_THEMES_TEXT = """
📖 <b>Какие жизненные темы сейчас актуальны?</b>

Выбери всё, что сейчас важно для тебя, или опиши своими словами.
"""

QUESTION_DETAILS_TEXT = """
✨ <b>Есть ли ещё детали, которые хочешь добавить?</b>

Можешь написать текстом или отправь голосовое сообщение.
"""

CUSTOM_EMOTIONS_TEXT = """
💭 <b>Опиши свои эмоции во сне своими словами</b>

Напиши текстом или отправь голосовое сообщение.
"""

CUSTOM_THEMES_TEXT = """
💭 <b>Опиши жизненные темы своими словами</b>

Напиши текстом или отправь голосовое сообщение.
"""


# Emotion options
EMOTIONS = [
    ("joy", "😊 Радость"),
    ("sadness", "😢 Грусть"),
    ("fear", "😨 Страх"),
    ("anger", "😡 Гнев"),
    ("anxiety", "😰 Тревога"),
    ("love", "😍 Любовь"),
]

# Life themes
LIFE_THEMES = [
    ("work", "💼 Работа/учёба"),
    ("relationships", "❤️ Отношения"),
    ("family", "👨‍👩‍👧‍👦 Семья"),
    ("health", "🏥 Здоровье"),
    ("future", "🔮 Будущее"),
    ("past", "⏮️ Прошлое"),
]


# Data getters
async def get_dream_data(dialog_manager: DialogManager, **kwargs):
    """Get dream collection data"""
    emotions_widget = dialog_manager.find("emotions_select")
    themes_widget = dialog_manager.find("themes_select")

    selected_emotions = (
        emotions_widget.get_checked() if emotions_widget else []
    )
    selected_themes = themes_widget.get_checked() if themes_widget else []

    return {
        "dream_text": dialog_manager.dialog_data.get("dream_text", ""),
        "selected_emotions": ", ".join(
            [dict(EMOTIONS)[e] for e in selected_emotions]
        ),
        "selected_themes": ", ".join(
            [dict(LIFE_THEMES)[t] for t in selected_themes]
        ),
    }


# Input handlers
async def on_dream_text(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle dream text input"""
    if len(text) < 10:
        await message.answer("❌ Опиши сон подробнее (минимум 10 символов)")
        return

    manager.dialog_data["dream_text"] = text
    await manager.switch_to(DreamCollectionSG.choose_mode)


async def on_voice_message(
    message: Message, widget: MessageInput, manager: DialogManager
):
    """Handle voice message input"""
    if not message.voice:
        return
    
    # Проверка длительности (макс 60 секунд)
    if message.voice.duration > 60:
        await message.answer(
            "⏱ Голосовое сообщение слишком длинное!\n\n"
            "Максимальная длительность: 1 минута.\n"
            "Запишите более короткое сообщение или напишите текстом."
        )
        return
    
    # Проверка размера (макс 2 МБ)
    if message.voice.file_size and message.voice.file_size > 2 * 1024 * 1024:
        await message.answer(
            "📦 Файл слишком большой (больше 2 МБ).\n\n"
            "Попробуйте записать более короткое сообщение."
        )
        return
    
    try:
        # Показываем индикатор обработки
        await message.answer("🎤 Распознаю голос...")
        
        # Скачиваем голосовое сообщение
        file = await message.bot.get_file(message.voice.file_id)
        file_path = f"/tmp/voice_{message.voice.file_id}.ogg"
        await message.bot.download_file(file.file_path, file_path)
        
        # Распознаем речь через API
        api_client = APIClient()
        recognized_text = await api_client.recognize_speech(file_path)
        
        # Удаляем временный файл
        import os
        os.remove(file_path)
        
        # Проверяем минимальную длину
        if len(recognized_text) < 10:
            await message.answer(
                "❌ Не удалось распознать достаточно текста.\n\n"
                "Попробуйте:\n"
                "• Говорить громче и четче\n"
                "• Записать заново\n"
                "• Написать текстом"
            )
            return
        
        # Сохраняем распознанный текст
        manager.dialog_data["dream_text"] = recognized_text
        
        await message.answer(f"✅ Распознано: {recognized_text}.")
        await manager.switch_to(DreamCollectionSG.choose_mode)
        
    except Exception as e:
        error_msg = str(e)
        
        if "413" in error_msg or "размер" in error_msg.lower():
            await message.answer(
                "📦 Файл слишком большой.\n\n"
                "Запишите более короткое сообщение."
            )
        elif "504" in error_msg or "timeout" in error_msg.lower():
            await message.answer(
                "⏱ Голосовое сообщение слишком длинное.\n\n"
                "Максимум 1 минута. Попробуйте короче или напишите текстом."
            )
        elif "422" in error_msg or "распознать" in error_msg.lower():
            await message.answer(
                "🎤 Не удалось распознать речь.\n\n"
                "Попробуйте:\n"
                "• Говорить четче\n"
                "• Записать заново\n"
                "• Написать текстом"
            )
        else:
            await message.answer(
                "❌ Ошибка при распознавании голоса.\n\n"
                "Попробуйте написать текстом или записать заново."
            )


async def on_image_text(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle memorable image input"""
    manager.dialog_data["memorable_scene"] = text
    await manager.switch_to(DreamCollectionSG.question_repeat)


async def on_details_text(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle additional details"""
    manager.dialog_data["most_memorable"] = text

    # Start analysis
    await analyze_dream(manager)


async def on_details_voice(
    message: Message, widget: MessageInput, manager: DialogManager
):
    """Handle additional details voice input"""
    if not message.voice:
        return
    
    # Проверка длительности (макс 60 секунд)
    if message.voice.duration > 60:
        await message.answer(
            "⏱ Голосовое сообщение слишком длинное!\n\n"
            "Максимальная длительность: 1 минута.\n"
            "Запишите более короткое сообщение или напишите текстом."
        )
        return
    
    try:
        await message.answer("🎤 Распознаю голос...")
        
        file = await message.bot.get_file(message.voice.file_id)
        file_path = f"/tmp/voice_{message.voice.file_id}.ogg"
        await message.bot.download_file(file.file_path, file_path)
        
        api_client = APIClient()
        recognized_text = await api_client.recognize_speech(file_path)
        
        import os
        os.remove(file_path)
        
        if len(recognized_text) < 3:
            await message.answer("❌ Не удалось распознать текст. Попробуйте еще раз.")
            return
        
        manager.dialog_data["most_memorable"] = recognized_text
        await message.answer(f"✅ Распознано: {recognized_text}")
        
        # Start analysis
        await analyze_dream(manager)
        
    except Exception as e:
        await message.answer("❌ Ошибка при распознавании. Попробуйте написать текстом.")


async def on_custom_emotions_text(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle custom emotions text input"""
    manager.dialog_data["emotions"] = text
    await manager.switch_to(DreamCollectionSG.question_image)


async def on_custom_emotions_voice(
    message: Message, widget: MessageInput, manager: DialogManager
):
    """Handle custom emotions voice input"""
    if not message.voice:
        return
    
    # Проверка длительности (макс 60 секунд)
    if message.voice.duration > 60:
        await message.answer(
            "⏱ Голосовое сообщение слишком длинное!\n\n"
            "Максимальная длительность: 1 минута.\n"
            "Запишите более короткое сообщение или напишите текстом."
        )
        return
    
    try:
        await message.answer("🎤 Распознаю голос...")
        
        file = await message.bot.get_file(message.voice.file_id)
        file_path = f"/tmp/voice_{message.voice.file_id}.ogg"
        await message.bot.download_file(file.file_path, file_path)
        
        api_client = APIClient()
        recognized_text = await api_client.recognize_speech(file_path)
        
        import os
        os.remove(file_path)
        
        if len(recognized_text) < 3:
            await message.answer("❌ Не удалось распознать текст. Попробуйте еще раз.")
            return
        
        manager.dialog_data["emotions"] = recognized_text
        await message.answer(f"✅ Распознано: {recognized_text}")
        await manager.switch_to(DreamCollectionSG.question_image)
        
    except Exception as e:
        await message.answer("❌ Ошибка при распознавании. Попробуйте написать текстом.")


async def on_custom_themes_text(
    message: Message, widget: TextInput, manager: DialogManager, text: str
):
    """Handle custom themes text input"""
    manager.dialog_data["life_themes"] = text
    await manager.switch_to(DreamCollectionSG.question_details)


async def on_custom_themes_voice(
    message: Message, widget: MessageInput, manager: DialogManager
):
    """Handle custom themes voice input"""
    if not message.voice:
        return
    
    # Проверка длительности (макс 60 секунд)
    if message.voice.duration > 60:
        await message.answer(
            "⏱ Голосовое сообщение слишком длинное!\n\n"
            "Максимальная длительность: 1 минута.\n"
            "Запишите более короткое сообщение или напишите текстом."
        )
        return
    
    try:
        await message.answer("🎤 Распознаю голос...")
        
        file = await message.bot.get_file(message.voice.file_id)
        file_path = f"/tmp/voice_{message.voice.file_id}.ogg"
        await message.bot.download_file(file.file_path, file_path)
        
        api_client = APIClient()
        recognized_text = await api_client.recognize_speech(file_path)
        
        import os
        os.remove(file_path)
        
        if len(recognized_text) < 3:
            await message.answer("❌ Не удалось распознать текст. Попробуйте еще раз.")
            return
        
        manager.dialog_data["life_themes"] = recognized_text
        await message.answer(f"✅ Распознано: {recognized_text}")
        await manager.switch_to(DreamCollectionSG.question_details)
        
    except Exception as e:
        await message.answer("❌ Ошибка при распознавании. Попробуйте написать текстом.")


# Button handlers
async def on_quick_mode(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Quick analysis mode"""
    manager.dialog_data["mode"] = "short"

    # Start analysis immediately
    await analyze_dream(manager)


async def on_deep_mode(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Deep analysis mode"""
    manager.dialog_data["mode"] = "detailed"
    await manager.switch_to(DreamCollectionSG.question_emotions)


async def on_emotions_done(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Emotions selection done"""
    widget = manager.find("emotions_select")
    selected = widget.get_checked()

    if selected:
        emotions_text = ", ".join([dict(EMOTIONS)[e] for e in selected])
        manager.dialog_data["emotions"] = emotions_text

    await manager.switch_to(DreamCollectionSG.question_image)


async def on_skip_emotions(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip emotions"""
    await manager.switch_to(DreamCollectionSG.question_image)


async def on_custom_emotions(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Switch to custom emotions input"""
    await manager.switch_to(DreamCollectionSG.custom_emotions)


async def on_skip_image(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip memorable image"""
    await manager.switch_to(DreamCollectionSG.question_repeat)


async def on_repeat_yes(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Dream repeats - Yes"""
    manager.dialog_data["recurring"] = "Да"
    await manager.switch_to(DreamCollectionSG.question_themes)


async def on_repeat_no(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Dream repeats - No"""
    manager.dialog_data["recurring"] = "Нет"
    await manager.switch_to(DreamCollectionSG.question_themes)


async def on_repeat_unsure(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Dream repeats - Not sure"""
    manager.dialog_data["recurring"] = "Не уверен"
    await manager.switch_to(DreamCollectionSG.question_themes)


async def on_skip_repeat(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip repeat question"""
    await manager.switch_to(DreamCollectionSG.question_themes)


async def on_themes_done(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Life themes selection done"""
    widget = manager.find("themes_select")
    selected = widget.get_checked()

    if selected:
        themes_text = ", ".join([dict(LIFE_THEMES)[t] for t in selected])
        manager.dialog_data["life_themes"] = themes_text

    await manager.switch_to(DreamCollectionSG.question_details)


async def on_skip_themes(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip themes"""
    await manager.switch_to(DreamCollectionSG.question_details)


async def on_custom_themes(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Switch to custom themes input"""
    await manager.switch_to(DreamCollectionSG.custom_themes)


async def on_skip_details(
    callback: CallbackQuery, button: Button, manager: DialogManager
):
    """Skip additional details"""
    # Start analysis
    await analyze_dream(manager)


async def analyze_dream(manager: DialogManager):
    """Send dream to API and save to database"""
    user_id = manager.event.from_user.id

    # Show processing message
    await manager.event.answer(PROCESSING_TEXT)

    # Prepare dream data
    dream_text = manager.dialog_data["dream_text"]
    mode = manager.dialog_data.get("mode", "short")
    emotions = manager.dialog_data.get("emotions")
    memorable_scene = manager.dialog_data.get("memorable_scene")
    recurring = manager.dialog_data.get("recurring")
    life_themes_str = manager.dialog_data.get("life_themes")
    life_themes = life_themes_str.split(", ") if life_themes_str else None
    most_memorable = manager.dialog_data.get("most_memorable")

    # Call API to create dream with analysis
    api_client = APIClient()
    try:
        # API now handles both creation and analysis in one call
        dream_data = await api_client.create_dream(
            telegram_id=user_id,
            dream_text=dream_text,
            mode=mode,
            emotions=emotions,
            memorable_scene=memorable_scene,
            recurring=recurring,
            life_themes=life_themes_str,
            most_memorable=most_memorable,
        )

        dream_id = dream_data["id"]
        result = {
            "interpretation": dream_data.get("interpretation"),
            "recommendations": dream_data.get("recommendations"),
        }

        manager.dialog_data["dream_id"] = dream_id
        manager.dialog_data["result"] = result

        # Go to analysis display
        await manager.start(
            DreamAnalysisSG.interpretation, 
            data={
                "result": result, 
                "dream_id": dream_id,
                "mode": mode,
            }
        )

    except Exception as e:
        error_msg = str(e)
        
        # Provide user-friendly error messages
        if "504" in error_msg or "timeout" in error_msg.lower():
            await manager.event.answer(
                "⏱ AI сервис не успел обработать запрос.\n\n"
                "Попробуйте еще раз или сократите описание сна."
            )
        elif "500" in error_msg:
            await manager.event.answer(
                "❌ Произошла ошибка при анализе сна.\n\n"
                "Попробуйте еще раз через несколько секунд."
            )
        else:
            # Generic error message
            await manager.event.answer(ERROR_TEXT)


# Dialog definition
dream_collection_dialog = Dialog(
    # Window 1: Collect dream text
    Window(
        Const(COLLECT_DREAM_TEXT),
        TextInput(
            id="dream_input",
            on_success=on_dream_text,
        ),
        MessageInput(
            func=on_voice_message,
            content_types=[ContentType.VOICE],
        ),
        Cancel(Const("◀️ Назад")),
        state=DreamCollectionSG.collect_dream,
    ),
    # Window 2: Choose mode
    Window(
        Const(CHOOSE_MODE_TEXT),
        Row(
            Button(
                Const("⚡ Быстрый и краткий"),
                id="quick",
                on_click=on_quick_mode,
            ),
            Button(
                Const("🔍 Глубокий анализ"), id="deep", on_click=on_deep_mode
            ),
        ),
        Column(
            SwitchTo(
                Const("◀️ Изменить описание сна"),
                id="back_to_dream",
                state=DreamCollectionSG.collect_dream,
            ),
        ),
        state=DreamCollectionSG.choose_mode,
    ),
    # Window 3: Emotions (deep mode)
    Window(
        Const(QUESTION_EMOTIONS_TEXT),
        Group(
            Multiselect(
                Format("{item[1]} ✅"),
                Format("{item[1]}"),
                id="emotions_select",
                item_id_getter=lambda x: x[0],
                items=EMOTIONS,
            ),
            width=2,
        ),
            Button(
                Const("✍️ Своими словами"),
                id="custom_emotions",
                on_click=on_custom_emotions,
            ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_mode",
                state=DreamCollectionSG.choose_mode,
            ),
            Button(
                Const("✅ Продолжить"),
                id="emotions_done",
                on_click=on_emotions_done,
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_emotions",
                on_click=on_skip_emotions,
            ),
        ),
        state=DreamCollectionSG.question_emotions,
        getter=get_dream_data,
    ),
    # Window 3a: Custom emotions input
    Window(
        Const(CUSTOM_EMOTIONS_TEXT),
        TextInput(
            id="custom_emotions_input",
            on_success=on_custom_emotions_text,
        ),
        MessageInput(
            func=on_custom_emotions_voice,
            content_types=[ContentType.VOICE],
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_emotions_select",
                state=DreamCollectionSG.question_emotions,
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_custom_emotions",
                on_click=on_skip_emotions,
            ),
        ),
        state=DreamCollectionSG.custom_emotions,
    ),
    # Window 4: Memorable image
    Window(
        Const(QUESTION_IMAGE_TEXT),
        TextInput(
            id="image_input",
            on_success=on_image_text,
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_emotions",
                state=DreamCollectionSG.question_emotions,
            ),
            Button(Const("⏭️ Пропустить"), id="skip_image", on_click=on_skip_image),
        ),
        state=DreamCollectionSG.question_image,
    ),
    # Window 5: Recurring
    Window(
        Const(QUESTION_REPEAT_TEXT),
        Row(
            Button(Const("✅ Да"), id="repeat_yes", on_click=on_repeat_yes),
            Button(
                Const("🤔 Не уверен"),
                id="repeat_unsure",
                on_click=on_repeat_unsure,
            ),
            Button(Const("❌ Нет"), id="repeat_no", on_click=on_repeat_no),
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_image",
                state=DreamCollectionSG.question_image,
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_repeat",
                on_click=on_skip_repeat,
            ),
        ),
        state=DreamCollectionSG.question_repeat,
    ),
    # Window 6: Life themes
    Window(
        Const(QUESTION_THEMES_TEXT),
        Group(
            Multiselect(
                Format("{item[1]} ✅"),
                Format("{item[1]}"),
                id="themes_select",
                item_id_getter=lambda x: x[0],
                items=LIFE_THEMES,
            ),
            width=2,
        ),

            Button(
                Const("✍️ Своими словами"),
                id="custom_themes",
                on_click=on_custom_themes,
            ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_repeat",
                state=DreamCollectionSG.question_repeat,
            ),
            Button(
                Const("✅ Продолжить"), 
                id="themes_done", 
                on_click=on_themes_done
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_themes",
                on_click=on_skip_themes,
            ),
        ),
        state=DreamCollectionSG.question_themes,
        getter=get_dream_data,
    ),
    # Window 6a: Custom themes input
    Window(
        Const(CUSTOM_THEMES_TEXT),
        TextInput(
            id="custom_themes_input",
            on_success=on_custom_themes_text,
        ),
        MessageInput(
            func=on_custom_themes_voice,
            content_types=[ContentType.VOICE],
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_themes_select",
                state=DreamCollectionSG.question_themes,
            ),
            Button(
                Const("⏭️ Пропустить"),
                id="skip_custom_themes",
                on_click=on_skip_themes,
            ),
        ),
        state=DreamCollectionSG.custom_themes,
    ),
    # Window 7: Additional details
    Window(
        Const(QUESTION_DETAILS_TEXT),
        TextInput(
            id="details_input",
            on_success=on_details_text,
        ),
        MessageInput(
            func=on_details_voice,
            content_types=[ContentType.VOICE],
        ),
        Row(
            SwitchTo(
                Const("◀️ Назад"),
                id="back_to_themes",
                state=DreamCollectionSG.question_themes,
            ),
            Button(
                Const("⏭️ Пропустить"), id="skip_details", on_click=on_skip_details
            ),
        ),
        state=DreamCollectionSG.question_details,
    ),
)
