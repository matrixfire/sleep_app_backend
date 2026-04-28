from datetime import date, datetime

from fastapi import Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.module_ym_app_admin.user_manage.models.user import TerminalUserModel
from app.common.enums import QueueEnum
from app.core.validator import DateTimeStr


class TerminalAuthSchema(BaseModel):
    """终端用户鉴权上下文（与运营端 AuthSchema 分离，避免混用 UserModel）"""

    model_config = ConfigDict(arbitrary_types_allowed=True)

    user: TerminalUserModel | None = Field(default=None, description="终端用户")
    check_data_scope: bool = Field(default=False, description="必须保持 False，避免走运营端数据权限")
    db: AsyncSession = Field(description="数据库会话")


class WeChatLoginInSchema(BaseModel):
    """微信小程序登录"""

    code: str = Field(..., min_length=1, description="wx.login 获取的 code")


class PhoneCodeSendInSchema(BaseModel):
    """APP 手机验证码发送请求。"""

    phone: str = Field(
        ...,
        min_length=11,
        max_length=20,
        description="手机号（目前按中国大陆手机号校验）",
    )
    scene: str | None = Field(
        default="app_login",
        max_length=32,
        description="业务场景，默认 app_login",
    )


class PhoneCodeSendOutSchema(BaseModel):
    """验证码发送结果。"""

    cooldown_seconds: int = Field(..., description="允许再次发送前的冷却时间（秒）")
    expire_seconds: int = Field(..., description="验证码有效期（秒）")
    status_code: int = Field(default=200, description="业务数据内状态码，便于前端解构")


class PhoneLoginOutSchema(BaseModel):
    """APP 手机验证码登录响应数据。"""

    access_token: str = Field(..., min_length=1, description="访问 token")
    refresh_token: str = Field(..., min_length=1, description="刷新 token")
    token_type: str = Field(default="Bearer", description="token 类型")
    expires_in: int = Field(..., gt=0, description="过期时间(秒)")
    status_code: int = Field(default=200, description="业务数据内状态码，便于前端解构")


class PhoneLoginInSchema(BaseModel):
    """APP 手机验证码登录请求。"""

    phone: str = Field(
        ...,
        min_length=11,
        max_length=20,
        description="手机号（目前按中国大陆手机号校验）",
    )
    code: str = Field(..., min_length=4, max_length=4, description="短信验证码（4位数字）")
    scene: str | None = Field(
        default="app_login",
        max_length=32,
        description="业务场景，默认 app_login",
    )


class TerminalProfileOutSchema(BaseModel):
    """终端用户资料（对外展示）"""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="用户ID")
    openid: str = Field(..., description="微信 openid")
    nickname: str | None = Field(default=None, description="昵称")
    avatar_url: str | None = Field(default=None, description="头像")
    gender: str = Field(default="0", description="性别 0未知 1男 2女")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, description="手机号（预留）")
    last_login: datetime | None = Field(default=None, description="最近登录时间")


