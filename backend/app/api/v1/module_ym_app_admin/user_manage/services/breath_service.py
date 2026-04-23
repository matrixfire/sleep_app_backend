from typing import Any


class TerminalBreathPreferenceService:
    """呼吸偏好能力（独立服务）。"""

    FIELDS = (
        "is_breath_on",
        "breath_duration",
        "is_breath_sound_on",
        "is_breath_vibrate_on",
        "breath_sound_url",
        "breath_sound_bg",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}
