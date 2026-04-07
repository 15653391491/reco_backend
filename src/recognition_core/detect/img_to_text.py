"""
通过图片识别文字
:description:
使用easy_ocr
"""
import time

from recognition_core.detect.paddle import UsePaddle



class ImageToText:
    def __call__(self, img):
        """
        识别图片
        """
        return self.recognize(img=img)

    def recognize(self, img):
        """
        识别函数
        :param img: 图片地址
        :return: 识别的文本字符串
        """
        time_1 = time.time()
        ocr = UsePaddle()
        result = ocr.reco(img)
        time_2 = time.time()
        print(f"识别用时 -> {time_2 - time_1}")
        return result

image_to_text = ImageToText()
