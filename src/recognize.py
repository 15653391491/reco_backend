"""
图片分割识别
"""
import json
import os

from src.websocket_server import start_websocket_server
from src.imgTools.img_tools import base64_to_png, crop_image_by_crop
from src.settings import STATIC_PATH
from src.imgTools.img_to_text import ImageToText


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
            # --- 获取标签信息 ---
            # 主子表
            minSub = label.get("minSub")
            name = label.get("field")
            fieldName = label.get("fieldName")
            subName = label.get("subName")
            # 方向
            direction = label.get("direction")
            # 偏移量
            offset = label.get("offset")
            # 最大偏移量
            maxOffset = label.get("maxOffset")
            # 字段类型
            fieldType = label.get("fieldType")
            # 处理区域信息
            rangeInfo = label.get("rangeInfo")
            part_path = os.path.join(STATIC_PATH, f"{name}.png")
            crop_params = {
                "source_path": source_path,
                "save_path": os.path.join(STATIC_PATH, f"{name}.png"),
                "x": rangeInfo.get("x"),
                "y": rangeInfo.get("y"),
                "width": rangeInfo.get("width"),
                "height": rangeInfo.get("height"),
                "scale": scale,
            }
            # 裁剪
            crop_image_by_crop(**crop_params)
            result = self.recognize(part_path)
            result_dict = {
                "value": result,
                "field": name,
                "fieldName": fieldName,
            }
            result_list.append(result_dict)
        return json.dumps(result_list)

    @staticmethod
    def recognize(img_path):
        """
        识别
        :param img_path: 图片路径
        :return: value: 字段识别结果
        """
        return ImageToText().recognize(img_path)

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.handle_message)
