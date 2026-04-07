"""
分区识别
"""
import os
import json

from src.tools import read_img
from src.settings import DEBUG, STATIC_PATH
from recognition_core.processLabels.process_label import ProcessLabel


class RangeReco:
    def __call__(self, **kwargs):
        """
        kwargs:

        """
        # --- 取参 ---
        labels = kwargs.get('labels', [])
        scale = kwargs.get('scale', 1)
        img_bytes = kwargs.get('img_bytes', b'')
        # --- 读取图片 ---
        img = read_img(img_bytes)
        if DEBUG:
            default_img_path = os.path.join(STATIC_PATH, "source.png")
            read_img.save_image(img, default_img_path)
        # --- 处理标签 ---
        result_list = []
        for label in labels:
            result_dict = ProcessLabel(source_path=img, scale=scale).process(label)
            result_list.append(result_dict)
        return ("success", json.dumps(result_list))
