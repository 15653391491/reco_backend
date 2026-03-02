"""
通过图片识别文字
:description:
使用easy_ocr
"""
import platform
import os
import sys
import easyocr
from imageio.plugins.ffmpeg import download

# 校验Python版本（确保3.12+）
assert sys.version_info >= (3, 12), "请使用Python 3.12及以上版本"

from src.settings import STATIC_PATH


class ImageToText:
    def recognize(self, img_path):
        """
        识别函数
        :param img_path: 图片地址
        :return:
        """
        if not os.path.isfile(img_path):
            raise ValueError(f"错误：图片文件不存在 → {img_path}")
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
            result = reader.readtext(
                image_path=img_path,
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
        sys_name = platform.system()
        if sys_name == "Windows":
            return os.path.join(os.path.expanduser('~'), '.EasyOCR', 'model')
        elif sys_name == "Darwin" or "iOS" in sys.platform:  # iOS/Pythonista识别标识
            return os.path.join(os.path.expanduser('~'), 'Documents', 'EasyOCR_Models')
        else:
            return os.path.join(os.path.expanduser('~'), '.EasyOCR', 'model')
