from pydantic import BaseModel, Field


class IdentityAssertion(BaseModel):
    """统一身份断言（供业务服务层消费）。"""

    provider: str = Field(..., description="身份渠道，如 wechat_mini/sms/apple")
    provider_uid: str = Field(..., description="渠道唯一用户标识")
    union_id: str | None = Field(default=None, description="联合标识（可选）")
    session_key: str | None = Field(default=None, description="渠道临时会话密钥（可选）")
