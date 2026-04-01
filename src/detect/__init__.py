"""
图片识别类
:description:
输入一个类型来决定使用的识别类

- 1 - 条形码
- 2 - 二维码
- 3 - 文本
- 4 - 数值
- 5 - 开关
- 6 - 单选
- 7 - 多选
- 8 - 图片
"""
from src.detect.img_to_text import ImageToText
from src.tools.img_tools import delete_image_by_path
from src.settings import DEBUG
from .model_detecter import *
from .paddle import UsePaddle
from .model_detecter import ModelDetecter
from .range_reco import RangeReco

range_reco = RangeReco()


class RecognizeImg:
    reco_type = "3"

    def __init__(self, **kwargs):
        self.reco_type = kwargs.get("reco_type", "3")

    def recognize_img(self, img_path):
        """
        图片ocr识别
        :param img_path:
        :return:
        """
        result = ""
        if self.reco_type == "3":
            result = ImageToText().recognize(img_path)
        if not DEBUG:
            delete_image_by_path(img_path)
        return result
