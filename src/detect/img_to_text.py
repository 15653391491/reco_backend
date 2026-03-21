"""
通过图片识别文字
:description:
使用easy_ocr
"""
from src.detect.paddle import UsePaddle


class ImageToText:
    def recognize(self, img_path):
        """
        识别函数
        :param img_path: 图片地址
        :return: 识别的文本字符串
        """
        ocr = UsePaddle()
        return ocr.reco(img_path)
