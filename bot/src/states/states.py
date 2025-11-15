from aiogram.fsm.state import State, StatesGroup


class MainMenuSG(StatesGroup):
    """Main menu"""
    menu = State()


class OnboardingSG(StatesGroup):
    """Onboarding flow states"""
    save_consent = State()
    voice_consent = State()
    ask_name = State()
    ask_age = State()


class DreamCollectionSG(StatesGroup):
    """Dream collection states"""
    collect_dream = State()
    choose_mode = State()
    
    # Detailed mode questions
    question_emotions = State()
    question_image = State()
    question_repeat = State()
    question_themes = State()
    question_details = State()


class DreamAnalysisSG(StatesGroup):
    """Dream analysis viewing states"""
    summary = State()
    interpretation = State()
    recommendations = State()
    rating = State()


class HistorySG(StatesGroup):
    """History viewing states"""
    list = State()
    view_dream = State()


class AboutSG(StatesGroup):
    """About bot states"""
    info = State()