class TerminalProfileUpdateSchema(BaseModel):
    """更新个人资料（仅允许改安全字段）"""

    model_config = ConfigDict(extra="forbid")

    nickname: str | None = Field(default=None, max_length=64, description="昵称")
    avatar_url: str | None = Field(default=None, max_length=512, description="头像 URL")
    gender: str | None = Field(default=None, description="0/1/2")
    birthday: date | None = Field(default=None, description="生日")

    @field_validator("gender")
    @classmethod
    def gender_ok(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v not in ("0", "1", "2"):
            raise ValueError("gender 必须为 0、1 或 2")
        return v


class TerminalPreferenceOutSchema(BaseModel):
    """终端用户首页空间偏好（v0.1）。"""

    pref_sound_id: int | None = Field(default=None, description="偏好声音 ID")
    is_sleep_on: int = Field(default=1, description="睡眠开关：0关 1开")
    is_nap_on: int = Field(default=1, description="小憩开关：0关 1开")
    is_focus_on: int = Field(default=1, description="专注开关：0关 1开")
    is_breath_on: int = Field(default=1, description="呼吸开关：0关 1开")
    is_meditation_on: int = Field(default=1, description="冥想开关：0关 1开")
    is_mix_play_on: int = Field(default=1, description="与其他音乐同时播放开关：0关 1开")
    sleep_volume: int | None = Field(default=None, description="睡眠音量 0-100")
    sleep_alarm_url: str | None = Field(default=None, description="睡眠闹铃音频地址")
    sleep_alarm_bg: str | None = Field(default=None, description="睡眠闹铃背景图")
    sleep_wake_url: str | None = Field(default=None, description="睡眠唤醒音频地址")
    sleep_wake_bg: str | None = Field(default=None, description="睡眠唤醒背景图")
    sleep_sound_url: str | None = Field(default=None, description="睡眠声音地址")
    sleep_sound_bg: str | None = Field(default=None, description="睡眠声音背景图")
    is_sleep_vibrate_on: int = Field(default=0, description="睡眠震动开关：0关 1开")
    is_sleep_auto_play: int = Field(default=0, description="睡眠自动播放开关：0关 1开")
    nap_volume: int | None = Field(default=None, description="小憩音量 0-100")
    nap_alarm_url: str | None = Field(default=None, description="小憩闹铃音频地址")
    nap_alarm_bg: str | None = Field(default=None, description="小憩闹铃背景图")
    nap_sound_url: str | None = Field(default=None, description="小憩声音地址")
    nap_sound_bg: str | None = Field(default=None, description="小憩声音背景图")
    is_nap_vibrate_on: int = Field(default=0, description="小憩震动开关：0关 1开")
    is_nap_auto_play: int = Field(default=0, description="小憩自动播放开关：0关 1开")
    focus_duration: int | None = Field(default=None, description="专注时长（分钟）")
    focus_tag_ids: str | None = Field(default=None, description="专注标签 ID（逗号分隔）")
    breath_duration: int | None = Field(default=None, description="呼吸时长（分钟）")
    focus_mode: str | None = Field(default=None, description="专注模式")
    focus_music_url: str | None = Field(default=None, description="专注音乐地址")
    focus_music_bg: str | None = Field(default=None, description="专注音乐背景图")
    tomato_short_rest: int | None = Field(default=None, description="番茄短休息（分钟）")
    tomato_long_rest: int | None = Field(default=None, description="番茄长休息（分钟）")
    is_breath_sound_on: int = Field(default=1, description="呼吸声音开关：0关 1开")
    is_breath_vibrate_on: int = Field(default=0, description="呼吸震动开关：0关 1开")
    breath_sound_url: str | None = Field(default=None, description="呼吸声音地址")
    breath_sound_bg: str | None = Field(default=None, description="呼吸声音背景图")


class TerminalHomepagePreferenceSixOutSchema(BaseModel):
    """终端首页偏好（仅 6 个开关点位）。"""

    is_mix_play_on: int = Field(default=1, description="与其他音乐同时播放开关：0关 1开")
    is_focus_on: int = Field(default=1, description="专注开关：0关 1开")
    is_sleep_on: int = Field(default=1, description="睡眠开关：0关 1开")
    is_nap_on: int = Field(default=1, description="小憩开关：0关 1开")
    is_breath_on: int = Field(default=1, description="呼吸开关：0关 1开")
    is_meditation_on: int = Field(default=1, description="冥想开关：0关 1开")


class TerminalHomepagePreferenceSixUpdateSchema(BaseModel):
    """终端首页偏好更新（仅 6 个开关点位）。"""

    model_config = ConfigDict(extra="forbid")

    is_mix_play_on: int | None = Field(default=None, description="与其他音乐同时播放开关：0关 1开")
    is_focus_on: int | None = Field(default=None, description="专注开关：0关 1开")
    is_sleep_on: int | None = Field(default=None, description="睡眠开关：0关 1开")
    is_nap_on: int | None = Field(default=None, description="小憩开关：0关 1开")
    is_breath_on: int | None = Field(default=None, description="呼吸开关：0关 1开")
    is_meditation_on: int | None = Field(default=None, description="冥想开关：0关 1开")

    @field_validator(
        "is_mix_play_on",
        "is_focus_on",
        "is_sleep_on",
        "is_nap_on",
        "is_breath_on",
        "is_meditation_on",
    )
    @classmethod
    def switch_flag_ok(cls, v: int | None) -> int | None:
        if v is None:
            return v
        if v not in (0, 1):
            raise ValueError("开关字段仅支持 0 或 1")
        return v


class TerminalPreferenceUpdateSchema(BaseModel):
    """终端用户首页空间偏好更新（v0.1）。"""

    model_config = ConfigDict(extra="forbid")

    pref_sound_id: int | None = Field(default=None, ge=1, description="偏好声音 ID")
    is_sleep_on: int | None = Field(default=None, description="睡眠开关：0关 1开")
    is_nap_on: int | None = Field(default=None, description="小憩开关：0关 1开")
    is_focus_on: int | None = Field(default=None, description="专注开关：0关 1开")
    is_breath_on: int | None = Field(default=None, description="呼吸开关：0关 1开")
    is_meditation_on: int | None = Field(default=None, description="冥想开关：0关 1开")
    is_mix_play_on: int | None = Field(default=None, description="与其他音乐同时播放开关：0关 1开")
    sleep_volume: int | None = Field(default=None, ge=0, le=100, description="睡眠音量 0-100")
    sleep_alarm_url: str | None = Field(default=None, max_length=255, description="睡眠闹铃音频地址")
    sleep_alarm_bg: str | None = Field(default=None, max_length=255, description="睡眠闹铃背景图")
    sleep_wake_url: str | None = Field(default=None, max_length=255, description="睡眠唤醒音频地址")
    sleep_wake_bg: str | None = Field(default=None, max_length=255, description="睡眠唤醒背景图")
    sleep_sound_url: str | None = Field(default=None, max_length=255, description="睡眠声音地址")
    sleep_sound_bg: str | None = Field(default=None, max_length=255, description="睡眠声音背景图")
    is_sleep_vibrate_on: int | None = Field(default=None, description="睡眠震动开关：0关 1开")
    is_sleep_auto_play: int | None = Field(default=None, description="睡眠自动播放开关：0关 1开")
    nap_volume: int | None = Field(default=None, ge=0, le=100, description="小憩音量 0-100")
    nap_alarm_url: str | None = Field(default=None, max_length=255, description="小憩闹铃音频地址")
    nap_alarm_bg: str | None = Field(default=None, max_length=255, description="小憩闹铃背景图")
    nap_sound_url: str | None = Field(default=None, max_length=255, description="小憩声音地址")
    nap_sound_bg: str | None = Field(default=None, max_length=255, description="小憩声音背景图")
    is_nap_vibrate_on: int | None = Field(default=None, description="小憩震动开关：0关 1开")
    is_nap_auto_play: int | None = Field(default=None, description="小憩自动播放开关：0关 1开")
    focus_duration: int | None = Field(default=None, ge=1, le=1440, description="专注时长（分钟）")
    focus_tag_ids: str | None = Field(default=None, max_length=255, description="专注标签 ID（逗号分隔）")
    breath_duration: int | None = Field(default=None, ge=1, le=1440, description="呼吸时长（分钟）")
    focus_mode: str | None = Field(default=None, max_length=32, description="专注模式")
    focus_music_url: str | None = Field(default=None, max_length=255, description="专注音乐地址")
    focus_music_bg: str | None = Field(default=None, max_length=255, description="专注音乐背景图")
    tomato_short_rest: int | None = Field(default=None, ge=1, le=240, description="番茄短休息（分钟）")
    tomato_long_rest: int | None = Field(default=None, ge=1, le=240, description="番茄长休息（分钟）")
    is_breath_sound_on: int | None = Field(default=None, description="呼吸声音开关：0关 1开")
    is_breath_vibrate_on: int | None = Field(default=None, description="呼吸震动开关：0关 1开")
    breath_sound_url: str | None = Field(default=None, max_length=255, description="呼吸声音地址")
    breath_sound_bg: str | None = Field(default=None, max_length=255, description="呼吸声音背景图")

    @field_validator(
        "is_sleep_on",
        "is_nap_on",
        "is_focus_on",
        "is_breath_on",
        "is_meditation_on",
        "is_mix_play_on",
        "is_sleep_vibrate_on",
        "is_sleep_auto_play",
        "is_nap_vibrate_on",
        "is_nap_auto_play",
        "is_breath_sound_on",
        "is_breath_vibrate_on",
    )
    @classmethod
    def switch_flag_ok(cls, v: int | None) -> int | None:
        if v is None:
            return v
        if v not in (0, 1):
            raise ValueError("开关字段仅支持 0 或 1")
        return v


class TerminalDashboardHeaderSchema(BaseModel):
    """终端首页统计：用户头部信息。"""

    nickname: str = Field(default="MF用户", description="用户昵称")
    avatar_url: str | None = Field(default=None, description="头像")
    days_with_mf: int = Field(default=1, description="与 MF 相遇天数（最小为 1）")


class TerminalDashboardSleepCardSchema(BaseModel):
    """终端首页统计：睡眠卡片。"""

    avg_minutes: int = Field(default=0, description="平均睡眠时长（分钟）")
    avg_quality: int = Field(default=0, description="平均睡眠质量（0-100）")
    total_minutes: int = Field(default=0, description="累计睡眠分钟数")


class TerminalDashboardMeditationCardSchema(BaseModel):
    """终端首页统计：冥想卡片。"""

    avg_minutes: int = Field(default=0, description="平均冥想时长（分钟）")
    avg_count: int = Field(default=0, description="平均冥想次数（按有记录日期平均）")
    total_minutes: int = Field(default=0, description="累计冥想分钟数")


class TerminalDashboardFocusCardSchema(BaseModel):
    """终端首页统计：专注卡片。"""

    avg_minutes: int = Field(default=0, description="平均专注时长（分钟）")
    avg_count: int = Field(default=0, description="平均专注次数（按有记录日期平均）")
    total_minutes: int = Field(default=0, description="累计专注分钟数")


class TerminalDashboardOutSchema(BaseModel):
    """终端首页统计聚合响应。"""

    header: TerminalDashboardHeaderSchema
    sleep: TerminalDashboardSleepCardSchema
    meditation: TerminalDashboardMeditationCardSchema
    focus: TerminalDashboardFocusCardSchema


class TerminalAdminDashboardOverviewSchema(BaseModel):
    """运营端看板：用户概览。"""

    last_login_time: datetime | None = Field(default=None, description="最近登录时间")
    register_time: datetime | None = Field(default=None, description="注册时间")
    status: str = Field(default="0", description="状态：0正常 1封禁 2已注销")
    status_text: str = Field(default="正常", description="状态文案")


class TerminalAdminDashboardEngagementSchema(BaseModel):
    """运营端看板：打卡行为聚合。"""

    sleep_record_total: int = Field(default=0, ge=0, description="累计睡眠记录数")
    nap_record_total: int = Field(default=0, ge=0, description="累计小憩记录数")
    focus_record_total: int = Field(default=0, ge=0, description="累计专注记录数")
    meditation_record_total: int = Field(default=0, ge=0, description="累计冥想记录数")
    breath_record_total: int = Field(default=0, ge=0, description="累计呼吸记录数")


class TerminalAdminDashboardInteractionSchema(BaseModel):
    """运营端看板：互动数据聚合。"""

    feedback_total: int = Field(default=0, ge=0, description="累计留言数")
    feedback_unread_total: int = Field(default=0, ge=0, description="未读留言数")
    favorite_total: int = Field(default=0, ge=0, description="当前收藏数")
    history_total: int = Field(default=0, ge=0, description="当前历史聚合条目数")


class TerminalAdminDashboardRecentActivitySchema(BaseModel):
    """运营端看板：最近行为时间。"""

    last_feedback_time: datetime | None = Field(default=None, description="最近留言时间")
    last_play_time: datetime | None = Field(default=None, description="最近播放时间")
    last_browse_time: datetime | None = Field(default=None, description="最近浏览时间")


class TerminalAdminDashboardOutSchema(BaseModel):
    """运营端用户 Dashboard 聚合响应。"""

    user_id: int = Field(..., description="终端用户ID")
    overview: TerminalAdminDashboardOverviewSchema
    engagement_summary: TerminalAdminDashboardEngagementSchema
    interaction_summary: TerminalAdminDashboardInteractionSchema
    recent_activity: TerminalAdminDashboardRecentActivitySchema


class TerminalUserStatusActionInSchema(BaseModel):
    """运营端状态动作入参。"""

    operator_remark: str | None = Field(default=None, max_length=255, description="操作备注")
    ban_reason: str | None = Field(default=None, max_length=255, description="封禁原因")


class TerminalUserStatusActionOutSchema(BaseModel):
    """运营端状态动作出参。"""

    user_id: int = Field(..., description="终端用户ID")
    from_status: str = Field(..., description="变更前状态")
    to_status: str = Field(..., description="变更后状态")
    effective_at: datetime = Field(..., description="生效时间")
    operator_id: int = Field(..., description="操作人ID")


class TerminalUserCreateSchema(BaseModel):
    """内部创建终端用户（微信首登）"""

    openid: str = Field(..., min_length=1)
    unionid: str | None = None
    register_source: str | None = Field(
        default="miniprogram",
        max_length=32,
        description="注册来源：miniprogram=小程序，app=APP",
    )


class TerminalUserAdminUpdateSchema(BaseModel):
    """运营端：修改终端用户（不含 openid，避免破坏微信绑定）"""

    nickname: str | None = Field(default=None, max_length=64, description="昵称")
    avatar_url: str | None = Field(default=None, max_length=512, description="头像 URL")
    gender: str | None = Field(default=None, description="0/1/2")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, max_length=20, description="手机号")
    description: str | None = Field(default=None, description="备注")
    unionid: str | None = Field(default=None, max_length=64, description="微信 unionid")

    @field_validator("gender")
    @classmethod
    def gender_ok(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if v not in ("0", "1", "2"):
            raise ValueError("gender 必须为 0、1 或 2")
        return v


class TerminalUserAdminOutSchema(BaseModel):
    """运营端：终端用户列表/详情字段（含审计字段；对齐平台用户管理原型扩展字段）"""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="主键")
    uuid: str = Field(..., description="UUID")
    member_account: str = Field(
        default="",
        description="会员账号展示字段，当前与 uuid 一致，供前端列表「会员账号」列使用",
    )
    openid: str = Field(..., description="微信 openid")
    unionid: str | None = Field(default=None, description="微信 unionid")
    nickname: str | None = Field(default=None, description="昵称")
    avatar_url: str | None = Field(default=None, description="头像")
    gender: str = Field(default="0", description="性别 0未知 1男 2女")
    birthday: date | None = Field(default=None, description="生日")
    phone: str | None = Field(default=None, description="手机号")
    register_source: str | None = Field(
        default=None, description="注册来源：miniprogram=小程序 app=APP，历史数据可为空"
    )
    last_login: datetime | None = Field(default=None, description="最近登录时间")
    os_info: str | None = Field(
        default=None, description="最近登录操作系统/UA（来自 user_login_log）"
    )
    is_online: int = Field(
        default=0, description="在线状态：0离线 1在线 2已注销"
    )
    status: str = Field(default="0", description="0启用 1停用")
    description: str | None = Field(default=None, description="备注")
    created_time: datetime = Field(..., description="创建时间")
    updated_time: datetime = Field(..., description="更新时间")


