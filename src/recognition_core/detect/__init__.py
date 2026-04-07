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
from .img_to_text import ImageToText
from .model_detecter import *
from .paddle import UsePaddle
from .model_detecter import ModelDetecter
from .range_reco import RangeReco

range_reco = RangeReco()