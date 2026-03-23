#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
正确修复 pefile 缩进问题的脚本
"""
import os
import sys
import shutil
from pathlib import Path


def fix_pefile():
    try:
        import pefile
        pefile_path = Path(pefile.__file__)
        print(f"🔍 找到 pefile 文件：{pefile_path}")

        # 备份原文件
        bak_path = pefile_path.with_suffix('.py.bak')
        if not bak_path.exists():
            shutil.copy2(pefile_path, bak_path)
            print(f"✅ 已备份原文件到：{bak_path}")

        # 读取文件（按行读取，精准匹配）
        with open(pefile_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 查找并修复目标行（逐行匹配，保留原缩进）
        fixed = False
        for i, line in enumerate(lines):
            # 匹配核心代码行（忽略前后空格）
            stripped_line = line.strip()
            if stripped_line == "return copymod.copy(cached_func(*args, **kwargs))":
                # 获取原行的缩进
                indent = line[:len(line) - len(line.lstrip())]
                # 替换为正确缩进的代码
                lines[i] = f"{indent}import copy\n{indent}return copy.copy(cached_func(*args, **kwargs))\n"
                fixed = True
                break

        if fixed:
            # 写入修复后的内容
            with open(pefile_path, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            print("🎉 pefile 修复完成（缩进匹配）！")

            # 验证
            import importlib
            importlib.reload(pefile)
            print("✅ 修复验证通过！")
        else:
            print("ℹ️ pefile 已修复或无需修复")

    except ImportError:
        print("❌ 未安装 pefile，执行：pip install pefile==2023.2.7")
        sys.exit(1)
    except PermissionError:
        print("❌ 请以【管理员身份】运行此脚本！")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 修复失败：{str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    if sys.platform == "win32":
        os.system("chcp 65001 > nul")

    print("=" * 50)
    print("🚀 精准修复 pefile copy.copy 报错")
    print("=" * 50)
    fix_pefile()
    input("\n修复完成，按回车退出...")