class TerminalUserDetailBasicInfoSchema(BaseModel):
    """用户详情页：基础信息区块。"""

    id: int = Field(..., description="用户主键 ID")
    member_account: str = Field(default="", description="会员账号展示值")
    nickname: str | None = Field(default=None, description="昵称")
    gender: str | None = Field(default=None, description="性别原始值 0/1/2")
    gender_text: str | None = Field(default=None, description="性别文案")
    phone: str | None = Field(default=None, description="手机号")
    register_source: str | None = Field(default=None, description="注册来源原始值")
    register_source_text: str | None = Field(default=None, description="注册来源文案")
    birthday: date | None = Field(default=None, description="生日")
    register_time: datetime = Field(..., description="注册时间")
    last_login_time: datetime | None = Field(default=None, description="最后登录时间")
    last_login_location: str | None = Field(default=None, description="最后登录地址")
    register_location: str | None = Field(default=None, description="注册地（当前无数据源时为 null）")
    status: str = Field(default="0", description="状态原始值 0启用 1停用")
    status_text: str = Field(default="启用", description="状态文案")
    avatar_url: str | None = Field(default=None, description="头像地址")
    os_info: str | None = Field(default=None, description="最近登录设备/系统信息")
    is_online: int = Field(default=0, description="在线状态：0离线 1在线 2已注销")


