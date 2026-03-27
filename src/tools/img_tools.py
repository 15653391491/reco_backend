"""
图片操作工具类（极速版：新增内存裁剪接口，保留原有功能）
"""
import base64
import cv2
import os
import numpy as np
from src.settings import STATIC_PATH

# 全局图片缓存：避免重复读取解码（key=图片路径，value=解码后的numpy数组）
IMG_CACHE = {}


def base64_to_png(base64_str, save_path):
    """
    将 base64 字符串转换为 PNG 图片并保存
    Args:
        base64_str (str): 包含 PNG 图片的 base64 编码字符串
        save_path (str): 图片保存路径
    Returns:
        bool: 转换成功返回 True，失败返回 False
        img_data: 图片的二进制格式
    """
    try:
        if 'base64,' in base64_str:
            base64_data = base64_str.split('base64,')[1]
        else:
            base64_data = base64_str

        img_data = base64.b64decode(base64_data)
        save_image(img_data, save_path)
        print(f"图片已成功保存到: {save_path}")
        return True, img_data
    except IOError as e:
        print(f"文件写入错误: {e}")
        return False, None
    except Exception as e:
        print(f"转换失败: {e}")
        return False, None


def save_image(img_data, save_path):
    """保存图片二进制数据到文件"""
    with open(save_path, 'wb') as f:
        f.write(img_data)


def delete_image_by_path(image_path):
    """通过图片路径删除图片"""
    if type(image_path) == str:
        if os.path.exists(image_path):
            os.remove(image_path)
            # 删除缓存（如果有）
            if image_path in IMG_CACHE:
                del IMG_CACHE[image_path]
            return f"成功删除图片->{image_path}"
        else:
            return "图片不存在"
    else:
        return "图片不存在"


def _read_img_to_cache(image_path, flag=cv2.IMREAD_UNCHANGED):
    """
    读取图片并缓存（核心提速：只解码一次）
    :param image_path: 图片路径
    :param flag: 读取模式
    :return: 解码后的numpy数组
    """
    if image_path in IMG_CACHE:
        return IMG_CACHE[image_path].copy()  # 返回副本避免原数据被修改
    img = cv2.imread(image_path, flag)
    if img is None:
        raise ValueError(f"无法读取图片，请检查路径：{image_path}")
    IMG_CACHE[image_path] = img  # 缓存
    return img.copy()


def crop_image_by_crop(**kwargs):
    """
    【原有功能保留】使用OpenCV根据坐标和宽高裁剪图片并保存
    kwargs:
        - source_path: 原始图片路径
        - save_path: 裁剪后保存路径
        - x/y/width/height: 裁剪坐标&尺寸
        - scale: 缩放比
    Returns:
        bool: 裁剪成功返回True
    """
    source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
    save_path = kwargs.get("save_path", os.path.join(STATIC_PATH, "cropped.png"))
    x = kwargs.get("x", 0)
    y = kwargs.get("y", 0)
    width = kwargs.get("width", 0)
    height = kwargs.get("height", 0)
    scale = kwargs.get("scale", 1.0)
    try:
        # 读取图片（带缓存）
        img = _read_img_to_cache(source_path)

        # 获取原始尺寸
        img_height, img_width = img.shape[:2]
        print(f"原始图片尺寸：宽={img_width}, 高={img_height}")

        # 修正负坐标
        if width < 0:
            x = x + width
            width = abs(width)
        if height < 0:
            y = y + height
            height = abs(height)

        if x < 0 or y < 0 or width == 0 or height == 0:
            raise ValueError("坐标和宽高必须为正整数")

        # 缩放修正
        x = int(round(x / scale))
        y = int(round(y / scale))
        width = int(round(width / scale))
        height = int(round(height / scale))
        end_x = x + width
        end_y = y + height

        # 边界校验
        if end_x > img_width or end_y > img_height:
            raise ValueError(
                f"裁剪区域超出图片边界！"
                f"图片最大坐标：x≤{img_width - 1}, y≤{img_height - 1}，"
                f"当前裁剪结束坐标：x={end_x}, y={end_y}"
            )

        # 裁剪
        cropped_img = img[y:end_y, x:end_x]

        # 保存
        save_dir = os.path.dirname(save_path)
        if save_dir and not os.path.exists(save_dir):
            os.makedirs(save_dir)
        cv2.imwrite(save_path, cropped_img)
        print(f"图片裁剪成功！已保存至：{save_path}")
        print(f"裁剪后图片尺寸：宽={cropped_img.shape[1]}, 高={cropped_img.shape[0]}")
        return True

    except Exception as e:
        raise ValueError(f"裁剪失败：{str(e)}")


