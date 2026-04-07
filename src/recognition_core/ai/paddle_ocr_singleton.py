"""
百度飞桨 OCR 识别（单例模式 + 显式加载 + 路径/数组双兼容）
保证全局只加载一次模型，性能最优
"""
import os
from paddleocr import PaddleOCR

from src.settings import MODEL_PATH


class PaddleOCRSingleton:
    """单例模式：确保PaddleOCR只初始化一次"""
    _instance = None
    _ocr = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load_model(self):
        """
        显式加载模型（全局只加载一次）
        项目启动时调用一次即可
        """
        if self._ocr is not None:
            return  # 已经加载过，直接返回

        # 模型路径配置
        model_path = {
            "det_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_det"),
            "rec_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_rec"),
            "cls_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-LCNet_x1_0_textline_ori")
        }

        # 初始化OCR（只执行一次）
        self._ocr = PaddleOCR(
            use_angle_cls=True,
            lang='ch',
            use_gpu=False,
            show_log=False,
            det_model_dir=model_path.get("det_model_dir"),
            rec_model_dir=model_path.get("rec_model_dir"),
            cls_model_dir=model_path.get("cls_model_dir")
        )
        print("✅ 百度飞桨OCR模型加载完成（单例）")

    @property
    def ocr(self):
        """获取OCR实例，未加载则自动加载"""
        if self._ocr is None:
            self.load_model()
        return self._ocr

