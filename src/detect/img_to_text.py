"""
通过图片识别文字
:description:
使用easy_ocr
"""
import platform
import os
import sys
import easyocr
import cv2  # 新增：用于图片灰度化预处理

from src.settings import MODEL_PATH
# 校验Python版本（确保3.12+）
assert sys.version_info >= (3, 12), "请使用Python 3.12及以上版本"


class ImageToText:
    def recognize(self, img_path):
        """
        识别函数
        :param img_path: 图片地址
        :return: 识别的文本字符串
        """
        # 1. 保留原有文件校验逻辑
        if not os.path.isfile(img_path):
            raise ValueError(f"错误：图片文件不存在 → {img_path}")

        # 2. 新增：图片预处理（转为灰度图，解决维度解包问题）
        img = cv2.imread(img_path)
        if img is None:
            raise ValueError(f"错误：无法读取图片文件 → {img_path}")
        # 转为灰度图（消除通道维度，shape从3维→2维）
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # 3. 保留原有模型初始化逻辑
        model_path = self.get_model_path()
        download_enabled = os.path.exists(model_path)
        reader = easyocr.Reader(
            lang_list=['ch_sim', 'en'],
            gpu=False,  # 3.12下GPU加速易出问题，强制CPU更稳定
            model_storage_directory=model_path,
            download_enabled=download_enabled,  # 断网保护，仅用本地模型
            verbose=False  # 关闭冗余日志，适配3.12的日志模块
        )

        try:
            # 4. 核心改动：传入灰度图而非图片路径，其余参数完全保留
            result = reader.readtext(
                img_gray,  # 替换：从img_path改为灰度图对象
                adjust_contrast=True,
                detail=0,
                paragraph=True  # 3.12下paragraph参数更稳定，合并连续文本
            )
            full_text = '\n'.join(result)
            return full_text if full_text else ""
        except Exception as e:
            raise e

    @staticmethod
    def get_model_path():
        """
        获取模型路径
        :return:
        """
        return MODEL_PATH