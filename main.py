from src.recognize import Recognize
from src.html_server.view import run_server
import threading
from src.detect.paddle import UsePaddle
import os
os.environ['PADDLE_DISABLE_ONEDNN'] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # 强制使用CPU，避免GPU/oneDNN冲突

def run_recognize_service():
    """启动识别服务（子线程运行）"""
    Recognize().run()


if __name__ == '__main__':
    # 1. 启动识别服务子线程（守护线程，随主线程退出）
    recognize_thread = threading.Thread(target=run_recognize_service, daemon=True)
    recognize_thread.start()
    # 2. 启动 Vite 桌面应用（自动校验 + 加载本地 HTML）
    run_server()
    # 3. 加载百度飞桨模型
    UsePaddle()