class TerminalUserDetailHomepagePreferenceSchema(BaseModel):
    """用户详情页：主页偏好设置区块。"""

    home_background_image: str | None = Field(
        default=None, description="主页背景图（当前暂无专属字段，默认 null）"
    )
    selected_sound_id: int | None = Field(default=None, description="首页选中声音 ID")
    selected_sound_name: str | None = Field(
        default=None, description="首页选中声音名称（当前暂无名称映射，默认 null）"
    )
    sleep_enabled: bool = Field(default=False, description="睡眠模块开关")
    nap_enabled: bool = Field(default=False, description="小憩模块开关")
    focus_enabled: bool = Field(default=False, description="专注模块开关")
    breath_enabled: bool = Field(default=False, description="呼吸模块开关")
    meditation_enabled: bool = Field(default=False, description="冥想模块开关")
    mix_play_enabled: bool = Field(default=False, description="与其它音乐同时播放")


class TerminalUserDetailSleepUsageSchema(BaseModel):
    """用户详情页：睡眠功能使用设置。"""

    alarm_enabled: bool = Field(default=False, description="闹铃是否开启（由闹铃资源是否存在推断）")
    alarm_url: str | None = Field(default=None, description="闹铃音频")
    vibration_enabled: bool = Field(default=False, description="震动开关")
    volume: int | None = Field(default=None, description="音量")
    wake_url: str | None = Field(default=None, description="唤醒曲")
    auto_play: bool = Field(default=False, description="自动播放")


