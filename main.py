import threading
import os

# from detect.recognize import Recognize
from src.html_server.view import run_server
# from src.detect.paddle import UsePaddle
# from src import ModelDetecter

os.environ['PADDLE_DISABLE_ONEDNN'] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # 强制使用CPU，避免GPU/oneDNN冲突


# def run_recognize_service():
#     """启动识别服务（子线程运行）"""
#     Recognize().run()
#     print("识别服务启动成功")
#
#
# # def load_model():
# #     """
# #     加载模型
# #     """
# #     # 3. 加载百度飞桨模型
# #     UsePaddle()
# #     # 4.加载yolo模型
# #     ModelDetecter()
#
#
# def start_view():
#     """
#     启动桌面应用
#     """
#     run_server()


if __name__ == '__main__':
    # 1. 启动识别服务子线程（守护线程，随主线程退出）
    # recognize_thread = threading.Thread(target=run_recognize_service, daemon=True)
    # recognize_thread.start()
    # 3. 加载模型
    # model_thread = threading.Thread(target=load_model)
    # model_thread.start()
    # 2. 启动 Vite 桌面应用（自动校验 + 加载本地 HTML）
    run_server()