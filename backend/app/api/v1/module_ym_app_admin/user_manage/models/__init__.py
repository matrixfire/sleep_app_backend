"""用户管理模块模型包

按业务域拆分：
- log: 用户行为日志（浏览、播放、收藏、分享、登录）
- record: 用户业务记录（睡眠、小憩、呼吸、专注、冥想）
- preference: 用户偏好设置
- mix: 用户混音
- favorite: 用户收藏
- terminal: 终端用户
"""

from .favorite import UserFavoriteModel
from .history_latest import UserHistoryLatestModel
from .log import (
    UserBrowseLogModel,
    UserFavoriteLogModel,
    UserLoginLogModel,
    UserPlayLogModel,
    UserShareLogModel,
)
from .mix import UserMixItemModel, UserMixModel
from .preference import UserPreferenceModel
from .user_identity import TerminalUserIdentityModel
from .record import (
    UserBreathRecordModel,
    UserFocusRecordModel,
    UserFocusRecordTagModel,
    UserMeditationRecordModel,
    UserNapRecordModel,
    UserSleepRecordModel,
)
from .user import TerminalUserModel

__all__ = [
    # 日志
    "UserBrowseLogModel",
    "UserPlayLogModel",
    "UserFavoriteLogModel",
    "UserShareLogModel",
    "UserLoginLogModel",
    # 收藏
    "UserFavoriteModel",
    "UserHistoryLatestModel",
    # 记录
    "UserSleepRecordModel",
    "UserNapRecordModel",
    "UserBreathRecordModel",
    "UserFocusRecordModel",
    "UserFocusRecordTagModel",
    "UserMeditationRecordModel",
    # 偏好
    "UserPreferenceModel",
    # 混音
    "UserMixModel",
    "UserMixItemModel",
    # 终端用户
    "TerminalUserModel",
    "TerminalUserIdentityModel",
]
