#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import shutil
import time
from pathlib import Path

SRC_DIR = Path(__file__).parent.absolute()
PROJECT_ROOT = SRC_DIR.parent.absolute()
ENTRY_FILE = PROJECT_ROOT / "main.py"
SPEC_FILE = PROJECT_ROOT / "reco.spec"
DIST_DIR = PROJECT_ROOT / "dist"
DIST_EXE_DIR = DIST_DIR / "reco"

DEFAULT_ENCODING = 'gbk' if sys.platform == 'win32' else 'utf-8'


# 强制删除目录
def force_rm(path):
    try:
        subprocess.run(f'rd /s /q "{path}"', shell=True)
        time.sleep(0.5)
    except:
        pass


# 清理
def clean():
    print("🧹 清理旧文件...")
    force_rm(DIST_DIR)
    force_rm(PROJECT_ROOT / "build")


# 复制 Paddle 配置
def copy_config():
    try:
        import paddleocr
        src = Path(paddleocr.__file__).parent / "_pipelines"
        dst = DIST_EXE_DIR / "paddleocr" / "_pipelines"
        if src.exists():
            os.makedirs(dst.parent, exist_ok=True)
            shutil.copytree(src, dst, dirs_exist_ok=True)
    except:
        pass


# 打包
def build():
    os.chdir(PROJECT_ROOT)
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", str(SPEC_FILE), "--clean", "-y"],
        encoding=DEFAULT_ENCODING, errors="ignore"
    )
    return result.returncode == 0


# 主函数
def main():
    clean()
    print("🔍 检查环境...")

    if build():
        copy_config()
        print("\n" + "=" * 50)
        print("🎉 打包 **成功**！")
        print(f"📁 EXE 路径：{DIST_EXE_DIR}\\reco.exe")
        print("✅ 双击即可运行！")
        print("=" * 50)
    else:
        print("❌ 打包失败")

    input("\n按回车退出")


if __name__ == "__main__":
    os.chdir(SRC_DIR)
    main()