"""
通过opencv读取图片数据
- 本地路径
- Base64字符串
- Uint8Array（numpy.uint8)
- 二进制字节流
- 网络URL
"""
import numpy as np
import cv2
import os
import base64
import requests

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
        elif isinstance(img_data, str) and (img_data.startswith("data:image/") or 'base64,' in img_data):
            img = self._base64_to_cv2(img_data)
        # Uint8Array类型图片
        elif isinstance(img_data, np.ndarray) and img_data.dtype == np.uint8:
            if len(img_data.shape) in (2, 3):
                img = img_data
            elif len(img_data.shape) == 1:
                img = cv2.imdecode(img_data, cv2.IMREAD_UNCHANGED)
        # 二进制字节流
        elif isinstance(img_data, bytes):
            np_arr = np.frombuffer(img_data, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        # 网络URL
        elif isinstance(img_data, str) and img_data.startswith(('http://', 'https://')):
            try:
                resp = requests.get(img_data, timeout=10)
                resp.raise_for_status()
                np_arr = np.frombuffer(resp.content, np.uint8)
                img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
            except ImportError:
                print("错误：解析网络图片需安装requests → pip install requests")
            except Exception as e:
                print(f"网络图片解析失败：{e}")
        # 列表转字节流
        elif isinstance(img_data, list):
            img_data = bytes(img_data)
            np_arr = np.frombuffer(img_data, np.uint8)
            img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)
        else:
            raise ValueError("解析识别")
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

    def save_image(self,
                   img: np.ndarray,
                   save_path: str,
                   quality: int = 95,
                   compression: int = 3) -> bool:
        """
        保存图片到指定路径，支持自定义格式和质量
        :param img: OpenCV图像数组
        :param save_path: 保存路径（如：./output.png、D:/test.jpg）
        :param quality: JPG质量（0-100，默认95）
        :param compression: PNG压缩级别（0-9，0无压缩，9最高，默认3）
        :return: 保存成功返回True，失败返回False
        """
        if img is None:
            print("错误：图像数据为空，无法保存")
            return False

        # 解析保存格式（从路径后缀提取）
        ext = os.path.splitext(save_path)[1].lower().lstrip('.')
        if ext not in self.supported_formats:
            print(f"错误：不支持的保存格式{ext}，默认转为jpg")
            ext = 'jpg'
            save_path = f"{os.path.splitext(save_path)[0]}.jpg"

        # 创建保存目录（如果不存在）
        save_dir = os.path.dirname(save_path)
        if save_dir and not os.path.exists(save_dir):
            os.makedirs(save_dir, exist_ok=True)

        # 设置保存参数
        params = []
        if ext in ['jpg', 'jpeg']:
            params = [self.supported_formats[ext], quality]
        elif ext == 'png':
            params = [self.supported_formats[ext], compression]

        # 执行保存
        try:
            cv2.imwrite(save_path, img, params)
            print(f"图片保存成功：{save_path}")
            return True
        except Exception as e:
            print(f"图片保存失败：{e}")
            return False
