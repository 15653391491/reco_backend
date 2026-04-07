import webview
import os
import sys

from src.settings import DEBUG, STATIC_PATH, SERVER_PORT
from server.webview_server.api import Api


def start_webview():
    api = Api()
    icon_path = os.path.join(STATIC_PATH, "icon.ico")
    # 创建 pywebview 窗口（原生 WebView，完美渲染 Vite 页面）
    webview.create_window(
        title="识别",
        url=f"http://localhost:{SERVER_PORT}",
        width=1380,
        height=800,
        resizable=True,
        text_select=False,
        js_api=api,
    )
    # 启动窗口（阻塞主线程，窗口关闭后程序退出）
    webview.start(debug=DEBUG, icon=icon_path)
    sys.exit(0)