class TerminalUserDetailNapUsageSchema(BaseModel):
    """用户详情页：小憩功能使用设置。"""

    alarm_enabled: bool = Field(default=False, description="闹铃是否开启（由闹铃资源是否存在推断）")
    alarm_url: str | None = Field(default=None, description="闹铃音频")
    vibration_enabled: bool = Field(default=False, description="震动开关")
    volume: int | None = Field(default=None, description="音量")
    sound_url: str | None = Field(default=None, description="小憩声音")
    auto_play: bool = Field(default=False, description="自动播放")


class TerminalUserDetailFocusUsageSchema(BaseModel):
    """用户详情页：专注功能使用设置。"""

    duration_minutes: int | None = Field(default=None, description="时长（分钟）")
    tag_ids: str | None = Field(default=None, description="标签 ID 列表，逗号分隔")
    mode: str | None = Field(default=None, description="模式")
    short_rest_minutes: int | None = Field(default=None, description="短休息（分钟）")
    long_rest_minutes: int | None = Field(default=None, description="长休息（分钟）")
    music_url: str | None = Field(default=None, description="专注音乐")


class TerminalUserDetailBreathUsageSchema(BaseModel):
    """用户详情页：呼吸功能使用设置。"""

    duration_minutes: int | None = Field(default=None, description="时长（分钟）")
    sound_enabled: bool = Field(default=False, description="呼吸声音开关")
    vibration_enabled: bool = Field(default=False, description="震动开关")
    sound_url: str | None = Field(default=None, description="呼吸声音")
    mode: str | None = Field(default=None, description="模式（当前无独立字段，默认 null）")


