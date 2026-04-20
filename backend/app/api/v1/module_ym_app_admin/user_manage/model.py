"""用户管理模块模型

已拆分为子模块：
- models.log: 日志类模型
- models.record: 记录类模型
- models.preference: 偏好设置
- models.mix: 混音相关
- models.favorite: 收藏相关
- models.terminal: 终端用户

此文件保留用于向后兼容，新代码请直接使用 models 子模块导入
"""

from .models import *  # noqa: F401, F403
from .models import (
    UserBrowseLogModel,
    UserFavoriteLogModel,
    UserFavoriteModel,
    UserLoginLogModel,
    UserMixItemModel,
    UserMixModel,
    UserNapRecordModel,
    UserPlayLogModel,
    UserPreferenceModel,
    UserShareLogModel,
    UserSleepRecordModel,
    UserBreathRecordModel,
    UserFocusRecordModel,
    UserFocusRecordTagModel,
    UserMeditationRecordModel,
    TerminalUserModel,
)

__all__ = [
    "UserBrowseLogModel",
    "UserPlayLogModel",
    "UserFavoriteLogModel",
    "UserShareLogModel",
    "UserLoginLogModel",
    "UserFavoriteModel",
    "UserSleepRecordModel",
    "UserNapRecordModel",
    "UserBreathRecordModel",
    "UserFocusRecordModel",
    "UserFocusRecordTagModel",
    "UserMeditationRecordModel",
    "UserPreferenceModel",
    "UserMixModel",
    "UserMixItemModel",
    "TerminalUserModel",
]
