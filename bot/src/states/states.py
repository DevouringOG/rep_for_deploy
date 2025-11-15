from aiogram.fsm.state import State, StatesGroup


class MainMenuSG(StatesGroup):
    menu = State()


class OnboardingSG(StatesGroup):
    save_consent = State()
    voice_consent = State()
    ask_name = State()
    ask_age = State()


class DreamCollectionSG(StatesGroup):
    collect_dream = State()
    choose_mode = State()

    question_emotions = State()
    question_image = State()
    question_repeat = State()
    question_themes = State()
    question_details = State()


class DreamAnalysisSG(StatesGroup):
    summary = State()
    interpretation = State()
    recommendations = State()
    rating = State()


class HistorySG(StatesGroup):
    list = State()
    view_dream = State()


class AboutSG(StatesGroup):
    info = State()
