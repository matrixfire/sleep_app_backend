from typing import Any


class TerminalFocusPreferenceService:
    """专注偏好能力（独立服务）。"""

    FIELDS = (
        "is_focus_on",
        "focus_duration",
        "focus_tag_ids",
        "focus_mode",
        "focus_music_url",
        "focus_music_bg",
        "tomato_short_rest",
        "tomato_long_rest",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}
