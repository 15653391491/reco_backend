#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Python项目打包成EXE的自动化脚本
适配：main.py在根目录、调用根目录reco.spec、打包src下的静态资源+OCR模型
放置路径：src/pack_exe.py
"""
import os
import sys
import subprocess
import shutil
from pathlib import Path

# ===================== 核心配置（无需手动修改，自动适配） =====================
# 脚本所在目录（src/）
SRC_DIR = Path(__file__).parent.absolute()
# 项目根目录（src的上级目录，即main.py和reco.spec所在目录）
PROJECT_ROOT = SRC_DIR.parent.absolute()
# 入口文件路径（根目录下的main.py）
ENTRY_FILE = PROJECT_ROOT / "main.py"
# spec文件路径（根目录下的reco.spec）
SPEC_FILE = PROJECT_ROOT / "reco.spec"
# 打包输出目录（根目录/dist/）
DIST_DIR = PROJECT_ROOT / "dist"
# 新增：OCR模型目录（对应你的official_models）
MODEL_DIR = PROJECT_ROOT / "src" / "models" / "official_models"

# 适配Windows编码：优先使用GBK，兼容中文
DEFAULT_ENCODING = 'gbk' if sys.platform == 'win32' else 'utf-8'


# ===================== 新增：PaddleOCR配置兜底复制 =====================
def copy_paddle_configs():
    """打包完成后，手动补全PaddleOCR/paddlex配置文件（解决pipeline找不到问题）"""
    exe_dist_dir = DIST_DIR / "reco"
    if not exe_dist_dir.exists():
        print("⚠️  EXE输出目录不存在，跳过Paddle配置复制")
        return

    # 1. 复制PaddleOCR _pipelines配置
    try:
        import paddleocr
        paddleocr_path = Path(paddleocr.__file__).parent
        src_pipelines = paddleocr_path / "_pipelines"
        dst_pipelines = exe_dist_dir / "paddleocr/_pipelines"

        if src_pipelines.exists():
            # 确保目标目录存在
            os.makedirs(dst_pipelines.parent, exist_ok=True)
            # 复制配置文件（覆盖已存在的）
            shutil.copytree(src_pipelines, dst_pipelines, dirs_exist_ok=True)
            print(f"✅ 兜底复制：PaddleOCR配置 → {dst_pipelines}")
        else:
            print(f"⚠️  未找到PaddleOCR配置目录：{src_pipelines}")
    except ImportError:
        print("⚠️  未安装paddleocr，跳过配置复制")
    except Exception as e:
        print(f"⚠️  复制PaddleOCR配置失败：{str(e)}")

    # 2. 复制paddlex inference/pipelines配置
    try:
        import paddlex
        paddlex_path = Path(paddlex.__file__).parent
        src_paddlex = paddlex_path / "inference/pipelines"
        dst_paddlex = exe_dist_dir / "paddlex/inference/pipelines"

        if src_paddlex.exists():
            os.makedirs(dst_paddlex.parent, exist_ok=True)
            shutil.copytree(src_paddlex, dst_paddlex, dirs_exist_ok=True)
            print(f"✅ 兜底复制：Paddlex配置 → {dst_paddlex}")
        else:
            print(f"⚠️  未找到Paddlex配置目录：{src_paddlex}")
    except ImportError:
        print("⚠️  未安装paddlex，跳过配置复制")
    except Exception as e:
        print(f"⚠️  复制Paddlex配置失败：{str(e)}")


# ===================== 原有函数优化（新增模型检查） =====================
def check_environment():
    """检查打包环境和依赖（新增模型目录检查）"""
    print("=" * 50)
    print("🔍 开始检查打包环境")
    print("=" * 50)

    # 1. 检查PyInstaller是否安装
    try:
        import PyInstaller
        print("✅ PyInstaller 已安装")
    except ImportError:
        print("❌ PyInstaller 未安装，正在自动安装...")
        try:
            # 安装时指定编码，避免中文日志报错
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "pyinstaller"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                encoding=DEFAULT_ENCODING,
                errors='ignore'
            )
            print("✅ PyInstaller 安装完成")
        except Exception as e:
            print(f"❌ PyInstaller 安装失败：{e}")
            return False

    # 2. 检查入口文件（main.py）是否存在
    if not ENTRY_FILE.exists():
        print(f"❌ 根目录下未找到 main.py → {ENTRY_FILE}")
        return False
    print(f"✅ 找到入口文件：{ENTRY_FILE}")

    # 3. 检查spec文件是否存在
    if not SPEC_FILE.exists():
        print(f"❌ 根目录下未找到 reco.spec → {SPEC_FILE}")
        return False
    print(f"✅ 找到 spec 文件：{SPEC_FILE}")

    # 4. 检查关键资源目录（仅提示，不阻断打包）
    check_dirs = [
        SRC_DIR / "static",  # src/static
        SRC_DIR / "html_server" / "dist",  # src/html_server/dist
        SRC_DIR / "models",  # src/models
        MODEL_DIR,  # 新增：检查OCR模型目录
    ]
    for dir_path in check_dirs:
        if dir_path.exists():
            print(f"✅ 资源目录存在：{dir_path}")
        else:
            print(f"⚠️  资源目录不存在（打包后程序可能运行异常）：{dir_path}")

    print("=" * 50)
    print("✅ 环境检查通过")
    print("=" * 50 + "\n")
    return True


def run_pack():
    """执行打包命令（调用根目录的reco.spec，新增配置兜底复制）"""
    print("🚀 开始打包EXE文件...")
    try:
        # 切换到项目根目录执行打包（避免路径错乱）
        os.chdir(PROJECT_ROOT)

        # 调用PyInstaller执行spec文件打包
        # 关键修改：改用DEFAULT_ENCODING（GBK），并忽略无法解码的字符
        result = subprocess.run(
            [sys.executable, "-m", "PyInstaller", str(SPEC_FILE), "--clean"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding=DEFAULT_ENCODING,  # 替换utf-8为gbk（Windows）
            errors='ignore'  # 忽略无法解码的字符，避免中断
        )

        # 输出打包日志（便于排查问题）
        if result.stdout:
            print("📝 打包日志：")
            print(result.stdout)

        # 输出错误日志（如有）
        if result.stderr:
            print("❌ 打包错误日志：")
            print(result.stderr)

        # 检查打包是否成功
        if result.returncode == 0:
            print("\n🎉 打包成功！")
            # 新增：自动补全PaddleOCR配置
            copy_paddle_configs()
            # 查找生成的EXE文件
            exe_files = list(DIST_DIR.glob("**/*.exe"))
            if exe_files:
                exe_path = exe_files[0]
                print(f"📁 EXE文件路径：{exe_path}")
                print(f"💡 运行提示：直接双击 {exe_path.name} 即可启动程序")
            return True
        else:
            print(f"❌ 打包失败！错误码：{result.returncode}")
            return False
    except Exception as e:
        print(f"❌ 打包过程异常：{str(e)}")
        return False


def clean_temp_files():
    """清理打包产生的临时文件（可选）"""
    print("\n🧹 清理临时文件...")
    # 需要清理的目录/文件
    clean_targets = [
        PROJECT_ROOT / "build",  # 编译临时目录
        PROJECT_ROOT / "__pycache__",  # 根目录缓存
        SRC_DIR / "__pycache__"  # src目录缓存
    ]

    for target in clean_targets:
        if target.is_dir():
            try:
                shutil.rmtree(target)
                print(f"✅ 删除临时目录：{target}")
            except Exception as e:
                print(f"⚠️  清理目录失败：{target} → {e}")
        elif target.is_file():
            try:
                target.unlink()
                print(f"✅ 删除临时文件：{target}")
            except Exception as e:
                print(f"⚠️  清理文件失败：{target} → {e}")
    print("✅ 临时文件清理完成")


def main():
    """主执行函数"""
    # 1. 环境检查
    if not check_environment():
        input("\n按回车键退出...")
        return

    # 2. 执行打包
    pack_success = run_pack()

    # 3. 清理临时文件（如需保留build目录，注释掉下面这行即可）
    if pack_success:
        clean_temp_files()

    input("\n打包流程结束，按回车键退出...")


if __name__ == "__main__":
    # 确保脚本在任意目录下执行都能找到正确路径
    os.chdir(SRC_DIR)
    main()
