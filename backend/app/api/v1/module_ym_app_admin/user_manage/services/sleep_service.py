from typing import Any


class TerminalSleepPreferenceService:
    """睡眠偏好能力（独立服务）。"""

    FIELDS = (
        "is_sleep_on",
        "sleep_volume",
        "sleep_alarm_url",
        "sleep_alarm_bg",
        "sleep_wake_url",
        "sleep_wake_bg",
        "sleep_sound_url",
        "sleep_sound_bg",
        "is_sleep_vibrate_on",
        "is_sleep_auto_play",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}
