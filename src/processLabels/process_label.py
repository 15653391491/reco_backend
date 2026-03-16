"""
处理标签
"""
import os

from src.settings import STATIC_PATH
from src.processLabels.process_min_label import ProcessMinLabel
from src.processLabels.process_sub_label import ProcessSubLabel


class ProcessLabel:
    def __init__(self, **kwargs):
        self.source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
        self.scale = kwargs.get("scale", 1)

    def process(self, label):
        """
        处理标签
        :param labels: 标签
        :return:
        """
        # --- 获取标签信息 ---
        # 主子表
        min_sub = label.get("minSub", "1")
        if min_sub == "1":
            return ProcessMinLabel(source_path=self.source_path, scale=self.scale).process(label)
        elif min_sub == "2":
            return ProcessSubLabel(source_path=self.source_path, scale=self.scale).process(label)
        else:
            raise ValueError("处理失败")
