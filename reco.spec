block_cipher = None

import os
import sys
import shutil

# ========== 核心配置（根据你的实际路径调整） ==========
# 1. 项目根目录（硬编码，避免 __file__ 问题）
PROJECT_ROOT = "D:\\work_space\\reco_backend\\"
# 2. 你的OCR模型目录（对应截图中的 official_models）
MODEL_DIR = os.path.join(PROJECT_ROOT, "src","models","official_models")

# ========== 找到 PaddleOCR 安装目录 ==========
try:
    import paddleocr
    PADDLEOCR_PATH = os.path.dirname(paddleocr.__file__)
except ImportError:
    PADDLEOCR_PATH = ""

# ========== 收集 PaddleOCR 核心配置文件 ==========
paddleocr_datas = []
# 1. OCR流水线配置目录（必须包含）
pipelines_path = os.path.join(PADDLEOCR_PATH, "_pipelines")
if os.path.exists(pipelines_path):
    paddleocr_datas.append((pipelines_path, "paddleocr/_pipelines"))
# 2. PaddleOCR核心代码目录
ppocr_path = os.path.join(PADDLEOCR_PATH, "ppocr")
if os.path.exists(ppocr_path):
    paddleocr_datas.append((ppocr_path, "paddleocr/ppocr"))
# 3. 兜底：手动复制paddlex配置（解决路径映射问题）
try:
    import paddlex
    paddlex_path = os.path.dirname(paddlex.__file__)
    paddlex_pipelines = os.path.join(paddlex_path, "inference/pipelines")
    if os.path.exists(paddlex_pipelines):
        paddleocr_datas.append((paddlex_pipelines, "paddlex/inference/pipelines"))
except ImportError:
    pass

# ========== 主打包配置 ==========
a = Analysis(
    ['main.py'],
    pathex=[PROJECT_ROOT],
    binaries=[],
    datas=[
        # 原有项目资源
        ('src/static', 'static'),
        ('src/html_server/dist', 'html_server/dist'),
        ('src/models', 'models'),
        # 新增：打包你的OCR模型文件（关键！）
        (MODEL_DIR, "official_models"),  # 模型文件 → dist/reco/official_models
        # PaddleOCR核心配置（解决pipeline找不到）
        *paddleocr_datas,
    ],
    hiddenimports=[
        # 强制声明所有相关依赖
        'paddleocr',
        'paddleocr._pipelines',
        'paddlex',
        'paddlex.inference',
        'cv2',
        'numpy',
        'PIL',
        'shutil',
        'json'
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,        # 包含CV2等二进制依赖
    a.zipfiles,        # 包含压缩文件
    a.datas,           # 包含所有资源文件
    exclude_binaries=False,  # 不排除二进制文件（关键修复）
    name='reco',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,      # 保留控制台，方便看日志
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

# ========== 打包后自动复制兜底配置（核心！绕开PyInstaller路径坑） ==========
def copy_paddle_configs():
    """打包完成后，手动将配置复制到EXE同级目录（100%解决pipeline找不到）"""
    # EXE输出目录
    exe_dist_dir = os.path.join(PROJECT_ROOT, "dist/reco")
    if not os.path.exists(exe_dist_dir):
        return

    # 1. 复制PaddleOCR _pipelines到EXE目录
    src_pipelines = os.path.join(PADDLEOCR_PATH, "_pipelines")
    dst_pipelines = os.path.join(exe_dist_dir, "paddleocr/_pipelines")
    if os.path.exists(src_pipelines) and not os.path.exists(dst_pipelines):
        os.makedirs(dst_pipelines, exist_ok=True)
        shutil.copytree(src_pipelines, dst_pipelines, dirs_exist_ok=True)
        print(f"✅ 兜底复制：PaddleOCR配置 → {dst_pipelines}")

    # 2. 复制paddlex pipelines到EXE目录
    try:
        import paddlex
        paddlex_path = os.path.dirname(paddlex.__file__)
        src_paddlex = os.path.join(paddlex_path, "inference/pipelines")
        dst_paddlex = os.path.join(exe_dist_dir, "paddlex/inference/pipelines")
        if os.path.exists(src_paddlex) and not os.path.exists(dst_paddlex):
            os.makedirs(dst_paddlex, exist_ok=True)
            shutil.copytree(src_paddlex, dst_paddlex, dirs_exist_ok=True)
            print(f"✅ 兜底复制：Paddlex配置 → {dst_paddlex}")
    except:
        pass

# 执行兜底复制
copy_paddle_configs()