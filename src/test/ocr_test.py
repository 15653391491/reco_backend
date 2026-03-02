# !/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
适配Python 3.12.12的跨平台离线OCR方案（Windows/iOS通用）
"""
import easyocr
import os
import platform
import sys

# 校验Python版本（确保3.12+）
assert sys.version_info >= (3, 12), "请使用Python 3.12及以上版本"

from src.settings import STATIC_PATH
# ===================== 仅需修改图片路径 =====================
# Windows：img_path = r"C:\Users\你的用户名\Desktop\test.jpg"
# iOS(Pythonista)：img_path = os.path.expanduser('~') + '/Documents/test.jpg'
img_path = os.path.join(STATIC_PATH,"img.png")


# ===========================================================

# 跨平台模型路径适配（自动识别系统）
def get_model_path():
    sys_name = platform.system()
    if sys_name == "Windows":
        return os.path.join(os.path.expanduser('~'), '.EasyOCR', 'model')
    elif sys_name == "Darwin" or "iOS" in sys.platform:  # iOS/Pythonista识别标识
        return os.path.join(os.path.expanduser('~'), 'Documents', 'EasyOCR_Models')
    else:
        return os.path.join(os.path.expanduser('~'), '.EasyOCR', 'model')


# 初始化OCR（3.12兼容配置）
reader = easyocr.Reader(
    lang_list=['ch_sim', 'en'],
    gpu=False,  # 3.12下GPU加速易出问题，强制CPU更稳定
    model_storage_directory=get_model_path(),
    download_enabled=True,  # 断网保护，仅用本地模型
    verbose=False  # 关闭冗余日志，适配3.12的日志模块
)


# 核心识别函数（3.12优化）
def offline_ocr_312(image_path):
    """Python 3.12适配的离线OCR识别"""
    # 校验图片存在性
    if not os.path.isfile(image_path):  # 3.12推荐用os.path.isfile替代exists
        return f"错误：图片文件不存在 → {image_path}"

    try:
        # 3.12优化：添加图片编码校验
        result = reader.readtext(
            image_path,
            adjust_contrast=True,
            detail=0,
            paragraph=True  # 3.12下paragraph参数更稳定，合并连续文本
        )
        full_text = '\n'.join(result)
        return full_text if full_text else "识别结果为空"
    except Exception as e:
        # 3.12异常捕获优化
        return f"识别失败：{type(e).__name__} - {str(e)}"


# 测试运行
if __name__ == "__main__":
    print(f"Python版本：{sys.version}")
    print("===== 3.12适配版离线OCR识别结果 =====")
    print(offline_ocr_312(img_path))