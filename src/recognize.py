"""
图片分割识别
"""
import json

from src.websocket_server import start_websocket_server
from src.img_tools import base64_to_png, crop_image_by_coords


class Recognize:
    def recognize(self, message: str):
        """
        识别
        :param message:
        :return:
        """
        data = json.loads(message)
        img_base64 = data.get('imgBase64')
        labels = data.get("labels")
        base64_to_png(img_base64, "text.png")
        scale = data.get("scale")
        print(f"scale: {scale}")
        print(f"img_base64:{img_base64}")
        for label in labels:
            print(f"label:{label}")
            rangeInfo = label.get("rangeInfo")
            x = int(round(rangeInfo.get("x") / scale, 0))
            y = int(round(rangeInfo.get("y") / scale, 0))
            width = int(round(rangeInfo.get("width") / scale, 0))
            height = int(round(rangeInfo.get("height") / scale, 0))
            name = label.get("fieldName")
            crop_image_by_coords("text.png", f"{name}.png", x, y, width, height)
        return "111"

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.recognize)
