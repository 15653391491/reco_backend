import os

# 开启debug模式
DEBUG = True
# 基本地址project/src
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
# 项目根目录
PROJECT_PATH = os.path.dirname(BASE_PATH)
# 静态文件目录
STATIC_PATH = os.path.join(BASE_PATH, "static")
# 模型文件目录
MODEL_PATH = os.path.join(BASE_PATH, "models")
# html静态文件目录
HTML_PATH = os.path.join(BASE_PATH, "server/webview_server")
# 静态文件服务的端口
SERVER_PORT = 8000
# 静态服务的ip
SERVER_IP = "127.0.0.1"
if __name__ == '__main__':
    print(PROJECT_PATH)
