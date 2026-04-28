from typing import Any

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_ym_app_admin.user_manage.repositories.preference_repository import (
    UserPreferenceCRUD,
)
from app.api.v1.module_ym_app_admin.user_manage.services.breath_service import (
    TerminalBreathPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.focus_service import (
    TerminalFocusPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.meditation_service import (
    TerminalMeditationPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.nap_service import (
    TerminalNapPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.services.sleep_service import (
    TerminalSleepPreferenceService,
)
from app.api.v1.module_ym_app_admin.user_manage.terminal.schema import (
    TerminalAuthSchema,
    TerminalHomepagePreferenceSixOutSchema,
    TerminalHomepagePreferenceSixUpdateSchema,
    TerminalPreferenceOutSchema,
    TerminalPreferenceUpdateSchema,
)
from app.core.exceptions import CustomException


class TerminalPreferenceService:
    """终端首页偏好聚合服务（委托到各能力独立服务）。"""

    HOMEPAGE_SIX_FIELDS = (
        "is_mix_play_on",
        "is_focus_on",
        "is_sleep_on",
        "is_nap_on",
        "is_breath_on",
        "is_meditation_on",
    )

    @staticmethod
    def _to_auth_schema(auth: TerminalAuthSchema) -> AuthSchema:
        return AuthSchema(db=auth.db, user=None, check_data_scope=False)

    @staticmethod
    def _require_user(auth: TerminalAuthSchema) -> None:
        if not auth.user:
            raise CustomException(msg="用户未登录", code=10401, status_code=401)

    @classmethod
    async def _ensure_preference_row(cls, *, auth: TerminalAuthSchema):
        cls._require_user(auth)
        assert auth.user is not None
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.get_by_user_id_crud(auth.user.id)
        if pref:
            return pref
        return await pref_crud.create_by_user_id_crud(auth.user.id)

    @classmethod
    async def get_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalHomepagePreferenceSixOutSchema.model_validate(
            pref, from_attributes=True
        ).model_dump(mode="json")

    @classmethod
    def _extract_payload_by_capability(cls, payload: dict[str, Any]) -> dict[str, Any]:
        common_payload = {k: v for k, v in payload.items() if k in cls.HOMEPAGE_SIX_FIELDS}
        common_payload.update(TerminalSleepPreferenceService.filter_payload(payload))
        common_payload.update(TerminalNapPreferenceService.filter_payload(payload))
        common_payload.update(TerminalFocusPreferenceService.filter_payload(payload))
        common_payload.update(TerminalBreathPreferenceService.filter_payload(payload))
        common_payload.update(TerminalMeditationPreferenceService.filter_payload(payload))
        return common_payload

    @classmethod
    async def update_preference_service(
        cls,
        *,
        auth: TerminalAuthSchema,
        data: TerminalHomepagePreferenceSixUpdateSchema | TerminalPreferenceUpdateSchema,
    ) -> dict:
        cls._require_user(auth)
        raw_payload = data.model_dump(exclude_unset=True)
        payload = {k: v for k, v in raw_payload.items() if k in cls.HOMEPAGE_SIX_FIELDS}
        if not payload:
            raise CustomException(msg="未提供可更新的首页偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalHomepagePreferenceSixOutSchema.model_validate(
            pref, from_attributes=True
        ).model_dump(mode="json")

    @classmethod
    async def get_sleep_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalSleepPreferenceService.serialize(pref)

    @classmethod
    async def update_sleep_preference_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPreferenceUpdateSchema
    ) -> dict:
        cls._require_user(auth)
        payload = TerminalSleepPreferenceService.filter_payload(data.model_dump(exclude_unset=True))
        if not payload:
            raise CustomException(msg="未提供可更新的睡眠偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalSleepPreferenceService.serialize(pref)

    @classmethod
    async def get_nap_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalNapPreferenceService.serialize(pref)

    @classmethod
    async def update_nap_preference_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPreferenceUpdateSchema
    ) -> dict:
        cls._require_user(auth)
        payload = TerminalNapPreferenceService.filter_payload(data.model_dump(exclude_unset=True))
        if not payload:
            raise CustomException(msg="未提供可更新的小憩偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalNapPreferenceService.serialize(pref)

    @classmethod
    async def get_focus_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalFocusPreferenceService.serialize(pref)

    @classmethod
    async def update_focus_preference_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPreferenceUpdateSchema
    ) -> dict:
        cls._require_user(auth)
        payload = TerminalFocusPreferenceService.filter_payload(data.model_dump(exclude_unset=True))
        if not payload:
            raise CustomException(msg="未提供可更新的专注偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalFocusPreferenceService.serialize(pref)

    @classmethod
    async def get_breath_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalBreathPreferenceService.serialize(pref)

    @classmethod
    async def update_breath_preference_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPreferenceUpdateSchema
    ) -> dict:
        cls._require_user(auth)
        payload = TerminalBreathPreferenceService.filter_payload(data.model_dump(exclude_unset=True))
        if not payload:
            raise CustomException(msg="未提供可更新的呼吸偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalBreathPreferenceService.serialize(pref)

    @classmethod
    async def get_meditation_preference_service(cls, *, auth: TerminalAuthSchema) -> dict:
        pref = await cls._ensure_preference_row(auth=auth)
        return TerminalMeditationPreferenceService.serialize(pref)

    @classmethod
    async def update_meditation_preference_service(
        cls, *, auth: TerminalAuthSchema, data: TerminalPreferenceUpdateSchema
    ) -> dict:
        cls._require_user(auth)
        payload = TerminalMeditationPreferenceService.filter_payload(
            data.model_dump(exclude_unset=True)
        )
        if not payload:
            raise CustomException(msg="未提供可更新的冥想偏好字段")
        pref_crud = UserPreferenceCRUD(cls._to_auth_schema(auth))
        pref = await pref_crud.update_by_user_id_crud(auth.user.id, payload)
        return TerminalMeditationPreferenceService.serialize(pref)
