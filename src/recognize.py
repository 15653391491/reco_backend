"""
图片分割识别
"""
import json
import os

from src.websocket_server import start_websocket_server
from src.tools.img_tools import base64_to_png
from src.settings import STATIC_PATH, MODEL_PATH
from src.processLabels.process_label import ProcessLabel
from src.detect import ModelDetecter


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
        # 图片缩放比
        scale = data.get("scale")
        # 识别类型 1 - 标签识别 2 - 物品识别
        reco_type = data.get("recoType", "1")
        # --- 保存图片 ---
        source_path = os.path.join(STATIC_PATH, "source.png")
        base64_to_png(img_base64, source_path)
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
            model_path = os.path.join(MODEL_PATH, "best.pt")
            md = ModelDetecter(model_path=model_path)
            result_list = md.detect(source_path)
            return json.dumps(result_list)
        return ""

    def run(self):
        """
        运行
        :return:
        """
        start_websocket_server("0.0.0.0", 1213, self.handle_message)

if __name__ == '__main__':
    Recognize().run()