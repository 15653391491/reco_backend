from src.tools import read_img
from src.recognition_core.ai.use_yolo import UseYOLO


def things_detect(img_bytes):
    """
    物品检测
    """
    img = read_img(img_bytes)
    return UseYOLO().detect(img)
