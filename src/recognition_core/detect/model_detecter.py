"""
使用yolo8模型进行目标检测
1.检测结果保存为图片,并收集检测结果
2.根据目标边框进行裁切
"""
from ultralytics import YOLO
import os

from src.tools import walk_img, move_file, generate_img_name, clean, delete_image_by_path
from src.settings import STATIC_PATH, DEBUG, MODEL_PATH

model_path = os.path.join(MODEL_PATH, "best.pt")

GLOBAL_YOLO = YOLO(model_path)


class ModelDetecter:
    """
    模型检测
    """

    def __init__(self, result_path=None):
        """
        模型检测
        Args:
            result_path: 结果路径 默认路径在src.static.result下
        """
        if result_path is None:
            result_path = os.path.join(*[STATIC_PATH, "result"])
        self.model = GLOBAL_YOLO
        self.result_path = result_path
        print("yolo模型加载成功")

    def reload_model(self, model_path):
        """
        重新加载模型
        Args:
            model_path: 模型路径
        """
        GLOBAL_YOLO: YOLO = YOLO(model_path)
        self.model = GLOBAL_YOLO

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
            show=False,  # 强制关闭窗口
            visualize=False,  # 禁用特征可视化
            verbose=False)
        result_list = []
        for res in result:
            for box in res.boxes:
                cls_id = int(box.cls[0])
                cls_name = self.model.names[cls_id]
                result_info = {}
                result_info["type"] = cls_id
                result_info["cls_name"] = cls_name
                result_info["conf"] = round(float(box.conf[0]), 2)
                result_list.append(result_info)
                # 位置信息
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()  # 转CPU并转为numpy数组
                center_x = int((x1 + x2) / 2)
                center_y = int((y1 + y2) / 2)
                width = int(x2 - x1)
                height = int(y2 - y1)
                result_info["center_x"] = center_x
                result_info["center_y"] = center_y
                result_info["width"] = width
                result_info["height"] = height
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
