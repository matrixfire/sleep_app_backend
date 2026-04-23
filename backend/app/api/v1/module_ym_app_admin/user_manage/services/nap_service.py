from typing import Any


class TerminalNapPreferenceService:
    """小憩偏好能力（独立服务）。"""

    FIELDS = (
        "is_nap_on",
        "nap_volume",
        "nap_alarm_url",
        "nap_alarm_bg",
        "nap_sound_url",
        "nap_sound_bg",
        "is_nap_vibrate_on",
        "is_nap_auto_play",
    )

    @classmethod
    def filter_payload(cls, payload: dict[str, Any]) -> dict[str, Any]:
        return {k: v for k, v in payload.items() if k in cls.FIELDS}

    @classmethod
    def serialize(cls, pref: Any) -> dict[str, Any]:
        return {k: getattr(pref, k, None) for k in cls.FIELDS}
