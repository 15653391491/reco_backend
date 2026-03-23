"""
百度飞桨 OCR 识别（实例缓存版 + 兼容路径/数组输入）
"""
import os
import warnings
import cv2
import numpy as np
from src.settings import MODEL_PATH

# ===================== 全局初始化（只执行一次）=====================
os.environ["PADDLE_PDX_CACHE_HOME"] = MODEL_PATH
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'False'
os.environ['PYTHONWARNINGS'] = 'ignore'

# 提前导入并创建 OCR 实例
from paddleocr import PaddleOCR

# 文本检测模型
text_detection_model_dir = os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_det")
# 文本识别模型
text_recognition_model_dir = os.path.join(MODEL_PATH, "official_models", "PP-OCRv5_server_rec")
# 文本行方向分类模型
textline_orientation_model_dir = os.path.join(MODEL_PATH, "official_models", "PP-LCNet_x1_0_textline_ori")
# 全局识别
GLOBAL_OCR_INSTANCE = PaddleOCR(
    use_textline_orientation=True,
    text_detection_model_dir=text_detection_model_dir,
    text_recognition_model_dir=text_recognition_model_dir,
    textline_orientation_model_dir=textline_orientation_model_dir,
    lang='ch',
)


class UsePaddle:
    def __init__(self):
        self.ocr = GLOBAL_OCR_INSTANCE

    def reco(self, img_input):
        """
        图片文字识别（兼容：图片路径字符串 / numpy数组）
        :param img_input: 图片路径 OR 裁剪后的numpy数组
        :return: 识别文本 / 识别失败
        """
        try:
            # 第一步：统一转换为PaddleOCR支持的BGR格式数组
            if isinstance(img_input, str):
                # 输入是路径：读取为BGR数组
                img = cv2.imread(img_input)
                if img is None:
                    return "识别失败：图片路径不存在/无法读取"
            elif isinstance(img_input, np.ndarray):
                # 输入是数组：处理RGBA/灰度图 → 转BGR
                img = img_input.copy()
                # RGBA(4通道) → BGR(3通道)
                if len(img.shape) == 3 and img.shape[2] == 4:
                    img = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
                # 灰度图(2通道) → BGR(3通道)
                elif len(img.shape) == 2:
                    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
            else:
                return f"识别失败：输入类型错误（仅支持路径/数组，当前是{type(img_input)}）"

            # 第二步：执行识别
            result = self.ocr.predict(img)

            # 第三步：兼容两种返回格式
            if not result or len(result) == 0:
                return "识别失败：无结果"

            # 格式1：路径输入 → 字典格式
            if isinstance(result[0], dict):
                result_text = result[0].get("rec_texts", ["识别失败"])[0]
            # 格式2：数组输入 → 列表格式
            elif isinstance(result[0], list):
                result_text = result[0][0][1][0] if len(result[0]) > 0 else "识别失败"
            else:
                result_text = "识别失败：返回格式异常"

            return result_text

        except Exception as e:
            print(f"识别出错（输入：{img_input}）：{str(e)}")
            return "识别失败"


# ===================== 测试/使用示例 =====================
if __name__ == '__main__':
    from src.settings import STATIC_PATH
    import os

    paddle_tool = UsePaddle()

    # 测试1：路径输入（原有逻辑，兼容）
    img_path1 = os.path.join(STATIC_PATH, 'OrdCode.png')
    print("识别结果1（路径）：", paddle_tool.reco(img_path1))

    # 测试2：数组输入（极速裁剪场景，新增兼容）
    try:
        # 模拟极速裁剪后的numpy数组
        img_array = cv2.imread(img_path1)
        cropped_array = img_array[10:100, 10:200]  # 裁剪一小块
        print("识别结果2（数组）：", paddle_tool.reco(cropped_array))
    except Exception as e:
        print("数组识别报错：", str(e))

    # 测试3：不存在的路径（异常处理）
    img_path3 = os.path.join(STATIC_PATH, '不存在的图片.png')
    print("识别结果3（异常）：", paddle_tool.reco(img_path3))
