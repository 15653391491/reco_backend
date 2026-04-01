"""
分区识别
"""
import os.path

from src.tools import read_img
from src.settings import DEBUG, STATIC_PATH


class RangeReco:
    def __call__(self, **kwargs):
        """
        kwargs:

        """
        labels = kwargs.get('labels', [])
        scale = kwargs.get('scale', 1)
        img_bytes = kwargs.get('img_bytes', b'')
        img = read_img(img_bytes)
        if DEBUG:
            default_img_path = os.path.join(STATIC_PATH, "source.png")
            read_img.save_image(img, default_img_path)
        return ("success", "111")
