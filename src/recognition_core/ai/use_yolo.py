"""
使用yolo8模型进行目标检测（单例模式）
1.检测结果保存为图片,并收集检测结果
2.根据目标边框进行裁切
3.修复：4通道（RGBA）图片兼容问题，支持路径/OpenCV数组/前端传入图片
"""
import os
import numpy as np
import cv2  # 新增：用于图片通道转换、格式处理

from src.tools import walk_img, move_file, generate_img_name, clean, delete_image_by_path
from src.settings import STATIC_PATH, DEBUG
from src.recognition_core.ai.yolo_singleton import YOLOSingleton


class UseYOLO:
    """
    模型检测（使用单例YOLO）
    """

    def __init__(self, result_path=None):
        """
        模型检测
        Args:
            result_path: 结果路径 默认路径在src.static.result下
        """
        if result_path is None:
            result_path = os.path.join(*[STATIC_PATH, "result"])

        # 使用单例模型
        self.yolo_singleton = YOLOSingleton()
        self.model = self.yolo_singleton.model  # 自动加载

        self.result_path = result_path

    def reload_model(self, model_path=None):
        """
        重新加载模型
        Args:
            model_path: 模型路径
        """
        self.yolo_singleton.load_model(model_path)
        self.model = self.yolo_singleton.model

    def detect(self, img_input):
        """
        检测（兼容：图片路径 / opencv读取的numpy数组 / 前端传入的4通道图片）
        修复：4通道（RGBA）转3通道（BGR），解决模型通道不匹配报错
        Args:
            img_input: 图片路径（str） 或 opencv读取的图片数组（numpy.ndarray）
        """
        # 第一步：统一处理输入，转换为模型支持的3通道BGR格式
        if isinstance(img_input, str):
            # 输入是图片路径：读取为3通道BGR数组
            img = cv2.imread(img_input)
            if img is None:
                raise ValueError("图片路径不存在或无法读取")
            source = self._handle_image_channels(img)

        elif isinstance(img_input, np.ndarray):
            # 输入是numpy数组（OpenCV读取/前端传入）：处理通道数
            source = self._handle_image_channels(img_input.copy())

        else:
            raise TypeError(f"不支持的输入类型：{type(img_input)}，仅支持图片路径或numpy数组")

        # 第二步：执行YOLO检测（此时source已确保是3通道，避免报错）
        result = self.model.predict(
            source=source,
            save=True,
            conf=0.3,
            show=False,
            visualize=False,
            verbose=False)

        # 第三步：解析检测结果（原有逻辑不变）
        result_list = []
        for res in result:
            for box in res.boxes:
                cls_id = int(box.cls[0])
                cls_name = self.model.names[cls_id]
                result_info = {
                    "type": cls_id,
                    "cls_name": cls_name,
                    "conf": round(float(box.conf[0]), 2)
                }
                # 位置信息
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                result_info["center_x"] = int((x1 + x2) / 2)
                result_info["center_y"] = int((y1 + y2) / 2)
                result_info["width"] = int(x2 - x1)
                result_info["height"] = int(y2 - y1)

                result_list.append(result_info)

        self._collect()
        return result_list

    def _handle_image_channels(self, img):
        """
        处理图片通道：统一转为3通道BGR格式，解决4通道报错
        Args:
            img: numpy.ndarray（图片数组）
        Returns: 3通道BGR格式图片数组
        """
        # 1. 4通道（RGBA）→ 3通道（BGR）：去除透明通道
        if len(img.shape) == 3 and img.shape[2] == 4:
            return cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
        # 2. 1通道（灰度图）→ 3通道（BGR）：灰度图转彩色图
        elif len(img.shape) == 2:
            return cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        # 3. 3通道（BGR/RGB）：直接返回（若为RGB，YOLO会自动适配，无需额外转换）
        elif len(img.shape) == 3 and img.shape[2] == 3:
            return img
        # 4. 其他异常通道数：抛出异常，便于排查
        else:
            raise ValueError(f"不支持的图片通道数：{img.shape[2] if len(img.shape)==3 else 1}，仅支持1/3/4通道")

    def _collect(self):
        """
        收集检测结果
        """
        result = walk_img("runs")
        for res in result:
            if DEBUG:
                img_name = os.path.basename(res)
                suffix = img_name.split(".")[-1]
                new_img_name = generate_img_name(suffix=f".{suffix}", prefix="detect_")
                move_file(res, os.path.join(str(self.result_path), new_img_name))
            else:
                delete_image_by_path(res)
        clean("runs")