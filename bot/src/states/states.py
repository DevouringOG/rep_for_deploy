from aiogram.fsm.state import State, StatesGroup


class MainMenuSG(StatesGroup):
    menu = State()


class OnboardingSG(StatesGroup):
    welcome = State()
    ask_name = State()
    ask_age = State()


class DreamCollectionSG(StatesGroup):
    collect_dream = State()
    choose_mode = State()

    question_emotions = State()
    custom_emotions = State()
    question_image = State()
    question_repeat = State()
    question_themes = State()
    custom_themes = State()
    question_details = State()


class DreamAnalysisSG(StatesGroup):
    interpretation = State()
    recommendations = State()


class HistorySG(StatesGroup):
    list = State()
    view_info = State()
    view_interpretation = State()
    view_recommendations = State()
    delete_confirm = State()


class AboutSG(StatesGroup):
    info = State()


class SettingsSG(StatesGroup):
    main = State()
    voice = State()
