"""
使用yolo8模型进行目标检测（单例模式）
1.检测结果保存为图片,并收集检测结果
2.根据目标边框进行裁切
"""
import os

from src.tools import walk_img, move_file, generate_img_name, clean, delete_image_by_path
from src.settings import STATIC_PATH, DEBUG
from src.recognition_core.ai.yolo_singleton import YOLOSingleton


class UseYOLO:
    """
    模型检测（使用单例YOLO）
    """

    def __init__(self, result_path=None):
        """
        模型检测
        Args:
            result_path: 结果路径 默认路径在src.static.result下
        """
        if result_path is None:
            result_path = os.path.join(*[STATIC_PATH, "result"])

        # 使用单例模型
        self.yolo_singleton = YOLOSingleton()
        self.model = self.yolo_singleton.model  # 自动加载

        self.result_path = result_path

    def reload_model(self, model_path):
        """
        重新加载模型
        Args:
            model_path: 模型路径
        """
        self.yolo_singleton.load_model(model_path)
        self.model = self.yolo_singleton.model

    def detect(self, img_path):
        """
        检测
        Args:
            img_path: 图片路径
        """
        result = self.model.predict(
            source=img_path,
            save=True,
            conf=0.3,
            show=False,
            visualize=False,
            verbose=False)

        result_list = []
        for res in result:
            for box in res.boxes:
                cls_id = int(box.cls[0])
                cls_name = self.model.names[cls_id]
                result_info = {
                    "type": cls_id,
                    "cls_name": cls_name,
                    "conf": round(float(box.conf[0]), 2)
                }
                # 位置信息
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                result_info["center_x"] = int((x1 + x2) / 2)
                result_info["center_y"] = int((y1 + y2) / 2)
                result_info["width"] = int(x2 - x1)
                result_info["height"] = int(y2 - y1)

                result_list.append(result_info)

        self._collect()
        return result_list

    def _collect(self):
        """
        收集检测结果
        """
        result = walk_img("runs")
        for res in result:
            if DEBUG:
                img_name = os.path.basename(res)
                suffix = img_name.split(".")[-1]
                new_img_name = generate_img_name(suffix=f".{suffix}", prefix="detect_")
                move_file(res, os.path.join(str(self.result_path), new_img_name))
            else:
                delete_image_by_path(res)
        clean("runs")
