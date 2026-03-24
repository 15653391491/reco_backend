block_cipher = None

import os
import shutil
import sys

PROJECT_ROOT = "D:\\work_space\\reco_backend"

SRC_DIR = os.path.join(PROJECT_ROOT, "src")
STATIC_DIR = os.path.join(SRC_DIR, "static")
HTML_SERVER_DIR = os.path.join(SRC_DIR, "html_server", "dist")
MODELS_DIR = os.path.join(SRC_DIR, "models")

# 自动获取 Python DLL 路径
PYTHON_DLL = os.path.join(sys.base_prefix, "python310.dll")

# PaddleOCR 配置
try:
    import paddleocr
    PADDLEOCR_ROOT = os.path.dirname(paddleocr.__file__)
except ImportError:
    PADDLEOCR_ROOT = ""

PADDLEOCR_DATAS = []
if PADDLEOCR_ROOT:
    src_pipelines = os.path.join(PADDLEOCR_ROOT, "_pipelines")
    if os.path.exists(src_pipelines):
        PADDLEOCR_DATAS.append((src_pipelines, "paddleocr/_pipelines"))

a = Analysis(
    ['main.py'],
    pathex=[PROJECT_ROOT, SRC_DIR],
    binaries=[
        (PYTHON_DLL, "."),  # 自动打包 python310.dll
    ],
    datas=[
        (STATIC_DIR, "static"),
        (HTML_SERVER_DIR, "html_server/dist"),
        (MODELS_DIR, "models"),
        *PADDLEOCR_DATAS,
    ],
    hiddenimports=[
        'paddleocr',
        'cv2',
        'numpy',
        'PIL',
        'ultralytics',
        'torch',
        'torchvision',
        'webview'
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=False,
    name='reco',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='reco'
)

# 自动复制配置
def post_copy():
    dist_dir = os.path.join(PROJECT_ROOT, "dist", "reco")
    if not os.path.exists(dist_dir):
        return

    if PADDLEOCR_ROOT:
        src = os.path.join(PADDLEOCR_ROOT, "_pipelines")
        dst = os.path.join(dist_dir, "paddleocr", "_pipelines")
        if os.path.exists(src) and not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copytree(src, dst, dirs_exist_ok=True)

post_copy()