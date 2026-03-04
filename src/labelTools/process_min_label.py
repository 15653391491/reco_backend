"""
处理主表标签
"""
import os

from src.settings import STATIC_PATH
from src.imgTools.img_tools import crop_image_by_crop


class ProcessMinLabel:
    def __init__(self, **kwargs):
        self.source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
        self.scale = kwargs.get("scale", 1)

    def process(self, label):
        """
        处理标签
        :param label:
        :return:
        """
        # --- 获取标签信息 ---
        name = label.get("field")
        fieldName = label.get("fieldName")
        # 字段类型
        fieldType = label.get("fieldType")
        # 处理区域信息
        rangeInfo = label.get("rangeInfo")
        crop_params = {
            "source_path": self.source_path,
            "save_path": os.path.join(STATIC_PATH, f"{name}.png"),
            "x": rangeInfo.get("x"),
            "y": rangeInfo.get("y"),
            "width": rangeInfo.get("width"),
            "height": rangeInfo.get("height"),
            "scale": self.scale,
        }
        crop_image_by_crop(**crop_params)
        pass
