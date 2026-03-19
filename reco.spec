# reco.spec
block_cipher = None

a = Analysis(
    ['main.py'],  # 入口文件
    pathex=[],
    binaries=[],
    datas=[
        # 格式：(源路径, 目标路径)
        ('src/static', 'static'),          # 打包 static 目录
        ('src/html_server/dist', 'dist'),  # 打包前端 dist 目录
        ('src/models', 'models'),          # 打包 models 目录
    ],
    hiddenimports=[],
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
    [],
    exclude_binaries=True,
    name='reco',  # 生成的 exe 文件名
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # 控制台窗口（False 则为无窗口 GUI）
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='reco'  # 输出文件夹名
)