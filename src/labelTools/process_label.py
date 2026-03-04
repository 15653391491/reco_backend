"""
处理标签
"""
import os

from src.settings import STATIC_PATH
from src.labelTools.process_min_label import ProcessMinLabel
from src.labelTools.process_sub_label import ProcessSubLabel


class ProcessLabel:
    def __init__(self, **kwargs):
        self.source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
        self.scale = kwargs.get("scale", 1)

    def process(self, label):
        """
        处理标签
        :param labels:
        :return:
        """
        # --- 获取标签信息 ---
        # 主子表
        minSub = label.get("minSub")
        if minSub == "1":
            ProcessMinLabel(source_path=self.source_path, scale=self.scale).process(label)
        elif minSub == "2":
            ProcessSubLabel(source_path=self.source_path, scale=self.scale).process(label)
