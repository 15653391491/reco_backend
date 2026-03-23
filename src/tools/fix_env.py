#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows 10 专属 Python 环境修复脚本
适配 Python 3.12.12 + Conda + 清华镜像源
功能：自动配置镜像 → 卸载冲突依赖 → 安装兼容版本 → 验证结果
"""
import os
import subprocess
import sys


def run_cmd(cmd, desc="执行命令"):
    """执行系统命令并返回结果"""
    print(f"\n===== {desc} =====")
    print(f"执行命令：{cmd}")
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8"
        )
        print(f"成功：{result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"失败：{e.stderr}")
        return False


def main():
    # ========== 第一步：检查是否为管理员权限（Win10 必需） ==========
    try:
        is_admin = os.getuid() == 0
    except AttributeError:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin() != 0

    if not is_admin:
        print("⚠️  请以【管理员身份】运行此脚本！")
        print("操作：右键点击 cmd → 以管理员身份运行 → 执行 python fix_env.py")
        input("\n按回车退出...")
        sys.exit(1)

    # ========== 第二步：配置国内镜像源（清华） ==========
    print("===== 配置 Conda/Pip 国内镜像源（清华） =====")
    # 配置 Conda 镜像
    conda_cmds = [
        'conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main/',
        'conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r/',
        'conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/msys2/',
        'conda config --add channels https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud/conda-forge/',
        'conda config --set show_channel_urls yes'
    ]
    for cmd in conda_cmds:
        run_cmd(cmd, f"配置 Conda 镜像：{cmd[:30]}...")

    # 配置 Pip 镜像
    run_cmd('pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple', "配置 Pip 镜像")
    run_cmd('pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn', "信任 Pip 镜像源")

    # ========== 第三步：激活 reco 环境并卸载冲突依赖 ==========
    print("\n===== 卸载冲突/损坏依赖 =====")
    # 激活环境 + 卸载 Conda 版 numpy
    run_cmd('conda activate reco && conda uninstall numpy -y --quiet', "卸载 Conda 版 numpy")
    # 卸载 Pip 版冲突依赖
    pip_uninstall = 'conda activate reco && pip uninstall numpy opencv-python-headless setuptools pyinstaller pefile -y --quiet'
    run_cmd(pip_uninstall, "卸载 Pip 冲突依赖")

    # ========== 第四步：安装 Win10 + Python 3.12 兼容版本 ==========
    print("\n===== 安装兼容依赖 =====")
    # Conda 安装核心包（Win10 编译版，更稳定）
    run_cmd('conda activate reco && conda install numpy==1.26.4 -c conda-forge -y --quiet', "安装 numpy 1.26.4")
    run_cmd('conda activate reco && conda install libopencv==4.9.0 -c conda-forge -y --quiet', "安装 OpenCV 基础依赖")

    # Pip 安装适配版本（Win10 专属）
    pip_installs = [
        'conda activate reco && pip install opencv-python==4.9.0.80 --quiet',
        'conda activate reco && pip install pyinstaller==6.10.0 pefile==2023.2.7 --quiet',
        'conda activate reco && pip install setuptools==70.0.0 pywin32 wheel --force-reinstall --quiet'
    ]
    for cmd in pip_installs:
        run_cmd(cmd, f"安装 Pip 包：{cmd[20:50]}...")

    # ========== 第五步：验证安装结果 ==========
    print("\n===== 验证依赖版本（关键） =====")
    # 验证 Conda 包
    run_cmd('conda activate reco && conda list | findstr /i "numpy python"', "Conda 包版本")
    # 验证 Pip 包
    run_cmd('conda activate reco && pip list | findstr /i "opencv-python pyinstaller setuptools pefile"', "Pip 包版本")

    # ========== 完成提示 ==========
    print("\n" + "=" * 50)
    print("🎉 Win10 环境修复完成！")
    print("下一步操作：")
    print("1. 运行：python D:\\work_space\\reco_backend\\main.py")
    print("2. 打包：python D:\\work_space\\reco_backend\\src\\package.py")
    print("=" * 50)
    input("\n按回车退出...")


if __name__ == "__main__":
    main()