# 使用官方的 Python 3.10 镜像作为基础镜像
FROM python:3.10

# 使用 LABEL 替代 MAINTAINER
LABEL maintainer="xxxx.com"

# 设置时区
ENV TZ Asia/Shanghai

# 设置DNS服务器
RUN echo "nameserver 8.8.8.8" > /etc/resolv.conf && \
    echo "nameserver 114.114.114.114" >> /etc/resolv.conf

# 设置容器内工作目录
WORKDIR /home

# 将当前主机目录全部文件复制至容器工作目录
COPY ./backend/requirements.txt .

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 运行应用（通过环境变量控制，默认 prod）
# docker-compose 的 environment 会在运行时覆盖此 env
ENV env=dev
# 使用 shell 包裹，确保 $env 在容器启动时展开（而非构建时）
CMD ["/bin/sh", "-c", "python main.py run --env $env"]

# 暴露端口
EXPOSE 8041
