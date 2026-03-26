#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import subprocess
import shutil
import time
from pathlib import Path

from src.settings import PROJECT_PATH, BASE_PATH
from src.tools import clean

SRC_DIR = BASE_PATH
PROJECT_ROOT = PROJECT_PATH
ENTRY_FILE = os.path.join(PROJECT_PATH, "main.py")
SPEC_FILE = os.path.join(PROJECT_PATH, "reco.spec")
DIST_DIR = os.path.join(PROJECT_PATH, "dist")
DIST_EXE_DIR = os.path.join(DIST_DIR, "reco")

DEFAULT_ENCODING = 'utf-8'
# 清理
def clean_old_file():
    """
    清理旧文件
    """
    print("🧹 清理旧文件...")
    build_path = os.path.join(PROJECT_PATH, "build")
    clean(DIST_DIR)
    clean(build_path)


def build():
    """
    打包
    """
    os.chdir(PROJECT_ROOT)
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", str(SPEC_FILE), "--clean", "-y"],
        encoding=DEFAULT_ENCODING, errors="ignore"
    )
    return result.returncode == 0


# 主函数
def main():
    clean_old_file()
    print("🔍 检查环境...")

    if build():
        print("\n" + "=" * 50)
        print("🎉 打包 **成功**！")
        print(f"📁 EXE 路径：{DIST_EXE_DIR}\\reco.exe")
        print("✅ 双击即可运行！")
        print("=" * 50)
    else:
        print("❌ 打包失败")

    input("\n按回车退出")


if __name__ == "__main__":
    main()
