"""
处理子表标签
"""
import os

from src.settings import STATIC_PATH
from src.tools.img_tools import crop_image_by_crop_memory
from recognition_core.detect.recognize_img import RecognizeImg

class ProcessSubLabelMember:
    def __init__(self, **kwargs):
        self.source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
        self.scale = kwargs.get("scale", 1)

    def process(self, label):
        """
        处理标签
        :param label:
        :return:
        """
        # 裁切方向
        direction = label.get("direction")
        # 字表名
        sub_name = label.get("subName")
        # 字段名
        field_name = label.get("fieldName")
        # 字段编码
        name = label.get("field")
        result = []
        if direction == "1":
            result = self.no_crop(label=label)
        elif direction == "2":
            result = self.up_crop(label=label)
        elif direction == "3":
            result = self.down_crop(label=label)
        elif direction == "4":
            result = self.left_crop(label=label)
        elif direction == "5":
            result = self.right_crop(label=label)
        return {
            "field": name,
            "fieldName": field_name,
            "value": result,
            "subName": sub_name,
            "minSub": "2"
        }

    def no_crop(self, **kwargs):
        """
        只裁切一次
        :param kwargs:
        :return:
        """
        label = kwargs.get("label")
        # --- 获取标签信息 ---
        # 字段编码
        name = label.get("field")
        # 字段类型
        field_type = label.get("fieldType")
        # 处理区域信息
        range_info = label.get("rangeInfo")
        # --- 开始裁切 ---
        # 切图保存路径
        part_path = os.path.join(STATIC_PATH, f"{name}.png")
        # 裁切信息
        crop_params = {
            "source_path": self.source_path,
            "save_path": part_path,
            "x": range_info.get("x"),
            "y": range_info.get("y"),
            "width": range_info.get("width"),
            "height": range_info.get("height"),
            "scale": self.scale,
        }
        crop_image_by_crop_memory(**crop_params)
        result = RecognizeImg(reco_type=field_type).recognize_img(img_path=part_path)
        return [{
            "row": 0,
            "value": result
        }]

    def down_crop(self, **kwargs):
        """
        向下裁切
        :param kwargs:
        :return:
        """
        label = kwargs.get("label")
        # --- 获取标签信息 ---
        # 字段编码
        name = label.get("field")
        # 字段类型
        field_type = label.get("fieldType")
        # 处理区域信息
        range_info = label.get("rangeInfo")
        # 偏移量
        offset = label.get("offset", 1)
        # 最大偏移量
        max_offset = label.get("maxOffset", 1)
        # --- 开始裁切 ---
        # 裁切数量
        crop_num = int(max_offset) // int(offset)
        result_list = []
        for i in range(crop_num):
            part_path = os.path.join(STATIC_PATH, f"{name}-{i}.png")
            crop_params = {
                "source_path": self.source_path,
                "save_path": part_path,
                "x": range_info.get("x"),
                "y": float(range_info.get("y")) + i * float(offset),
                "width": range_info.get("width"),
                "height": range_info.get("height"),
                "scale": self.scale,
            }
            crop_image_by_crop_memory(**crop_params)
            result = RecognizeImg(reco_type=field_type).recognize_img(part_path)
            result_list.append({
                "row": i,
                "value": result
            })
        return result_list

    def up_crop(self, **kwargs):
        """
        向上裁切
        :param kwargs:
        :return:
        """
        label = kwargs.get("label")
        # --- 获取标签信息 ---
        # 字段编码
        name = label.get("field")
        # 字段类型
        field_type = label.get("fieldType")
        # 处理区域信息
        range_info = label.get("rangeInfo")
        # 偏移量
        offset = label.get("offset", 1)
        # 最大偏移量
        max_offset = label.get("maxOffset", 1)
        # --- 开始裁切 ---
        # 裁切数量
        crop_num = int(max_offset) // int(offset)
        result_list = []
        for i in range(crop_num):
            part_path = os.path.join(STATIC_PATH, f"{name}-{i}.png")
            crop_params = {
                "source_path": self.source_path,
                "save_path": part_path,
                "x": range_info.get("x"),
                "y": float(range_info.get("y")) - i * float(offset),
                "width": range_info.get("width"),
                "height": range_info.get("height"),
                "scale": self.scale,
            }
            crop_image_by_crop_memory(**crop_params)
            result = RecognizeImg(reco_type=field_type).recognize_img(part_path)
            result_list.append({
                "row": i,
                "value": result
            })
        return result_list

    def left_crop(self, **kwargs):
        """
        向左裁切
        :param kwargs:
        :return:
        """
        label = kwargs.get("label")
        # --- 获取标签信息 ---
        # 字段编码
        name = label.get("field")
        # 字段类型
        field_type = label.get("fieldType")
        # 处理区域信息
        range_info = label.get("rangeInfo")
        # 偏移量
        offset = label.get("offset", 1)
        # 最大偏移量
        max_offset = label.get("maxOffset", 1)
        # --- 开始裁切 ---
        # 裁切数量
        crop_num = int(max_offset) // int(offset)
        result_list = []
        for i in range(crop_num):
            part_path = os.path.join(STATIC_PATH, f"{name}-{i}.png")
            crop_params = {
                "source_path": self.source_path,
                "save_path": part_path,
                "x": float(range_info.get("x")) - i * float(offset),
                "y": range_info.get("y"),
                "width": range_info.get("width"),
                "height": range_info.get("height"),
                "scale": self.scale,
            }
            crop_image_by_crop_memory(**crop_params)
            result = RecognizeImg(reco_type=field_type).recognize_img(part_path)
            result_list.append({
                "row": i,
                "value": result
            })
        return result_list

    def right_crop(self, **kwargs):
        """
        向右裁切
        :param kwargs:
        :return:
        """
        label = kwargs.get("label")
        # --- 获取标签信息 ---
        # 字段编码
        name = label.get("field")
        # 字段类型
        field_type = label.get("fieldType")
        # 处理区域信息
        range_info = label.get("rangeInfo")
        # 偏移量
        offset = label.get("offset", 1)
        # 最大偏移量
        max_offset = label.get("maxOffset", 1)
        # --- 开始裁切 ---
        # 裁切数量
        crop_num = int(max_offset) // int(offset)
        result_list = []
        for i in range(crop_num):
            part_path = os.path.join(STATIC_PATH, f"{name}-{i}.png")
            crop_params = {
                "source_path": self.source_path,
                "save_path": part_path,
                "x": float(range_info.get("x")) + i * float(offset),
                "y": range_info.get("y"),
                "width": range_info.get("width"),
                "height": range_info.get("height"),
                "scale": self.scale,
            }
            crop_image_by_crop_memory(**crop_params)
            result = RecognizeImg(reco_type=field_type).recognize_img(part_path)
            result_list.append({
                "row": i,
                "value": result
            })
        return result_list
