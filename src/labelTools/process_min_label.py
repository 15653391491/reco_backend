"""
处理主表标签
"""
import os

from src.imgTools.img_to_text import ImageToText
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
        # 字段编码
        name = label.get("field")
        # 字段名
        fieldName = label.get("fieldName")
        # 字段类型
        fieldType = label.get("fieldType")
        # 处理区域信息
        rangeInfo = label.get("rangeInfo")
        # 切图保存路径
        part_path = os.path.join(STATIC_PATH, f"{name}.png")
        # 裁剪图片
        crop_params = {
            "source_path": self.source_path,
            "save_path": part_path,
            "x": rangeInfo.get("x"),
            "y": rangeInfo.get("y"),
            "width": rangeInfo.get("width"),
            "height": rangeInfo.get("height"),
            "scale": self.scale,
        }
        crop_image_by_crop(**crop_params)
        # 识别
        result = self.recognize(file_path=part_path, field_type=fieldType)
        return {
            "value": result,
            "field": name,
            "fieldName": fieldName,
        }

    def recognize(self, **kwargs) -> str:
        """
        识别
        :param kwargs:
        :return:
        """
        # 识别路径
        file_path = kwargs.get("file_path")
        # 识别类型
        field_type = kwargs.get("field_type")
        result = ""
        if field_type == "3":
            result = ImageToText().recognize(file_path)
        return result
