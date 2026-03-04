"""
图片分割识别
"""
import json
import os

from src.websocket_server import start_websocket_server
from src.imgTools.img_tools import base64_to_png, crop_image_by_crop
from src.settings import STATIC_PATH
from src.imgTools.img_to_text import ImageToText
from src.labelTools.process_label import ProcessLabel


class Recognize:
    def handle_message(self, message: str):
        """
        处理消息
        :param message:
        :return:
        """
        data = json.loads(message)
        # base64格式的图片
        img_base64 = data.get('imgBase64')
        # 标签信息包括标签的字段名 字段 以及标签区域信息
        labels = data.get("labels")
        # 图片缩放比
        scale = data.get("scale")
        # --- 保存图片 ---
        source_path = os.path.join(STATIC_PATH, "source.png")
        base64_to_png(img_base64, source_path)
        # 结果列表
        result_list = []
        # --- 处理标签 ---
        for label in labels:
            result_dict = ProcessLabel(source_path=source_path, scale=scale).process(label)
            result_list.append(result_dict)
        return json.dumps(result_list)

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.handle_message)