class TerminalUserDetailFunctionUsageSchema(BaseModel):
    """用户详情页：功能使用设置区块。"""

    sleep: TerminalUserDetailSleepUsageSchema
    nap: TerminalUserDetailNapUsageSchema
    focus: TerminalUserDetailFocusUsageSchema
    breath: TerminalUserDetailBreathUsageSchema


class TerminalUserDetailOutSchema(BaseModel):
    """用户详情页聚合响应。"""

    basic_info: TerminalUserDetailBasicInfoSchema
    homepage_preference: TerminalUserDetailHomepagePreferenceSchema
    function_usage: TerminalUserDetailFunctionUsageSchema


class TerminalFavoriteLogTriggerSchema(BaseModel):
    """终端：收藏行为触发（写 user_favorite_log）。"""

    sound_id: int = Field(..., ge=1, description="声音 ID")
    action: int = Field(..., description="1 收藏 2 取消")
    sound_name: str | None = Field(default=None, max_length=100, description="声音名快照（可选）")
    channel_name: str | None = Field(default=None, max_length=50, description="频道名快照（可选）")
    category_path: str | None = Field(default=None, max_length=255, description="分类路径快照（可选）")

    @field_validator("action")
    @classmethod
    def action_ok(cls, v: int) -> int:
        if v not in (1, 2):
            raise ValueError("action 必须为 1（收藏）或 2（取消）")
        return v


class TerminalPlayLogTriggerSchema(BaseModel):
    """终端：播放行为触发（写 user_play_log）。"""

    sound_id: int = Field(..., ge=1, description="声音 ID")
    audio_id: int | None = Field(default=None, ge=1, description="音频 ID（可选）")
    progress: int | None = Field(default=None, ge=0, description="播放进度（秒，可选）")
    duration: int | None = Field(default=None, ge=0, description="总时长（秒，可选）")
    sound_name: str | None = Field(default=None, max_length=100, description="声音名快照（可选）")
    channel_name: str | None = Field(default=None, max_length=50, description="频道名快照（可选）")
    category_path: str | None = Field(default=None, max_length=255, description="分类路径快照（可选）")
    resource_type: str | None = Field(default=None, max_length=32, description="资源类型（可选）")
    resource_id: str | None = Field(default=None, max_length=64, description="资源ID（可选）")
    resource_title: str | None = Field(default=None, max_length=255, description="资源标题快照（可选）")
    resource_cover_url: str | None = Field(
        default=None, max_length=255, description="资源封面URL快照（可选）"
    )
    category_code: str | None = Field(default=None, max_length=64, description="分类编码（可选）")


