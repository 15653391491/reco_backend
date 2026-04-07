"""
pywebView与python端的通信接口
"""
import os
import webview

from src.settings import STATIC_PATH
from recognition_core.detect import ModelDetecter
from recognition_core.detect.paddle import UsePaddle
from recognition_core.detect import range_reco
from recognition_core.ai.use_yolo import UseYOLO
from recognition_core.detect.things_detect import things_detect


class Api:

    def saveFile(self, data: list, filename: str):
        """接收前端传来的 Uint8Array 数据，保存为文件"""
        # 弹出保存对话框
        window = webview.active_window()
        save_path = window.create_file_dialog(
            webview.SAVE_DIALOG,
            directory=os.path.expanduser("~"),  # 默认保存到用户目录
            save_filename=filename,
            file_types=("ZIP Files (*.zip)", "All Files (*.*)")
        )
        print(f"save_path ->{save_path}")
        if save_path:
            # 若返回的是元组，取第一个元素；若已是字符串，直接使用
            save_path = save_path[0] if isinstance(save_path, tuple) else save_path
            # 将数据写入文件
            with open(save_path, "wb") as f:
                f.write(bytes(data))
            return True
        return False

    def send_img(self, img_data, img_name: str = "receive_img.png") -> dict:
        """
        发送图片给python
        """
        if isinstance(img_data, list):
            img_bytes = bytes(img_data)
        else:
            img_bytes = img_data
        img_path = os.path.join(STATIC_PATH, img_name)
        with open(img_path, "wb") as f:
            f.write(img_bytes)
        return {
            "status": "success",
            "img_path": img_path,
            "img_name": img_name
        }

    def reco_img(self, labels, scale, img_bytes):
        """
        模型识别
        """
        status, result = range_reco(labels=labels, scale=scale, img_bytes=img_bytes)
        return {
            "status": status,
            "data": result
        }

    def load_paddle_model(self):
        """
        加载百度飞桨模型
        """
        pass

    def load_yolo_model(self):
        """
        加载YOLO模型
        """
        uy = UseYOLO()
        uy.reload_model()
        return {
            "status": "success",
            "message": "模型加载成功"
        }

    def things_detect(self, img_bytes):
        """
        物品识别
        """
        result = things_detect(img_bytes)
        return {
            "code": 0,
            "data": result,
            "message": "success"
        }

    def load_model(self):
        """
        加载模型
        """
        # 加载百度飞桨模型
        UsePaddle()
        # 加载yolo模型
        ModelDetecter()
