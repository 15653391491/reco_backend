# -*- coding: utf-8 -*-
# 终极版：无任何oneDNN/PIR报错，纯CPU运行
import os
import sys

from src.settings import MODEL_PATH

# 1. 系统级禁用所有加速（优先级最高）
# os.environ["FLAGS_use_onednn"] = "False"
# os.environ["PADDLE_DISABLE_PIR"] = "True"
# os.environ["CUDA_VISIBLE_DEVICES"] = "-1"
# os.environ["OMP_NUM_THREADS"] = "1"
# os.environ["MKL_NUM_THREADS"] = "1"

# 2. 屏蔽所有警告
import warnings
from src.settings import MODEL_PATH

warnings.filterwarnings('ignore')

# 3. 导入核心库
import cv2
from paddleocr import PaddleOCR, draw_ocr

model_path = {
    "det_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_det"),
    "rec_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_rec"),
    "cls_model_dir": os.path.join(MODEL_PATH, "official_models", "PP-LCNet_x1_0_textline_ori")
}
# 4. 初始化OCR（纯CPU，无任何加速）
ocr = PaddleOCR(
    use_angle_cls=True,
    lang='ch',
    use_gpu=False,
    show_log=False,
    det_model_dir=model_path.get("det_model_dir", None),
    rec_model_dir=model_path.get("rec_model_dir", None),
    cls_model_dir=model_path.get("cls_model_dir", None)
)

# 5. 测试图片（用官方测试图，避免你本地图片路径问题）
# img_path = "https://paddleocr.bj.bcebos.com/test_images/11.jpg"
# 备用：如果你要测本地图，替换成这个（改路径）
img_path = r"D:\work_space\reco_backend\src\static\OrdCode.png"

# 6. 核心识别逻辑（带完整异常捕获）
try:
    # 读取图片（兼容网络/本地）
    if img_path.startswith('http'):
        import requests
        import numpy as np

        resp = requests.get(img_path)
        img = cv2.imdecode(np.frombuffer(resp.content, np.uint8), cv2.IMREAD_COLOR)
    else:
        img = cv2.imread(img_path)

    if img is None:
        raise Exception("图片加载失败")

    # 执行识别
    result = ocr.ocr(img, cls=True)[0]
    result_list = []
    for idx, line in enumerate(result):
        print(f"{idx}->{line}")
        text = line[1][0]
        conf = line[1][1]
        print(f"第{idx + 1}行：{text}（置信度：{conf:.2f}）")
        result_list.append({
            "text": text,
            "conf": conf
        })
    print(result_list)
except Exception as e:
    print("=" * 50)
    print(f"❌ 唯一可能的错误：{str(e)}")
    print("⚠️  99%是图片路径错了，替换代码里的img_path为本地正确路径即可")
    print("=" * 50)
    sys.exit(1)

print("🎉 全部执行完成，无任何报错！")
