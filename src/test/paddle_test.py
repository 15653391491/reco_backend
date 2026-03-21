import os
import warnings
from src.settings import STATIC_PATH, MODEL_PATH
import time

# 1. 核心配置：先设置模型存储路径（必须在导入OCR前！）
os.environ["PADDLE_PDX_CACHE_HOME"] = MODEL_PATH  # 模型下载到指定目录
os.environ['PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK'] = 'True'  # 跳过连接检查
os.environ['PYTHONWARNINGS'] = 'ignore'  # 关闭python警告
warnings.filterwarnings('ignore')  # 关闭所有警告

# 2. 导入并初始化OCR（去掉不存在的show_log参数）
from paddleocr import PaddleOCR

time_1 = time.time()
ocr = PaddleOCR(use_textline_orientation=True, lang='ch')
time_2 = time.time()
# 3. 静默识别图片（只输出最终结果）
img_path = os.path.join(STATIC_PATH, 'OrdCode.png')
result = ocr.predict(img_path)
time_3 = time.time()

print(f"创建对象用了 -> {time_2 - time_1}s")
print(f"识别图片用了 -> {time_3 - time_2}s")
# 4. 只打印核心识别结果（无任何多余内容）
print("识别结果：", result[0]['rec_texts'][0])