def crop_image_by_crop_memory(**kwargs):
    """
    【新增极速接口】裁剪图片（纯内存操作，不落地保存）
    kwargs:
        - source_path: 原始图片路径
        - x/y/width/height: 裁剪坐标&尺寸
        - scale: 缩放比
    Returns:
        numpy.ndarray: 裁剪后的图片数组（BGR格式）
    """
    source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
    x = kwargs.get("x", 0)
    y = kwargs.get("y", 0)
    width = kwargs.get("width", 0)
    height = kwargs.get("height", 0)
    scale = kwargs.get("scale", 1.0)
    try:
        # 读取图片（带缓存，只解码一次）
        img = _read_img_to_cache(source_path)
        img_height, img_width = img.shape[:2]

        # 修正负坐标
        if width < 0:
            x = x + width
            width = abs(width)
        if height < 0:
            y = y + height
            height = abs(height)

        if x < 0 or y < 0 or width == 0 or height == 0:
            raise ValueError("坐标和宽高必须为正整数")

        # 缩放修正
        x = int(round(x / scale))
        y = int(round(y / scale))
        width = int(round(width / scale))
        height = int(round(height / scale))
        end_x = x + width
        end_y = y + height

        # 边界校验
        if end_x > img_width or end_y > img_height:
            raise ValueError(
                f"裁剪区域超出图片边界！"
                f"图片最大坐标：x≤{img_width - 1}, y≤{img_height - 1}，"
                f"当前裁剪结束坐标：x={end_x}, y={end_y}"
            )

        # 纯内存裁剪（无IO，耗时<1ms）
        return img[y:end_y, x:end_x]

    except Exception as e:
        raise ValueError(f"内存裁剪失败：{str(e)}")


def crop_square_with_padding(image_path, x1, y1, width, height, save_path=None):
    """
    使用OpenCV裁切正方形区域，若图片范围不足则填充黑色背景
    新增：优先使用缓存读取图片，提速
    Returns:
        numpy.ndarray: 填充后的正方形图片数组
    """
    # 读取图片（带缓存）
    img = _read_img_to_cache(image_path)
    img_h, img_w = img.shape[:2]
    img_channels = 3 if len(img.shape) == 3 else 1

    # 计算目标框中心点和正方形边长
    center_x = x1 + width / 2
    center_y = y1 + height / 2
    square_side = max(width, height)
    half_side = square_side / 2

    # 计算正方形坐标范围
    square_x1 = center_x - half_side
    square_y1 = center_y - half_side
    square_x2 = center_x + half_side
    square_y2 = center_y + half_side

    # 计算填充偏移量
    canvas_x1 = 0
    canvas_y1 = 0
    img_x1 = int(square_x1)
    img_y1 = int(square_y1)
    img_x2 = int(square_x2)
    img_y2 = int(square_y2)

    if img_x1 < 0:
        canvas_x1 = -img_x1
        img_x1 = 0
    if img_y1 < 0:
        canvas_y1 = -img_y1
        img_y1 = 0
    if img_x2 > img_w:
        img_x2 = img_w
    if img_y2 > img_h:
        img_y2 = img_h

    # 创建黑色画布
    square_size = int(square_side)
    canvas = np.zeros((square_size, square_size, img_channels), dtype=np.uint8)

    # 粘贴有效区域
    canvas_x2 = canvas_x1 + (img_x2 - img_x1)
    canvas_y2 = canvas_y1 + (img_y2 - img_y1)
    canvas[canvas_y1:canvas_y2, canvas_x1:canvas_x2] = img[img_y1:img_y2, img_x1:img_x2]

    # 保存（可选）
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        cv2.imwrite(save_path, canvas)
        print(f"带黑色填充的正方形图片已保存至：{save_path}")

    return canvas


def image_to_base64(image_path, output_txt_path=None):
    """将图片转换为 Base64 编码"""
    try:
        with open(image_path, 'rb') as image_file:
            base64_encoded = base64.b64encode(image_file.read()).decode('utf-8')

        if output_txt_path:
            with open(output_txt_path, 'w', encoding='utf-8') as txt_file:
                txt_file.write(base64_encoded)
            print(f"Base64 编码已保存到：{output_txt_path}")

        print("图片转 Base64 成功！")
        return base64_encoded

    except FileNotFoundError:
        print(f"错误：找不到图片文件 {image_path}")
        return None
    except Exception as e:
        print(f"转换失败：{str(e)}")
        return None


def clear_img_cache():
    """清空图片缓存（内存不足时调用）"""
    global IMG_CACHE
    IMG_CACHE.clear()
    print("图片缓存已清空")


def base64_to_cv(base64_string):
    """
    适配WebSocket的Base64转CV图片函数
    解决：URL安全Base64、传输转义字符、补位缺失、前缀问题
    """
    try:
        # 1. 强制转字符串并清理所有空白字符（解决WebSocket传输的转义问题）
        base64_str = str(base64_string).strip().replace("\n", "").replace("\r", "").replace("\t", "").replace(" ", "")

        # 2. 移除前端Base64前缀（兼容各种格式）
        prefixes = ["data:image/jpeg;base64,", "data:image/png;base64,", "data:image/jpg;base64,",
                    "data:image/webp;base64,"]
        for prefix in prefixes:
            if base64_str.startswith(prefix):
                base64_str = base64_str[len(prefix):]
                break

        # 3. 处理URL安全的Base64（WebSocket常用，-/_替代+/_）
        base64_str = base64_str.replace("-", "+").replace("_", "/")

        # 4. 自动补全补位符=（核心解决长度非4倍数问题）
        pad_len = 4 - (len(base64_str) % 4)
        if pad_len != 4:
            base64_str += "=" * pad_len

        # 5. 解码并转换为OpenCV图片
        img_data = base64.b64decode(base64_str, validate=True)  # 开启验证，确保解码合法
        np_arr = np.frombuffer(img_data, np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

        if img is None:
            raise ValueError("解码后的二进制数据无法转换为有效图片（可能是Base64对应图片损坏）")

        return img

    except base64.binascii.Error as e:
        raise ValueError(f"Base64解码失败：非法的Base64格式 - {str(e)}")
    except ValueError as e:
        raise ValueError(f"图片转换失败：{str(e)}")
    except Exception as e:
        raise ValueError(f"未知错误：{str(e)}")
