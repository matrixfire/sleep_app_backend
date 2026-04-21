"""终端用户在线会话：按 user_id 聚合 Redis 中的 session_id，供运营端列表/筛选。"""

from redis.asyncio.client import Redis

from app.common.enums import RedisInitKeyConfig

_SESSION_SET_PREFIX = "terminal_uid_sessions"
_ONLINE_UIDS_KEY = "terminal_online_user_ids"


def _session_set_key(user_id: int) -> str:
    return f"{_SESSION_SET_PREFIX}:{user_id}"


async def register_terminal_session(redis: Redis, user_id: int, session_id: str) -> None:
    """登录成功、token 写入 Redis 后调用，记录该用户下的会话。"""
    await redis.sadd(_session_set_key(user_id), session_id)
    await redis.sadd(_ONLINE_UIDS_KEY, str(user_id))


async def unregister_terminal_session(redis: Redis, user_id: int, session_id: str) -> None:
    """登出时移除会话；集合空时删除 key 并从在线用户集合移除。"""
    key = _session_set_key(user_id)
    await redis.srem(key, session_id)
    if await redis.scard(key) == 0:
        await redis.delete(key)
        await redis.srem(_ONLINE_UIDS_KEY, str(user_id))


async def _prune_dead_sessions(redis: Redis, user_id: int) -> None:
    """移除集合中已无 access_token 的 session_id（异常退出未登出时）。"""
    key = _session_set_key(user_id)
    prefix = f"{RedisInitKeyConfig.TERMINAL_ACCESS_TOKEN.key}:"
    members = await redis.smembers(key)
    for raw in members:
        sid = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
        token_key = f"{prefix}{sid}"
        if not await redis.exists(token_key):
            await redis.srem(key, sid)
    if await redis.scard(key) == 0:
        await redis.delete(key)
        await redis.srem(_ONLINE_UIDS_KEY, str(user_id))


async def is_terminal_user_online(redis: Redis, user_id: int) -> bool:
    await _prune_dead_sessions(redis, user_id)
    return (await redis.scard(_session_set_key(user_id))) > 0


async def batch_terminal_users_online(
    redis: Redis, user_ids: list[int]
) -> dict[int, bool]:
    """批量是否在线（会逐用户 prune，列表页用）。"""
    out: dict[int, bool] = {}
    for uid in user_ids:
        out[uid] = await is_terminal_user_online(redis, uid)
    return out


async def snapshot_online_terminal_user_ids(redis: Redis) -> list[int]:
    """当前标记为在线的用户 ID（用于列表筛选；已 prune 的空用户会被剔除）。"""
    members = await redis.smembers(_ONLINE_UIDS_KEY)
    ids: list[int] = []
    for raw in members:
        s = raw.decode("utf-8") if isinstance(raw, (bytes, bytearray)) else str(raw)
        try:
            uid = int(s)
        except ValueError:
            continue
        if await is_terminal_user_online(redis, uid):
            ids.append(uid)
    return ids
