from config import settings
from src.models import DreamRequest, DreamContext


def build_prompt(request: DreamRequest) -> str:
    """Build user prompt from dream request"""
    parts = [f"Сон: {request.dream_text}"]
    
    if request.context:
        context_parts = []
        
        if request.context.emotions:
            context_parts.append(f"Эмоции во сне: {request.context.emotions}")
        
        if request.context.memorable_scene:
            context_parts.append(f"Самая запоминающаяся сцена: {request.context.memorable_scene}")
        
        if request.context.recurring:
            context_parts.append(f"Повторяющиеся элементы: {request.context.recurring}")
        
        if request.context.life_themes:
            themes = ", ".join(request.context.life_themes)
            context_parts.append(f"Актуальные жизненные темы: {themes}")
        
        if request.context.most_memorable:
            context_parts.append(f"Самое яркое воспоминание из сна: {request.context.most_memorable}")
        
        if context_parts:
            parts.append("\nДополнительная информация:")
            parts.extend([f"- {p}" for p in context_parts])
    
    # Add mode instruction
    parts.append("\n")
    if request.mode == "short":
        parts.append(settings.prompts.instruction_short)
    else:
        parts.append(settings.prompts.instruction_detailed)
    
    return "\n".join(parts)
