import webview
import threading
import os
import sys
from flask import Flask, send_from_directory

from src.settings import DEBUG, STATIC_PATH
from src.html_server.api import Api

# ===================== 核心配置 =====================
try:
    from src.settings import HTML_PATH
except ImportError:
    HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "html_server")

VITE_DIST_DIR = os.path.join(HTML_PATH, "dist")
PORT = 8080

# ===================== Flask 服务 =====================
app = Flask(__name__, static_folder=VITE_DIST_DIR, static_url_path="")


@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_spa(path):
    file_path = os.path.join(app.static_folder, path)
    if path and os.path.exists(file_path) and os.path.isfile(file_path):
        return send_from_directory(app.static_folder, path)
    index_path = os.path.join(VITE_DIST_DIR, "../test/index.html")
    return send_from_directory(VITE_DIST_DIR, "../test/index.html") if os.path.exists(index_path) else "未找到 index.html", 404


def start_flask():
    app.run(host="127.0.0.1", port=PORT, debug=False, use_reloader=False)


# ===================== 窗口与启动逻辑 =====================
def run_server():
    # 1. 前置校验
    if not os.path.exists(VITE_DIST_DIR):
        webview.create_window("错误", html=f"<h1>未找到 dist 目录：{VITE_DIST_DIR}</h1>")
        webview.start(debug=DEBUG)
        sys.exit(1)
    if not os.path.exists(os.path.join(VITE_DIST_DIR, "../test/index.html")):
        webview.create_window("错误", html="<h1>dist 目录下无 index.html</h1>")
        webview.start(debug=DEBUG)
        sys.exit(1)

    # 2. 启动 Flask 子线程
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()

    # 3. 等待 Flask 就绪（短暂延迟）
    import time
    time.sleep(1)
    api = Api()
    icon_path = os.path.abspath(os.path.join(STATIC_PATH, "icon.ico"))
    # 4. 创建 pywebview 窗口（原生 WebView，完美渲染 Vite 页面）
    webview.create_window(
        title="识别",
        url=f"http://localhost:{PORT}",
        width=1380,
        height=800,
        resizable=True,
        text_select=False,
        js_api=api,
    )
    # 启动窗口（阻塞主线程，窗口关闭后程序退出）
    webview.start(debug=DEBUG, icon=icon_path)
    sys.exit(0)


if __name__ == "__main__":
    run_server()
