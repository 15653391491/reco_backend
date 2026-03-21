"""
通过图片识别文字
:description:
使用easy_ocr
"""
import time

from src.detect.paddle import UsePaddle


class ImageToText:
    def recognize(self, img_path):
        """
        识别函数
        :param img_path: 图片地址
        :return: 识别的文本字符串
        """
        time_1 = time.time()
        ocr = UsePaddle()
        result = ocr.reco(img_path)
        time_2 = time.time()
        print(f"识别用时 -> {time_2 - time_1}")
        return result
