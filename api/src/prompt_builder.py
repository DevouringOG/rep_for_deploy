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
    
    if request.mode == "short":
        # Short mode: 2 items per section, 1 sentence each
        parts.append(
            """{
  "interpretation": {
    "psychological_meaning": [
      "Предложение 1 о психологическом значении.",
      "Предложение 2 о психологическом значении."
    ],
    "main_symbols": [
      "Символ 1 и его краткое значение.",
      "Символ 2 и его краткое значение."
    ],
    "life_themes_connection": [
      "Связь с указанной темой 1. Учитывая ваши эмоции [название]...",
      "Связь с контекстом сна."
    ]
  },
  "recommendations": {
    "reflection_questions": [
      "Один вопрос для саморефлексии?"
    ],
    "practical_advice": [
      "Один практический совет."
    ],
    "exercises": [
      "Одно упражнение для практики."
    ]
  }
}"""
        )
    else:
        # Detailed mode: 3-5 items, 2-3 sentences each
        parts.append(
            """{
  "interpretation": {
    "psychological_meaning": [
      "Пункт 1 (2-3 предложения о психологическом значении сна). Развернутое объяснение. Связь с подсознанием.",
      "Пункт 2 (2-3 предложения). Дополнительный аспект. Углубленный анализ.",
      "Пункт 3 (2-3 предложения). Еще один важный момент. Детализация."
    ],
    "main_symbols": [
      "Символ 1 и его значение (2-3 предложения). Психологическая интерпретация. Возможные ассоциации.",
      "Символ 2 и его значение (2-3 предложения). Что он символизирует. Связь с личностью.",
      "Символ 3 и его значение (2-3 предложения). Дополнительный образ. Его роль в сне."
    ],
    "life_themes_connection": [
      "Связь 1 (2-3 предложения). Учитывая ваши эмоции [название эмоций из контекста], этот сон отражает... Как это проявляется в жизни.",
      "Связь 2 (2-3 предложения). В контексте темы [название темы из контекста]... Практическое значение.",
      "Связь 3 (2-3 предложения). Дополнительная связь с жизненным контекстом. Выводы."
    ]
  },
  "recommendations": {
    "reflection_questions": [
      "Вопрос 1 для глубокой саморефлексии?",
      "Вопрос 2, помогающий осознать паттерны?",
      "Вопрос 3 о связи сна с реальной жизнью?"
    ],
    "practical_advice": [
      "Совет 1 - конкретная практическая рекомендация.",
      "Совет 2 - еще один полезный совет для работы с темой сна.",
      "Совет 3 - дополнительная рекомендация."
    ],
    "exercises": [
      "Упражнение 1 - конкретная практика (например, техника дыхания или медитация).",
      "Упражнение 2 - другое полезное упражнение для проработки темы.",
      "Упражнение 3 - дополнительная практика для закрепления."
    ]
  }
}"""
        )
    
    parts.append(
        "\n\nОБЯЗАТЕЛЬНО соблюдай точное количество пунктов и структуру JSON!"
    )
    parts.append(
        "Отвечай ТОЛЬКО валидным JSON, без текста до и после."
    )

    return "\n".join(parts)
