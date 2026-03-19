block_cipher = None

a = Analysis(
    ['main.py'],  # 入口文件（根目录下的main.py）
    pathex=[],
    binaries=[],
    datas=[
        # 格式：(源路径, 目标路径)
        # 核心修改：目标路径增加 src/ 前缀，使资源最终放在 _internal/src/ 下
        ('src/static', 'src/static'),          # 打包 static → _internal/src/static
        ('src/html_server/dist', 'src/html_server/dist'),  # 打包 dist → _internal/src/dist
        ('src/models', 'src/models'),          # 打包 models → _internal/src/models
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
    console=False,  # 无控制台窗口（GUI模式）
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