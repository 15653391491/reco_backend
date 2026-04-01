import os
import threading
from cheroot import wsgi
import webview
import sys

from src.settings import HTML_PATH, SERVER_PORT, SERVER_IP, DEBUG

# 配置项（务必修改为你自己的Vue dist目录）
VUE_DIST_DIR = os.path.join(HTML_PATH, 'dist')
PORT = SERVER_PORT


# 自定义WSGI应用：处理静态文件 + Vue history路由fallback
class VueStaticApp:
    def __init__(self, root_dir):
        self.root_dir = os.path.abspath(root_dir)
        self.index_path = os.path.join(self.root_dir, 'index.html')
        # 预定义常见文件的MIME类型，确保静态资源正确加载
        self.mime_types = {
            '.html': 'text/html; charset=utf-8',
            '.js': 'application/javascript; charset=utf-8',
            '.css': 'text/css; charset=utf-8',
            '.json': 'application/json; charset=utf-8',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.ico': 'image/x-icon',
            '.svg': 'image/svg+xml',
            '.woff2': 'font/woff2',
            '.woff': 'font/woff',
            '.ttf': 'font/ttf'
        }

    def __call__(self, environ, start_response):
        # 获取请求的文件路径
        path = environ.get('PATH_INFO', '/').lstrip('/')
        file_path = os.path.join(self.root_dir, path)

        # 核心：Vue history模式下，非文件路径返回index.html（解决刷新404）
        if not os.path.isfile(file_path):
            file_path = self.index_path

        # 读取文件并返回响应
        try:
            with open(file_path, 'rb') as f:
                content = f.read()

            # 匹配MIME类型，默认二进制流
            ext = os.path.splitext(file_path)[1].lower()
            content_type = self.mime_types.get(ext, 'application/octet-stream')

            start_response('200 OK', [('Content-Type', content_type)])
            return [content]
        except FileNotFoundError:
            start_response('404 Not Found', [('Content-Type', 'text/plain; charset=utf-8')])
            return [f"错误：文件 {file_path} 不存在".encode('utf-8')]
        except Exception as e:
            start_response('500 Internal Server Error', [('Content-Type', 'text/plain; charset=utf-8')])
            return [f"服务器错误：{str(e)}".encode('utf-8')]


# 启动Cheroot服务器的线程函数
def start_cheroot_server():
    # 创建静态文件处理应用实例
    app = VueStaticApp(VUE_DIST_DIR)

    # 配置服务器（cheroot 11.x 正确的Server初始化方式）
    server = wsgi.Server(
        bind_addr=(SERVER_IP, PORT),  # 仅本地访问，更安全
        wsgi_app=app,
        numthreads=4  # 线程数，按需调整
    )

    try:
        print(f"✅ Cheroot服务器已启动：http://localhost:{PORT}")
        print(f"📂 静态文件目录：{VUE_DIST_DIR}")
        server.start()
    except KeyboardInterrupt:
        print("\n🛑 服务器正在关闭...")
        server.stop()


def start_webserver():
    """
    启动服务 通过线程启动
    """
    # 1. 前置校验
    if not os.path.exists(VUE_DIST_DIR):
        webview.create_window("错误", html=f"<h1>未找到 dist 目录：{VUE_DIST_DIR}</h1>")
        webview.start(debug=DEBUG)
        sys.exit(1)
    if not os.path.exists(os.path.join(VUE_DIST_DIR, "index.html")):
        webview.create_window("错误", html="<h1>dist 目录下无 index.html</h1>")
        webview.start(debug=DEBUG)
        sys.exit(1)
    # 2. 启动服务
    server_thread = threading.Thread(target=start_cheroot_server, daemon=True)
    server_thread.start()


if __name__ == '__main__':
    start_cheroot_server()
