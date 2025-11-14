from aiogram.fsm.state import State, StatesGroup


class OnboardingSG(StatesGroup):
    """Onboarding flow states"""
    welcome = State()
    consent_save = State()
    consent_voice = State()
    nickname = State()
    age = State()


class DreamCollectionSG(StatesGroup):
    """Dream collection states"""
    mode_select = State()
    dream_text = State()
    
    # Detailed mode questions
    emotions = State()
    memorable_scene = State()
    recurring = State()
    life_themes = State()
    most_memorable = State()


class DreamAnalysisSG(StatesGroup):
    """Dream analysis viewing states"""
    summary = State()
    interpretation = State()
    recommendations = State()
    rating = State()
    edit_dream = State()


class HistorySG(StatesGroup):
    """History viewing states"""
    list = State()
    view_dream = State()


class AboutSG(StatesGroup):
    """About bot states"""
    info = State()
