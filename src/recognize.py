"""
图片分割识别
"""
import json
import os
import ddddocr

from src.websocket_server import start_websocket_server
from src.img_tools import base64_to_png, crop_image_by_coords
from src.settings import STATIC_PATH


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
            rangeInfo = label.get("rangeInfo")
            x = rangeInfo.get("x")
            y = rangeInfo.get("y")
            width = rangeInfo.get("width")
            height = rangeInfo.get("height")
            name = label.get("field")
            fieldName = label.get("fieldName")
            part_path = os.path.join(STATIC_PATH, f"{name}.png")
            # 裁剪
            crop_image_by_coords(source_path, part_path, x, y, width, height, scale)
            result = self.recognize(part_path)
            result_dict = {
                "value": result,
                "field": name,
                "fieldName": fieldName,
            }
            result_list.append(result_dict)
        return json.dumps(result_list)

    # def recognize(self, img_path):
    #     return img_path

    @staticmethod
    def recognize(img_path):
        """
        识别
        :param img_path: 图片路径
        :return: value: 字段识别结果
        """
        if not os.path.exists(img_path):
            raise ValueError("图片不存在")
        with open(img_path, "rb") as f:
            img_bytes = f.read()
        ocr = ddddocr.DdddOcr(old=True)
        result = ocr.classification(img_bytes)
        return result if result else "未识别到任何文本"

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.handle_message)
