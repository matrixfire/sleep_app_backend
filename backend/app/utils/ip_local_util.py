import re

import httpx

from app.core.logger import log


class IpLocalUtil:
    """
    获取IP归属地工具类
    """
    # IP 归属地缓存 (IP: Location)，限制最大 2000 条，防止内存溢出
    _cache: dict[str, str] = {}
    _MAX_CACHE_SIZE = 2000

    @classmethod
    def is_valid_ip(cls, ip: str) -> bool:
        """
        校验IP格式是否合法。

        参数:
        - ip (str): IP地址。

        返回:
        - bool: 是否合法。
        """
        ip_pattern = (
            r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
        )
        return bool(re.match(ip_pattern, ip))

    @classmethod
    def is_private_ip(cls, ip: str) -> bool:
        """
        判断是否为内网IP。

        参数:
        - ip (str): IP地址。

        返回:
        - bool: 是否为内网IP。
        """
        priv_pattern = r"^(127\.|10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)"
        return bool(re.match(priv_pattern, ip))

    @classmethod
    async def get_ip_location(cls, ip: str) -> str | None:
        """
        获取IP归属地信息。
        """
        # 校验IP格式
        if not cls.is_valid_ip(ip):
            return "未知"

        # 内网IP直接返回
        if cls.is_private_ip(ip):
            return "内网IP"

        # 检查缓存
        if ip in cls._cache:
            return cls._cache[ip]

        # 简单的内存管理：超过阈值清空一半，防止内存溢出
        if len(cls._cache) >= cls._MAX_CACHE_SIZE:
            # 清除最早的一半数据（简单处理）
            keys_to_remove = list(cls._cache.keys())[:1000]
            for k in keys_to_remove:
                cls._cache.pop(k, None)

        try:
            # 外部接口响应设置 10s 超时以保证查询成功率（后台异步执行，不阻塞接口）
            async with httpx.AsyncClient(timeout=10.0) as client:
                # 1. 优先使用百度 API (响应速度通常最快)
                url = f"https://qifu-api.baidubce.com/ip/geo/v1/district?ip={ip}"
                response = await cls._make_api_request(client, url)
                if response and response.json().get("code") == "Success":
                    data = response.json().get("data", {})
                    location = f"{data.get('country', '')}-{data.get('prov', '')}-{data.get('city', '')}-{data.get('district', '')}-{data.get('isp', '')}"
                    cls._cache[ip] = location
                    return location

                # 2. 备用接口 ip9.com.cn
                url = f"https://ip9.com.cn/get?ip={ip}"
                response = await cls._make_api_request(client, url)
                if response and response.json().get("ret") == 200:
                    result = response.json().get("data", {})
                    location = f"{result.get('country', '')}-{result.get('prov', '')}-{result.get('city', '')}-{result.get('area', '')}-{result.get('isp', '')}"
                    cls._cache[ip] = location
                    return location

        except Exception as e:
            log.error(f"获取IP归属地失败: {e}")
            return "未知"
        
        return "未知"

    @classmethod
    async def _make_api_request(cls, client: httpx.AsyncClient, url: str):
        """
        单独的 API 请求方法，包含重试机制。

        参数:
        - client (AsyncClient): httpx 异步客户端。
        - url (str): 请求 URL。

        返回:
        - Response | None: 响应对象，失败时返回None。
        """
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = await client.get(url, timeout=10)
                if response.status_code == 200:
                    return response
            except Exception as e:
                if attempt < max_retries - 1:
                    continue
                log.error(f"API 请求失败: {e}")
        return None
