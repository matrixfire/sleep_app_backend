from typing import Any


class TerminalMeditationPreferenceService:
    """冥想偏好能力（独立服务）。"""

    FIELDS = ("is_meditation_on",)

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}
