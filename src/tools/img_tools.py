"""
图片操作工具类
"""
import base64
import cv2
import os
import numpy as np

from src.settings import STATIC_PATH


def base64_to_png(base64_str, save_path):
    """
    将 base64 字符串转换为 PNG 图片并保存

    Args:
        base64_str (str): 包含 PNG 图片的 base64 编码字符串
        save_path (str): 图片保存路径，如 "output.png" 或 "./images/test.png"

    Returns:
        bool: 转换成功返回 True，失败返回 False
        img_data: 图片的二进制格式
    """
    try:
        # 1. 去除 base64 字符串中的前缀（如果有）
        if 'base64,' in base64_str:
            # 分割前缀和实际编码内容
            base64_data = base64_str.split('base64,')[1]
        else:
            base64_data = base64_str

        # 2. 解码 base64 数据为二进制
        img_data = base64.b64decode(base64_data)

        # 3. 写入文件保存为 PNG 图片
        save_image(img_data, save_path)

        print(f"图片已成功保存到: {save_path}")
        return True, img_data
    except IOError as e:
        print(f"文件写入错误: {e}")
        return False
    except Exception as e:
        print(f"转换失败: {e}")
        return False


def save_image(img_data, save_path):
    """
    保存图片
    Args:
        img_data: 二进制数据
        save_path: 保存路径
    """
    with open(save_path, 'wb') as f:
        f.write(img_data)


def delete_image_by_path(image_path):
    """
    通过图片路径删除图片
    Args:
        image_path: 删除路径
    """
    if os.path.exists(image_path):
        os.remove(image_path)
        return f"成功删除图片->{image_path}"
    else:
        raise ValueError("图片不存在")


