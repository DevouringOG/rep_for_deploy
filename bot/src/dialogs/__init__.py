"""Dialogs package"""
from .main_menu import main_menu_dialog
from .onboarding import onboarding_dialog
from .dream_collection import dream_collection_dialog
from .analysis import analysis_dialog
from .history import history_dialog
from .about import about_dialog

__all__ = [
    "main_menu_dialog",
    "onboarding_dialog",
    "dream_collection_dialog",
    "analysis_dialog",
    "history_dialog",
    "about_dialog",
]
