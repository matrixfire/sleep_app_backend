from .identity_repository import TerminalUserIdentityCRUD
from .log_repository import (
    UserBrowseLogCRUD,
    UserFavoriteCurrentCRUD,
    UserFavoriteLogCRUD,
    UserLoginLogCRUD,
    UserPlayLogCRUD,
    UserShareLogCRUD,
)
from .preference_repository import UserPreferenceCRUD
from .user_repository import TerminalUserAdminCRUD, TerminalUserCRUD

__all__ = [
    "TerminalUserCRUD",
    "TerminalUserAdminCRUD",
    "TerminalUserIdentityCRUD",
    "UserPreferenceCRUD",
    "UserFavoriteCurrentCRUD",
    "UserFavoriteLogCRUD",
    "UserPlayLogCRUD",
    "UserBrowseLogCRUD",
    "UserShareLogCRUD",
    "UserLoginLogCRUD",
]
