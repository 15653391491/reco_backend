"""
百度飞桨 OCR 识别（实例缓存版）
"""
import os
import warnings
from src.settings import MODEL_PATH

# ===================== 全局初始化（只执行一次）=====================
# 1. 配置环境变量（程序启动时只执行一次）
os.environ["PADDLE_PDX_CACHE_HOME"] = MODEL_PATH  # 模型下载到指定目录
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'  # 跳过连接检查
os.environ['PYTHONWARNINGS'] = 'ignore'  # 关闭python警告
warnings.filterwarnings('ignore')  # 关闭所有警告

# 2. 提前导入并创建 OCR 实例（缓存到全局，避免重复初始化）
from paddleocr import PaddleOCR
# 全局 OCR 实例（程序启动时创建一次，后续所有识别都复用）
GLOBAL_OCR_INSTANCE = PaddleOCR(use_textline_orientation=True, lang='ch')


class UsePaddle:
    def __init__(self):
        # 初始化时直接复用全局实例，不重复创建
        self.ocr = GLOBAL_OCR_INSTANCE

    def reco(self, img_path):
        """
        图片文字识别（复用已加载的模型，速度快）
        :param img_path: 图片路径
        :return: 识别文本 / 识别失败
        """
        try:
            # 只执行推理，不重新加载模型
            result = self.ocr.predict(img_path)
            if result and len(result) > 0:
                # 兼容空列表/无rec_texts的情况
                result_text = result[0].get("rec_texts", ["识别失败"])[0]
            else:
                result_text = "识别失败"
            return result_text
        except Exception as e:
            # 增加异常捕获，避免单张图片识别失败导致整个程序崩溃
            print(f"识别出错（图片：{img_path}）：{str(e)}")
            return "识别失败"


# ===================== 测试/使用示例 =====================
if __name__ == '__main__':
    from src.settings import STATIC_PATH
    import os

    # 1. 创建工具类实例（复用全局OCR）
    paddle_tool = UsePaddle()

    # 2. 第一次识别（模型已加载，直接推理）
    img_path1 = os.path.join(STATIC_PATH, 'OrdCode.png')
    print("识别结果1：", paddle_tool.reco(img_path1))

    # 3. 第二次识别（复用同一个模型实例，速度极快）
    img_path2 = os.path.join(STATIC_PATH, 'test2.png')
    print("识别结果2：", paddle_tool.reco(img_path2))