from typing import Protocol

from .schemas import IdentityAssertion


class IdentityProvider(Protocol):
    async def resolve(self, **kwargs: object) -> IdentityAssertion: ...
