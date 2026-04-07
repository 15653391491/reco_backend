"""
使用yolo8模型进行目标检测（单例模式）
1.检测结果保存为图片,并收集检测结果
2.根据目标边框进行裁切
"""
from ultralytics import YOLO
import os

from src.settings import MODEL_PATH


class YOLOSingleton:
    """YOLO 模型单例类，全局只加载一次"""
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_model(self, model_path=None):
        """
        显式加载模型（全局只加载一次）
        """
        if self._model is not None:
            return  # 已加载，直接返回

        # 默认模型路径
        if model_path is None:
            model_path = os.path.join(MODEL_PATH, "best.pt")

        self._model = YOLO(model_path)
        print("✅ YOLO 模型加载完成（单例）")

    @property
    def model(self):
        """获取模型实例，未加载则自动加载"""
        if self._model is None:
            self.load_model()
        return self._model
