# -*- mode: python ; coding: utf-8 -*-
import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_all, collect_submodules

CONDA_ENV = r'D:\soft\miniconda\envs\reco'
block_cipher = None

def collect_paddle_deps():
    dep_list = [
        'paddle', 'paddleocr',
        'cv2', 'numpy', 'scipy', 'imgaug', 'imageio',
        'pyclipper', 'shapely', 'imghdr',
        'ultralytics', 'cpuinfo',
        'skimage', 'scikit-image'
    ]
    datas = []
    binaries = []
    hiddenimports = []
    for dep in dep_list:
        try:
            d, b, h = collect_all(dep)
            datas += d
            binaries += b
            hiddenimports += h
        except:
            pass
    return datas, binaries, hiddenimports

paddle_datas, paddle_binaries, paddle_hiddenimports = collect_paddle_deps()

# 强制收集 skimage 所有子模块（关键修复）
skimage_subs = collect_submodules('skimage')
skimage_morph_subs = collect_submodules('skimage.morphology')

# 复制必要 DLL
dll_dirs = [
    os.path.join(CONDA_ENV, 'Library', 'bin'),
    os.path.join(CONDA_ENV, 'Lib\site-packages\scipy\.libs'),
    os.path.join(CONDA_ENV, 'Lib\site-packages\paddle\libs'),
    os.path.join(CONDA_ENV, 'Lib\site-packages\cv2\libs')
]
dll_dict = {}
for d in dll_dirs:
    if os.path.exists(d):
        for f in os.listdir(d):
            if f.endswith('.dll') and f not in dll_dict:
                dll_dict[f] = os.path.join(d, f)
for f, p in dll_dict.items():
    paddle_binaries.append((p, '.'))

cython_data = collect_data_files('Cython', subdir='Utility')

# ===================== 主配置 =====================
a = Analysis(
    ['main.py'],
    pathex=[sys.path[0], 'D:\\work_space\\reco_backend'],
    binaries=paddle_binaries,
    datas=[
        ('src/static', 'src/static'),
        ('src/models', 'src/models'),
        ('src/html_server', 'src/html_server'),
    ] + paddle_datas + cython_data,

    hiddenimports=[
        # 基础
        'paddle', 'paddleocr',
        'pyclipper', 'imghdr',
        'cpuinfo', 'py_cpuinfo',
        'ultralytics',

        # skimage 完整强制打包
        'skimage',
        'skimage.morphology',
        'skimage.morphology._misc_cy',
        'skimage.morphology._skeletonize',
        'skimage.morphology.binary',
        'skimage.morphology.misc',
    ] + skimage_subs + skimage_morph_subs + paddle_hiddenimports,

    excludes=[
        'apted', 'dask', 'cupy', 'pybind11_builtins',
        'scipy._lib.array_api_compat.dask',
        'scipy._lib.array_api_compat.cupy',
    ],
    cipher=block_cipher,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)


exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='reco',
    console=True,
)

coll = COLLECT(
    exe, a.binaries, a.zipfiles, a.datas, name='main'
)