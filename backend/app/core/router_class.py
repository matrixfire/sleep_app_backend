import json
import time
from collections.abc import Callable, Coroutine
from typing import Any

from fastapi import BackgroundTasks, Request, Response
from fastapi.routing import APIRoute
from user_agents import parse

from app.api.v1.module_system.auth.schema import AuthSchema
from app.api.v1.module_system.log.schema import OperationLogCreateSchema
from app.api.v1.module_system.log.service import OperationLogService
from app.config.setting import settings
from app.core.database import async_db_session
from app.utils.ip_local_util import IpLocalUtil

"""
在 FastAPI 中，route_class 参数用于自定义路由的行为。
通过设置 route_class，你可以定义一个自定义的路由类，从而在每个路由处理之前或之后执行特定的操作。
这对于日志记录、权限验证、性能监控等场景非常有用。
"""


class OperationLogRoute(APIRoute):
    """操作日志路由装饰器"""

    def get_route_handler(
        self,
    ) -> Callable[[Request], Coroutine[Any, Any, Response]]:
        """
        自定义路由处理程序,在每个路由处理之前或之后执行特定的操作。

        参数:
        - request (Request): FastAPI请求对象。

        返回:
        - Response: FastAPI响应对象。
        """
        original_route_handler = super().get_route_handler()

        async def record_operation_log(
            req_path: str,
            req_method: str,
            req_payload: str,
            req_ip: str | None,
            req_os: str,
            req_browser: str,
            resp_code: int,
            resp_json: str,
            proc_time: str,
            route_summary: str,
            user_id: int | None,
            log_type: int,
            login_location: str | None = None,
        ):
            """异步记录操作日志的任务"""
            # 如果没有位置信息且有IP，异步查询IP (此时工具类已有缓存)
            if not login_location and req_ip:
                login_location = await IpLocalUtil.get_ip_location(req_ip)

            async with async_db_session() as session:
                async with session.begin():
                    auth = AuthSchema(db=session)
                    await OperationLogService.create_log_service(
                        data=OperationLogCreateSchema(
                            type=log_type,
                            request_path=req_path,
                            request_method=req_method,
                            request_payload=req_payload,
                            request_ip=req_ip,
                            login_location=login_location,
                            request_os=req_os,
                            request_browser=req_browser,
                            response_code=resp_code,
                            response_json=resp_json,
                            process_time=proc_time,
                            description=route_summary,
                            created_id=user_id,
                            updated_id=user_id,
                        ),
                        auth=auth,
                    )

        async def custom_route_handler(request: Request) -> Response:
            """
            自定义路由处理程序,在每个路由处理之前或之后执行特定的操作。

            参数:
            - request (Request): FastAPI请求对象。
            描述:
            - 该方法在每个路由处理之前被调用,用于记录操作日志。
            返回:
            - Response: FastAPI响应对象。
            """
            start_time = time.time()
            # 请求前的处理
            response: Response = await original_route_handler(request)

            # 请求后的处理
            if not settings.OPERATION_LOG_RECORD:
                return response
            if request.method not in settings.OPERATION_RECORD_METHOD:
                return response
            route: APIRoute = request.scope.get("route", None)
            if route.name in settings.IGNORE_OPERATION_FUNCTION:
                return response

            user_agent = parse(request.headers.get("user-agent"))
            payload = b"{}"
            req_content_type = request.headers.get("Content-Type", "")

            if req_content_type and (
                req_content_type.startswith((
                    "multipart/form-data",
                    "application/x-www-form-urlencoded",
                ))
            ):
                form_data = await request.form()
                oper_param = "\n".join([f"{k}: {v}" for k, v in form_data.items()])
                payload = oper_param  # 直接使用字符串格式的参数
            else:
                payload = await request.body()
                path_params = request.path_params
                oper_param = {}

                # 处理请求体数据
                if payload:
                    try:
                        oper_param["body"] = json.loads(payload.decode())
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        oper_param["body"] = payload.decode("utf-8", errors="ignore")

                # 处理路径参数
                if path_params:
                    oper_param["path_params"] = dict(path_params)

                payload = json.dumps(oper_param, ensure_ascii=False)

                # 日志表请求参数字段长度最大为2000，因此在此处判断长度
                if len(payload) > 2000:
                    payload = "请求参数过长"

            response_data = (
                response.body
                if "application/json" in response.headers.get("Content-Type", "")
                else b"{}"
            )
            process_time = f"{(time.time() - start_time):.2f}s"

            # 获取当前用户ID,如果是登录接口则为空
            log_type = 1  # 1:登录日志 2:操作日志
            current_user_id = None

            # 优化：只在操作日志场景下获取current_user_id
            if "user_id" in request.scope:
                current_user_id = request.scope.get("user_id")
                log_type = 2

            request_ip = None
            x_forwarded_for = request.headers.get("X-Forwarded-For")
            if x_forwarded_for:
                # 取第一个 IP 地址，通常为客户端真实 IP
                request_ip = x_forwarded_for.split(",")[0].strip()
            else:
                # 若没有 X-Forwarded-For 头，则使用 request.client.host
                if request.client:
                    request_ip = request.client.host

            # 优先从 scope 获取位置信息 (例如登录接口已查询并缓存)
            login_location = request.scope.get("login_location")

            # 判断请求是否来自api文档
            referer = request.headers.get("referer")
            request_from_swagger = referer and referer.endswith("docs")
            request_from_redoc = referer and referer.endswith("redoc")

            if not (request_from_swagger or request_from_redoc):
                # 将记录日志的任务加入后台执行，不再阻塞主响应
                if not response.background:
                    response.background = BackgroundTasks()

                response.background.add_task(
                    record_operation_log,
                    req_path=request.url.path,
                    req_method=request.method,
                    req_payload=payload,
                    req_ip=request_ip,
                    req_os=user_agent.os.family,
                    req_browser=user_agent.browser.family,
                    resp_code=response.status_code,
                    resp_json=response_data.decode()
                    if isinstance(response_data, (bytes, bytearray))
                    else str(response_data),
                    proc_time=process_time,
                    route_summary=route.summary,
                    user_id=current_user_id,
                    log_type=log_type,
                    login_location=login_location,
                )

            return response

        return custom_route_handler
