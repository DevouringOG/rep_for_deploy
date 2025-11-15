from config import parse_config
from src.models import DreamRequest

settings = parse_config()


def build_prompt(request: DreamRequest) -> str:
    """Build user prompt from dream request"""
    parts = [f"Сон: {request.dream_text}"]

    if request.context:
        context_parts = []

        if request.context.emotions:
            context_parts.append(f"Эмоции во сне: {request.context.emotions}")

        if request.context.memorable_scene:
            context_parts.append(
                f"Самая запоминающаяся сцена: {request.context.memorable_scene}"
            )

        if request.context.recurring:
            context_parts.append(f"Повторяющиеся элементы: {request.context.recurring}")

        if request.context.life_themes:
            themes = ", ".join(request.context.life_themes)
            context_parts.append(f"Актуальные жизненные темы: {themes}")

        if request.context.most_memorable:
            context_parts.append(
                f"Самое яркое воспоминание из сна: {request.context.most_memorable}"
            )

        if context_parts:
            parts.append("\nДополнительная информация:")
            parts.extend([f"- {p}" for p in context_parts])

    # Add mode instruction with JSON format requirement
    parts.append("\n")
    if request.mode == "short":
        parts.append(settings.prompts.instruction_short)
    else:
        parts.append(settings.prompts.instruction_detailed)

    # Add JSON format instruction
    parts.append("\n\nВЕРНИ ОТВЕТ СТРОГО В ФОРМАТЕ JSON:")
    parts.append(
        """{
    "interpretation": "ПСИХОЛОГИЧЕСКАЯ ИНТЕРПРЕТАЦИЯ СНА\\n\\n**🔮 Психологическое значение**\\n• Пункт 1\\n• Пункт 2\\n\\n**🎭 Основные символы**\\n• Символ 1 и его значение\\n• Символ 2 и его значение\\n\\n**🌟 Связь с жизненными темами**\\n• Связь с указанными темами\\n• Контекст эмоций\\n\\nОБЯЗАТЕЛЬНО упоминай в тексте: 'Учитывая ваши эмоции [название]...' или 'В контексте темы [название]...'",
    "recommendations": "РЕКОМЕНДАЦИИ ДЛЯ САМОРЕФЛЕКСИИ\\n\\n**❓ Вопросы для рефлексии**\\n• Вопрос 1\\n• Вопрос 2\\n• Вопрос 3\\n\\n**💡 Практические советы**\\n• Совет 1\\n• Совет 2\\n\\n**🧘 Упражнения**\\n• Упражнение 1\\n• Упражнение 2"
}"""
    )
    parts.append(
        "\nОтветь ТОЛЬКО валидным JSON, без дополнительного текста до и после."
    )

    return "\n".join(parts)
