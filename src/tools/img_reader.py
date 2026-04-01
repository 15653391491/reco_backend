"""
通过opencv读取图片数据
"""
import numpy as np
import cv2
import os
import base64

from src.settings import STATIC_PATH


class ImgReader:
    def __init__(self):
        self.supported_formats = {
            'jpg': cv2.IMWRITE_JPEG_QUALITY,
            'jpeg': cv2.IMWRITE_JPEG_QUALITY,
            'png': cv2.IMWRITE_PNG_COMPRESSION,
            'bmp': None
        }

    def __call__(self, img_data):
        img = None
        #  本地图片路径
        if isinstance(img_data, str) and os.path.exists(img_data):
            img = cv2.imread(img_data, cv2.IMREAD_UNCHANGED)
        # base64格式
        elif isinstance(img_data, str) and (img_data.startswith("data:image/") or 'base64,' in img):
            img = self._base64_to_cv2(img_data)
        # Uint8Array类型图片
        elif isinstance(img_data, np.ndarray) and img_data.dtype == np.uint8:
            if len(img_data.shape) in (2, 3):
                img = img_data
            elif len(img_data.shape) == 1:
                img = cv2.imdecode(img_data, cv2.IMREAD_UNCHANGED)
        return img

    def _base64_to_cv2(self, base64_str: str):
        """
        base64转cv2
        """
        try:
            if "," in base64_str:
                base64_str = base64_str.split(",")[1]
            byte_data = base64.b64decode(base64_str)
            np_arr = np.frombuffer(byte_data, np.uint8)
            return cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        except base64.binascii.Error:
            print("错误：Base64字符串格式错误（含非法字符/长度不匹配）")
            return None
        except Exception as e:
            print(f"Base64解码失败：{e}")
            return None


img_reader = ImgReader()
if __name__ == '__main__':
    img_path = os.path.join(STATIC_PATH, 'source.png')
    result = img_reader(img_path)
    print(result)
