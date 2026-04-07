"""
百度飞桨 OCR 识别（单例模式 + 显式加载 + 路径/数组双兼容）
保证全局只加载一次模型，性能最优
"""
import cv2
import numpy as np

from src.recognition_core.ai.paddle_ocr_singleton import PaddleOCRSingleton


# ============== 业务工具类 ==============
class UsePaddle:
    def __init__(self):
        self.ocr_singleton = PaddleOCRSingleton()
        self.ocr = self.ocr_singleton.ocr  # 自动加载模型

    def reco(self, img_input):
        """
        图片文字识别（兼容：图片路径 / numpy数组）
        :param img_input: 图片路径 或 图片数组
        :return: 识别文本 / 失败提示
        """
        try:
            # 统一图片格式
            if isinstance(img_input, str):
                img = cv2.imread(img_input)
                if img is None:
                    return "识别失败：图片不存在或无法读取"

            elif isinstance(img_input, np.ndarray):
                img = img_input.copy()
                if len(img.shape) == 3 and img.shape[2] == 4:
                    img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
                elif len(img.shape) == 2:
                    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

            else:
                return f"识别失败：不支持的输入类型 {type(img_input)}"

            # OCR识别
            result = self.ocr.ocr(img, cls=True)

            if not result or len(result) == 0:
                return "识别失败：无结果"

            # 解析结果
            if isinstance(result[0], list) and len(result[0]) > 0:
                return result[0][0][1][0]
            return "识别失败"

        except Exception as e:
            print(f"OCR识别异常：{str(e)}")
            return "识别失败"
