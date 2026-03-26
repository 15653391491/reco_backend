import os
import shutil
import time


def generate_img_name(prefix="detect_", suffix=".jpg"):
    """
    生成永不重复的图片文件名（核心推荐方法）
    :param prefix: 文件名前缀，比如detect_/img_/yolo_
    :param suffix: 文件后缀，默认jpg，可改.png/.jpeg
    :return: 拼接后的完整文件名，如 detect_1735629001234.jpg
    """
    # 核心：获取13位毫秒级整数时间戳（int类型，无小数点，最适合做文件名）
    millisecond_ts = int(time.time() * 1000)
    # 拼接文件名：前缀 + 毫秒时间戳 + 后缀
    img_name = f"{prefix}{millisecond_ts}{suffix}"
    return img_name


def clean(path):
    """
    清理训练数据
    """
    if not os.path.exists(path):
        print(f"目录{path}不存在")
    else:
        shutil.rmtree(path, ignore_errors=True)
        print(f"目录: {path} 清理完成")


def move_file(source_path, target_path):
    """
    移动文件
    """
    # 1. 检查源文件是否存在
    if not os.path.isfile(source_path):
        raise ValueError("源文件不存在")
    # 2. 检查目标目录是否存在如果不存在则创建
    target_dir = os.path.dirname(target_path)
    if not os.path.exists(target_dir):
        os.makedirs(target_dir, exist_ok=True)
        print(f"已创建目标目录{target_dir}")
    # 3. 复制文件
    shutil.copy2(source_path, target_path)
    print(f"复制成功: {source_path}-->{target_path}")
    # 4.验证复制是否成功，成功后删除源文件
    if os.path.getsize(target_path) == os.path.getsize(source_path):
        os.remove(source_path)
    else:
        raise ValueError("复制错误")


def walk_img(path):
    """
    遍历目录下的所有图片
    """
    result_list = []
    for root, dirs, files in os.walk(path):
        for file_name in files:
            if file_name.lower().endswith((".jpg", ".png", ".jpeg")):
                full_path = os.path.join(root, file_name)
                result_list.append(full_path)
    return result_list


def walk_pt(path):
    """
    遍历目录下的所有模型
    """
    result_list = []
    for root, dirs, files in os.walk(path):
        for file_name in files:
            if file_name.lower().endswith((".pt", ".onnx", ".pth")):
                full_path = os.path.join(root, file_name)
                result_list.append(full_path)
    return result_list