def crop_image_by_crop(**kwargs):
    """
    使用OpenCV根据坐标和宽高裁剪图片并保存

    kwargs:
        - source_path: (str): 原始图片的路径（如 "./input.jpg"）
        - save_path: (str): 裁剪后图片的保存路径（如 "./cropped.png"）
        - x: (int): 裁剪区域的起始横坐标（左上角）
        - y: (int): 裁剪区域的起始纵坐标（左上角）
        - width: (int): 裁剪区域的宽度
        - height: (int): 裁剪区域的高度
        - scale: (float): 缩放比

    Returns:
        bool: 裁剪成功返回True，失败返回False
    """
    source_path = kwargs.get("source_path", os.path.join(STATIC_PATH, "source.png"))
    save_path = kwargs.get("save_path", os.path.join(STATIC_PATH, "cropped.png"))
    x = kwargs.get("x", 0)
    y = kwargs.get("y", 0)
    width = kwargs.get("width", 0)
    height = kwargs.get("height", 0)
    scale = kwargs.get("scale", 1.0)
    try:
        # 1. 读取图片
        # cv2.IMREAD_UNCHANGED 保留图片的透明度通道（如有）
        img = cv2.imread(source_path, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError(f"无法读取图片，请检查路径：{source_path}")

        # 2. 获取图片原始尺寸
        img_height, img_width = img.shape[:2]
        print(f"原始图片尺寸：宽={img_width}, 高={img_height}")

        # 3. 验证裁剪参数的合法性
        if width < 0:
            x = x + width
            width = abs(width)
        if height < 0:
            y = y + height
            height = abs(height)

        if x < 0 or y < 0 or width == 0 or height == 0:
            raise ValueError("坐标和宽高必须为正整数")

        # 计算裁剪区域的结束坐标
        x = int(round(x / scale))
        y = int(round(y / scale))
        width = int(round(width / scale))
        height = int(round(height / scale))
        end_x = x + width
        end_y = y + height

        if end_x > img_width or end_y > img_height:
            raise ValueError(
                f"裁剪区域超出图片边界！"
                f"图片最大坐标：x≤{img_width - 1}, y≤{img_height - 1}，"
                f"当前裁剪结束坐标：x={end_x}, y={end_y}"
            )

        # 4. 裁剪图片（核心操作：numpy数组切片）
        cropped_img = img[y:end_y, x:end_x]

        # 5. 保存裁剪后的图片
        # 检查保存目录是否存在，不存在则创建
        save_dir = os.path.dirname(save_path)
        if save_dir and not os.path.exists(save_dir):
            os.makedirs(save_dir)

        # 保存图片
        cv2.imwrite(save_path, cropped_img)
        print(f"图片裁剪成功！已保存至：{save_path}")
        print(f"裁剪后图片尺寸：宽={cropped_img.shape[1]}, 高={cropped_img.shape[0]}")
        return True

    except Exception as e:
        raise ValueError(f"裁剪失败：{str(e)}")


def crop_square_with_padding(image_path, x1, y1, width, height, save_path=None):
    """
    使用OpenCV裁切正方形区域，若图片范围不足则填充黑色背景
    最终输出的是边长为max(width, height)的标准正方形图片

    Args:
        image_path: 原始图片路径
        x1: 目标框左上角x坐标
        y1: 目标框左上角y坐标
        width: 目标框宽度
        height: 目标框高度
        save_path: 裁切后正方形图片的保存路径（None则不保存）

    Returns:
        numpy.ndarray: 填充后的正方形图片数组（BGR格式）
    """
    # 1. 读取原始图片
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"无法读取图片：{image_path}")
    img_h, img_w = img.shape[:2]
    img_channels = 3 if len(img.shape) == 3 else 1  # 处理灰度图/彩色图

    # 2. 计算目标框中心点和正方形边长
    center_x = x1 + width / 2  # 目标框中心点x
    center_y = y1 + height / 2  # 目标框中心点y
    square_side = max(width, height)  # 正方形边长
    half_side = square_side / 2  # 正方形半边长

    # 3. 计算正方形在原始图片上的坐标范围
    square_x1 = center_x - half_side
    square_y1 = center_y - half_side
    square_x2 = center_x + half_side
    square_y2 = center_y + half_side

    # 4. 计算需要填充的偏移量（处理超出图片边界的情况）
    # 画布中有效区域的起始坐标
    canvas_x1 = 0
    canvas_y1 = 0
    # 原始图片中需要截取的区域
    img_x1 = int(square_x1)
    img_y1 = int(square_y1)
    img_x2 = int(square_x2)
    img_y2 = int(square_y2)

    # 左边界超出：计算画布偏移，修正图片截取起始x
    if img_x1 < 0:
        canvas_x1 = -img_x1  # 画布中需要跳过的黑色区域宽度
        img_x1 = 0  # 图片截取起始x设为0
    # 上边界超出：计算画布偏移，修正图片截取起始y
    if img_y1 < 0:
        canvas_y1 = -img_y1  # 画布中需要跳过的黑色区域高度
        img_y1 = 0  # 图片截取起始y设为0
    # 右边界超出：修正图片截取结束x
    if img_x2 > img_w:
        img_x2 = img_w
    # 下边界超出：修正图片截取结束y
    if img_y2 > img_h:
        img_y2 = img_h

    # 5. 创建黑色背景的正方形画布（尺寸为square_side x square_side）
    square_size = int(square_side)
    canvas = np.zeros((square_size, square_size, img_channels), dtype=np.uint8)

    # 6. 计算画布中粘贴区域的结束坐标
    canvas_x2 = canvas_x1 + (img_x2 - img_x1)
    canvas_y2 = canvas_y1 + (img_y2 - img_y1)

    # 7. 将原始图片的有效区域粘贴到画布对应位置
    canvas[canvas_y1:canvas_y2, canvas_x1:canvas_x2] = img[img_y1:img_y2, img_x1:img_x2]

    # 8. 保存图片（如果指定路径）
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        cv2.imwrite(save_path, canvas)
        print(f"带黑色填充的正方形图片已保存至：{save_path}")

    return canvas


def image_to_base64(image_path, output_txt_path=None):
    """
    将图片转换为 Base64 编码
    :param image_path: 图片文件的路径（必填）
    :param output_txt_path: 可选，Base64 编码保存到的文本文件路径
    :return: 图片的 Base64 编码字符串
    """
    try:
        # 以二进制模式读取图片文件
        with open(image_path, 'rb') as image_file:
            # 读取图片内容并编码为 Base64
            base64_encoded = base64.b64encode(image_file.read()).decode('utf-8')

        # 如果指定了输出文件，将 Base64 编码保存到文本文件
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
