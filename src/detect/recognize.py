"""
图片分割识别
"""
import json
import os

from api.websocket_server import start_websocket_server
from src.tools.img_tools import base64_to_png, base64_to_cv
from src.settings import STATIC_PATH, DEBUG
from detect.processLabels.process_label import ProcessLabel
from src.detect import ModelDetecter

global_md = ModelDetecter()


class Recognize:
    def __init__(self):
        self.md = global_md
        # img_path = os.path.join(STATIC_PATH, "source.png")
        # self.md.detect(img_path=img_path)

    def handle_message(self, message: str):
        """
        处理消息
        :param message:
        :return:
        """
        if DEBUG:
            return self.process_img(message)
        else:
            return self.process_img_cv(message)

    def process_img(self, message):
        """
        通过保存的方式处理图片
        """
        data = json.loads(message)
        # base64格式的图片
        img_base64 = data.get('imgBase64')
        # 图片缩放比
        scale = data.get("scale")
        # 识别类型 1 - 标签识别 2 - 物品识别
        reco_type = data.get("recoType", "1")
        # --- 保存图片 ---
        source_path = os.path.join(STATIC_PATH, "source.png")
        base64_to_png(img_base64, source_path)
        # --- 处理图片 ---
        if reco_type == "1":
            # 标签信息包括标签的字段名 字段 以及标签区域信息
            labels = data.get("labels")
            # 结果列表
            result_list = []
            # --- 处理标签 ---
            for label in labels:
                result_dict = ProcessLabel(source_path=source_path, scale=scale).process(label)
                result_list.append(result_dict)
            return json.dumps(result_list)
        elif reco_type == "2":
            result_list = self.md.detect(img_path=source_path)
            return json.dumps(result_list)
        return "down"

    def process_img_cv(self, message):
        """
        通过opencv 处理图片
        """
        data = json.loads(message)
        # base64格式的图片
        img_base64 = data.get('imgBase64')
        # 图片缩放比
        scale = data.get("scale")
        # 识别类型 1 - 标签识别 2 - 物品识别
        reco_type = data.get("recoType", "1")
        # --- 将base64转为opencv格式 ---
        img = base64_to_cv(img_base64)
        # # --- 处理图片 ---
        if reco_type == "1":
            # 标签信息包括标签的字段名 字段 以及标签区域信息
            labels = data.get("labels")
            # 结果列表
            result_list = []
            source_path = os.path.join(STATIC_PATH, "source.png")
            base64_to_png(img_base64, source_path)
            # --- 处理标签 ---
            for label in labels:
                result_dict = ProcessLabel(source_path=source_path, scale=scale).process(label)
                result_list.append(result_dict)
            return json.dumps(result_list)
        elif reco_type == "2":
            result_list = self.md.detect(img_path=img)
            return json.dumps(result_list)
        return "down"

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.handle_message)


if __name__ == '__main__':
    Recognize().run()
