import base64
import cv2
import os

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
        return (True, img_data)

    except base64.binascii.Error as e:
        print(f"Base64 解码错误: {e}")
        return False
    except IOError as e:
        print(f"文件写入错误: {e}")
        return False
    except Exception as e:
        print(f"转换失败: {e}")
        return False


def save_image(img_data, save_path):
    """
    保存图片
    :param img_data: 二进制数据
    :param save_path: 保存路径
    :return:
    """
    with open(save_path, 'wb') as f:
        f.write(img_data)


def crop_image_by_crop(**kwargs):
    """
    使用OpenCV根据坐标和宽高裁剪图片并保存

    kwargs:
        source_path (str): 原始图片的路径（如 "./input.jpg"）
        save_path (str): 裁剪后图片的保存路径（如 "./cropped.png"）
        x (int): 裁剪区域的起始横坐标（左上角）
        y (int): 裁剪区域的起始纵坐标（左上角）
        width (int): 裁剪区域的宽度
        height (int): 裁剪区域的高度
        scale (float): 缩放比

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
        if x < 0 or y < 0 or width <= 0 or height <= 0:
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
        print(f"裁剪失败：{str(e)}")
        return False


def delete_image_by_path(image_path):
    """
    通过图片路径删除图片
    :param image_path:
    :return:
    """
    if os.path.exists(image_path):
        os.remove(image_path)
        return f"成功删除图片->{image_path}"
    else:
        raise ValueError("图片不存在")
