# -*- mode: python ; coding: utf-8 -*-
"""
Auto-OKR Backend Entry Point
使用 uvicorn 启动 FastAPI 应用
"""
import sys
import os

# 添加 backend 目录到 Python 路径
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

# 导入 uvicorn 和 app
import uvicorn
from app.main import app


def main():
    """启动 uvicorn 服务器"""
    # 解析命令行参数
    port = 8000
    host = "127.0.0.1"
    data_dir = None

    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--port" and i + 1 < len(args):
            port = int(args[i + 1])
        elif arg == "--host" and i + 1 < len(args):
            host = args[i + 1]
        elif arg.startswith("--data-dir="):
            data_dir = arg.split("=", 1)[1].strip()
        elif arg == "--data-dir" and i + 1 < len(args):
            data_dir = args[i + 1]

    # 设置环境变量
    if data_dir:
        os.environ["AUTO_OKR_DATA_DIR"] = data_dir

    print(f"Starting uvicorn server on {host}:{port}")
    print(f"Data directory: {data_dir or 'default'}")

    # 启动服务器
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )


if __name__ == "__main__":
    main()