class TerminalBrowseLogTriggerSchema(BaseModel):
    """终端：浏览行为触发（写 user_browse_log）。"""

    sound_id: int = Field(..., ge=1, description="声音 ID")
    sound_name: str | None = Field(default=None, max_length=100, description="声音名快照（可选）")
    channel_name: str | None = Field(default=None, max_length=50, description="频道名快照（可选）")
    category_path: str | None = Field(default=None, max_length=255, description="分类路径快照（可选）")
    resource_type: str | None = Field(default=None, max_length=32, description="资源类型（可选）")
    resource_id: str | None = Field(default=None, max_length=64, description="资源ID（可选）")
    resource_title: str | None = Field(default=None, max_length=255, description="资源标题快照（可选）")
    resource_cover_url: str | None = Field(
        default=None, max_length=255, description="资源封面URL快照（可选）"
    )
    category_code: str | None = Field(default=None, max_length=64, description="分类编码（可选）")


class TerminalShareLogTriggerSchema(BaseModel):
    """终端：分享行为触发（写 user_share_log）。"""

    sound_id: int = Field(..., ge=1, description="声音 ID")
    share_type: str | None = Field(default=None, max_length=20, description="分享类型（可选）")
    sound_name: str | None = Field(default=None, max_length=100, description="声音名快照（可选）")
    channel_name: str | None = Field(default=None, max_length=50, description="频道名快照（可选）")
    category_path: str | None = Field(default=None, max_length=255, description="分类路径快照（可选）")


