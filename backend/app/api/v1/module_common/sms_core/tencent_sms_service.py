import json
import re
from dataclasses import dataclass
from typing import Any, Sequence

from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import (
    TencentCloudSDKException,
)
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.sms.v20210111 import models, sms_client

from app.config.setting import settings

_NON_DIGIT_RE = re.compile(r"\D+")


@dataclass(frozen=True)
class TencentSMSConfig:
    secret_id: str
    secret_key: str
    region: str
    endpoint: str
    sdk_app_id: str
    template_id: str
    sign_name: str
    phone_country_code: str

    @property
    def is_ready(self) -> bool:
        return bool(
            self.secret_id.strip()
            and self.secret_key.strip()
            and self.sdk_app_id.strip()
            and self.sign_name.strip()
        )


def load_tencent_sms_config() -> TencentSMSConfig:
    country_code = settings.TENCENTSMS_PHONE_COUNTRY_CODE.strip() or "+86"
    if not country_code.startswith("+"):
        country_code = f"+{country_code}"
    return TencentSMSConfig(
        secret_id=settings.TENCENTSMS_SECRET_ID.strip(),
        secret_key=settings.TENCENTSMS_SECRET_KEY.strip(),
        region=settings.TENCENTSMS_REGION.strip() or "ap-guangzhou",
        endpoint=settings.TENCENTSMS_ENDPOINT.strip() or "sms.tencentcloudapi.com",
        sdk_app_id=settings.TENCENTSMS_SDK_APP_ID.strip(),
        template_id=settings.TENCENTSMS_TEMPLATE_ID.strip(),
        sign_name=settings.TENCENTSMS_SIGN_NAME.strip(),
        phone_country_code=country_code,
    )


def normalize_to_e164(phone_number: str, phone_country_code: str) -> str:
    raw = (phone_number or "").strip()
    if not raw:
        raise ValueError("phone_number is empty")
    if raw.startswith("+"):
        digits = _NON_DIGIT_RE.sub("", raw)
        if not digits:
            raise ValueError("phone_number is invalid")
        return f"+{digits}"
    digits = _NON_DIGIT_RE.sub("", raw)
    country_digits = _NON_DIGIT_RE.sub("", phone_country_code or "")
    if not country_digits:
        raise ValueError("phone_country_code is invalid")
    if digits.startswith(country_digits) and len(digits) > len(country_digits):
        return f"+{digits}"
    return f"+{country_digits}{digits}"


class TencentSMSService:
    def __init__(self, config: TencentSMSConfig | None = None) -> None:
        self.config = config or load_tencent_sms_config()
        self._client = self._create_client()

    def _create_client(self) -> Any:
        cred = credential.Credential(self.config.secret_id, self.config.secret_key)
        client_profile = ClientProfile()
        http_profile = HttpProfile()
        http_profile.endpoint = self.config.endpoint
        client_profile.http_profile = http_profile
        return sms_client.SmsClient(cred, self.config.region, client_profile)

    def send_verification_code(
        self,
        phone_number: str,
        code: str,
        *,
        template_id: str | None = None,
        session_context: str | None = None,
        template_param_set: Sequence[str] | None = None,
        extend_code: str | None = None,
    ) -> dict[str, Any]:
        params = list(template_param_set) if template_param_set is not None else [str(code)]
        effective_template_id = (template_id or "").strip() or self.config.template_id
        if not effective_template_id:
            raise ValueError("missing template_id")
        normalized_tel = normalize_to_e164(phone_number, self.config.phone_country_code)
        return self.send_sms(
            phone_numbers=[normalized_tel],
            template_param_set=params,
            template_id=effective_template_id,
            session_context=session_context,
            extend_code=extend_code,
        )

    def send_sms(
        self,
        *,
        phone_numbers: Sequence[str],
        template_param_set: Sequence[str],
        template_id: str | None = None,
        session_context: str | None = None,
        extend_code: str | None = None,
    ) -> dict[str, Any]:
        if not phone_numbers:
            raise ValueError("phone_numbers is empty")
        if not template_param_set:
            raise ValueError("template_param_set is empty")
        effective_template_id = (template_id or "").strip() or self.config.template_id
        if not effective_template_id:
            raise ValueError("missing template_id")
        request_payload: dict[str, Any] = {
            "PhoneNumberSet": list(phone_numbers),
            "SmsSdkAppId": self.config.sdk_app_id,
            "TemplateId": effective_template_id,
            "SignName": self.config.sign_name,
            "TemplateParamSet": [str(item) for item in template_param_set],
        }
        if session_context is not None:
            request_payload["SessionContext"] = session_context
        if extend_code is not None:
            request_payload["ExtendCode"] = extend_code
        request = models.SendSmsRequest()
        request.from_json_string(json.dumps(request_payload, ensure_ascii=False))
        try:
            response = self._client.SendSms(request)
        except TencentCloudSDKException as exc:
            raise RuntimeError(f"SendSms failed: {exc}") from exc
        response_json = response.to_json_string()
        return json.loads(response_json) if response_json else {}
