"""
通过opencv读取图片数据
"""
import numpy as np
import cv2


class ImgReader:
    def __call__(self, img):
        print(type(img))