class TerminalUserQueryParam:
    """运营端：终端用户分页列表查询参数"""

    def __init__(
        self,
        openid: str | None = Query(None, description="openid 模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        unionid: str | None = Query(None, description="unionid 模糊"),
        status: str | None = Query(None, description="状态 0启用 1停用"),
        register_time_start: DateTimeStr | None = Query(
            None,
            description="注册时间起（别名参数）",
            examples=["2025-01-01 00:00:00"],
        ),
        register_time_end: DateTimeStr | None = Query(
            None,
            description="注册时间止（别名参数）",
            examples=["2025-12-31 23:59:59"],
        ),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="创建时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
        updated_time: list[DateTimeStr] | None = Query(
            None,
            description="更新时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
        last_login: list[DateTimeStr] | None = Query(
            None,
            description="最近登录时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
        online_status: str | None = Query(
            None,
            description="在线状态筛选：1=当前在线（有有效会话）0=离线 2=已注销",
        ),
    ) -> None:
        self.openid = (QueueEnum.like.value, openid)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.unionid = (QueueEnum.like.value, unionid)
        self.status = (QueueEnum.eq.value, status)
        self.online_status = online_status
        if register_time_start and register_time_end:
            self.created_time = (QueueEnum.between.value, (register_time_start, register_time_end))
        elif created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))
        if updated_time and len(updated_time) == 2:
            self.updated_time = (QueueEnum.between.value, (updated_time[0], updated_time[1]))
        if last_login and len(last_login) == 2:
            self.last_login = (QueueEnum.between.value, (last_login[0], last_login[1]))


class TerminalFavoriteLogQueryParam:
    """运营端：终端用户收藏行为日志查询参数"""

    def __init__(
        self,
        username: str | None = Query(None, description="用户名模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        sound_name: str | None = Query(None, description="声音名模糊"),
        channel_name: str | None = Query(None, description="频道模糊"),
        action: int | None = Query(None, description="操作 1收藏 2取消"),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="行为时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.username = (QueueEnum.like.value, username)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.sound_name = (QueueEnum.like.value, sound_name)
        self.channel_name = (QueueEnum.like.value, channel_name)
        self.action = (QueueEnum.eq.value, action)
        if created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))


class TerminalPlayLogQueryParam:
    """运营端：终端用户播放日志查询参数"""

    def __init__(
        self,
        username: str | None = Query(None, description="用户名模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        sound_name: str | None = Query(None, description="声音名模糊"),
        channel_name: str | None = Query(None, description="频道模糊"),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="行为时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.username = (QueueEnum.like.value, username)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.sound_name = (QueueEnum.like.value, sound_name)
        self.channel_name = (QueueEnum.like.value, channel_name)
        if created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))


class TerminalBrowseLogQueryParam:
    """运营端：终端用户浏览日志查询参数"""

    def __init__(
        self,
        username: str | None = Query(None, description="用户名模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        sound_name: str | None = Query(None, description="声音名模糊"),
        channel_name: str | None = Query(None, description="频道模糊"),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="行为时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.username = (QueueEnum.like.value, username)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.sound_name = (QueueEnum.like.value, sound_name)
        self.channel_name = (QueueEnum.like.value, channel_name)
        if created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))


class TerminalShareLogQueryParam:
    """运营端：终端用户分享日志查询参数"""

    def __init__(
        self,
        username: str | None = Query(None, description="用户名模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        phone: str | None = Query(None, description="手机号模糊"),
        sound_name: str | None = Query(None, description="声音名模糊"),
        channel_name: str | None = Query(None, description="频道模糊"),
        share_type: str | None = Query(None, description="分享类型模糊"),
        created_time: list[DateTimeStr] | None = Query(
            None,
            description="行为时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.username = (QueueEnum.like.value, username)
        self.nickname = (QueueEnum.like.value, nickname)
        self.phone = (QueueEnum.like.value, phone)
        self.sound_name = (QueueEnum.like.value, sound_name)
        self.channel_name = (QueueEnum.like.value, channel_name)
        self.share_type = (QueueEnum.like.value, share_type)
        if created_time and len(created_time) == 2:
            self.created_time = (QueueEnum.between.value, (created_time[0], created_time[1]))


class TerminalLoginLogQueryParam:
    """运营端：终端用户登录记录查询参数"""

    def __init__(
        self,
        username: str | None = Query(None, description="用户名模糊"),
        nickname: str | None = Query(None, description="昵称模糊"),
        ip_address: str | None = Query(None, description="IP 模糊"),
        login_location: str | None = Query(None, description="登录位置模糊"),
        login_type: str | None = Query(None, description="登录类型模糊"),
        os_info: str | None = Query(None, description="操作系统模糊"),
        login_time: list[DateTimeStr] | None = Query(
            None,
            description="登录时间范围",
            examples=["2025-01-01 00:00:00", "2025-12-31 23:59:59"],
        ),
    ) -> None:
        self.username = (QueueEnum.like.value, username)
        self.nickname = (QueueEnum.like.value, nickname)
        self.ip_address = (QueueEnum.like.value, ip_address)
        self.login_location = (QueueEnum.like.value, login_location)
        self.login_type = (QueueEnum.like.value, login_type)
        self.os_info = (QueueEnum.like.value, os_info)
        if login_time and len(login_time) == 2:
            self.login_time = (QueueEnum.between.value, (login_time[0], login_time[1]))


class TerminalFavoriteLogOutSchema(BaseModel):
    """运营端：终端用户收藏行为日志"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    sound_id: int
    nickname: str | None = None
    username: str | None = None
    phone: str | None = None
    gender: int | None = None
    sound_name: str | None = None
    channel_name: str | None = None
    category_path: str | None = None
    action: int
    created_time: datetime


class TerminalPlayLogOutSchema(BaseModel):
    """运营端：终端用户播放日志"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    sound_id: int
    audio_id: int | None = None
    nickname: str | None = None
    username: str | None = None
    phone: str | None = None
    gender: int | None = None
    sound_name: str | None = None
    channel_name: str | None = None
    category_path: str | None = None
    progress: int | None = None
    duration: int | None = None
    created_time: datetime


class TerminalBrowseLogOutSchema(BaseModel):
    """运营端：终端用户浏览日志"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    sound_id: int
    nickname: str | None = None
    username: str | None = None
    phone: str | None = None
    gender: int | None = None
    sound_name: str | None = None
    channel_name: str | None = None
    category_path: str | None = None
    created_time: datetime


class TerminalShareLogOutSchema(BaseModel):
    """运营端：终端用户分享日志"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    sound_id: int
    nickname: str | None = None
    username: str | None = None
    phone: str | None = None
    gender: int | None = None
    sound_name: str | None = None
    channel_name: str | None = None
    category_path: str | None = None
    share_type: str | None = None
    created_time: datetime


class TerminalLoginLogOutSchema(BaseModel):
    """运营端：终端用户登录记录"""

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    username: str | None = None
    nickname: str | None = None
    session_id: str | None = None
    login_type: str | None = None
    ip_address: str | None = None
    login_location: str | None = None
    os_info: str | None = None
    login_time: datetime
    created_time: datetime
