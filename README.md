结合你提供的项目目录结构和之前的需求，我为你定制了一份**高度适配该目录结构、Miniconda 环境、且功能全覆盖**的 `README.md`，直接复制到项目根目录即可使用。

---

# 分区识别测试系统 (reco_backend) README
## 📋 项目简介
本项目是一套基于 **Vue3 + Python** 开发的可视化智能分区识别系统，支持**手动画区域配置模板**、**百度飞桨 PaddleOCR 文本识别**、**YOLOv8 物品检测**，并通过 **WebSocket** 实现前后端实时通信。
项目采用 **Miniconda** 管理 Python 环境，彻底解决依赖冲突问题，同时支持 Windows 桌面端打包部署。

## 📁 目录结构说明
根据当前 `reco_backend` 目录结构，各模块功能划分如下：

| 目录/文件 | 功能说明 |
| :--- | :--- |
| `src/` | 核心业务源码目录 |
| `src/detect/` | 目标检测模块（YOLOv8 相关逻辑） |
| `src/html/` | 前端静态页面/模板（Vue3 构建产物或页面） |
| `src/html_server/` | HTTP 服务端（用于托管前端静态资源） |
| `src/models/` | 模型权重存放目录（PaddleOCR 预训练模型、YOLOv8 权重） |
| `src/processLabels/` | 标签/区域配置处理逻辑（模板解析、区域坐标转换） |
| `src/static/` | 静态资源（图片、临时文件等） |
| `src/test/` | 单元测试/测试脚本 |
| `src/tools/` | 工具类（图片处理、模型加载、通用工具） |
| `src/recognize.py` | 识别核心入口（OCR + YOLO 调度） |
| `src/websocket_server.py` | WebSocket 服务主程序（前后端通信核心） |
| `src/settings.py` | 项目配置（端口、模型路径、环境变量） |
| `main.py` | 项目启动入口（整合 HTTP 服务 + WebSocket + 识别服务） |
| `reco.spec` | PyInstaller 打包配置文件（Windows 桌面端打包） |
| `environment.yml` | Conda 环境配置文件（一键导出/导入环境） |
| `run.bat` | Windows 一键启动脚本 |

## 🛠️ 技术栈
| 模块 | 技术选型 | 版本要求 |
| :--- | :--- | :--- |
| 后端 | Python | 3.10.x (Miniconda 推荐) |
| 通信 | WebSocket + Flask-SocketIO | - |
| 文本识别 | 百度飞桨 PaddleOCR | 2.7.0+ |
| 物品检测 | YOLOv8 (Ultralytics) | 8.0+ |
| 前端 | Vue3 + TypeScript + Element Plus | - |
| 环境管理 | Miniconda | 最新版 |
| 打包 | PyInstaller | 5.0+ |

## 🚀 快速上手 (Miniconda 环境)
### 1. 环境准备
#### 安装 Miniconda
下载地址：[Miniconda 官方下载](https://docs.conda.io/en/latest/miniconda.html)
安装完成后，打开 **Anaconda Prompt (Miniconda3)** 终端。

#### 导入/创建环境
```bash
# 方式1：从 environment.yml 一键创建环境（推荐）
conda env create -f environment.yml

# 方式2：手动创建（指定 Python 3.10）
conda create -n reco_env python=3.10
conda activate reco_env

# 激活环境（必须执行）
conda activate reco_env
```

### 2. 安装依赖
```bash
# 安装核心依赖
pip install flask flask-socketio
pip install paddlepaddle paddleocr
pip install ultralytics
pip install opencv-python pillow python-dotenv

# 若需 GPU 加速（可选）
# PaddlePaddle GPU 版：参考官方文档
# YOLOv8 GPU 版：pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### 3. 配置模型
1. 将 **PaddleOCR 模型** 放入 `src/models/` 目录（默认目录结构：`src/models/ocr/`）。
2. 将 **YOLOv8 权重文件 (.pt)** 放入 `src/models/yolo/` 目录。
3. 修改 `src/settings.py`，配置模型正确路径：
   ```python
   # settings.py 示例配置
   OCR_MODEL_PATH = "./src/models/ocr"
   YOLO_MODEL_PATH = "./src/models/yolo/best.pt"
   WEB_SOCKET_PORT = 8765
   HTTP_PORT = 5000
   ```

### 4. 启动项目
#### 方式1：手动启动（推荐测试）
```bash
# 激活 Conda 环境
conda activate reco_env

# 启动主服务（整合 WebSocket + HTTP）
python main.py

# 启动成功后：
# WebSocket 服务：ws://localhost:8765
# HTTP 服务：http://localhost:5000（托管前端 html 页面）
```

#### 方式2：一键启动（双击 run.bat）
确保 `run.bat` 内容正确（已适配当前目录）：
```bat
@echo off
call conda activate reco_env
python main.py
pause
```

### 5. 前端对接
1. 将 Vue3 前端打包后的 `dist` 内容放入 `src/html/` 目录。
2. 访问 `http://localhost:5000` 即可加载前端页面。
3. 前端 WebSocket 连接地址配置为：`ws://localhost:8765`。

## 🎯 核心功能使用流程
### 1. 模板配置（手动画区域）
1. 前端进入「分区模板」页面。
2. 上传背景图片，通过鼠标**手动框选识别区域**。
3. 配置字段信息（字段名、类型、偏移量等）。
4. 点击「保存模板」，模板将持久化为 JSON 文件，存储在 `src/processLabels/` 或指定目录。

### 2. 分区识别（PaddleOCR）
1. 进入「分区识别」页面，加载已保存的模板。
2. 上传待识别图片，点击「识别」。
3. 前端通过 WebSocket 发送图片到后端，`recognize.py` 调用 PaddleOCR 提取文本。
4. 识别结果实时返回前端展示。

### 3. 物品识别（YOLOv8）
1. 进入「物品识别」页面，上传图片。
2. 后端调用 `src/detect/` 模块，加载 YOLOv8 模型进行物品检测。
3. 前端展示物品类别、坐标、置信度等结果。

## 📦 Windows 桌面端打包
1. 确保 `reco.spec` 配置正确（已适配目录结构）：
   ```python
   # reco.spec 核心配置
   a = Analysis(
       ['main.py'],
       pathex=['./src'],  # 源码目录
       datas=[('./src/html', 'html'), ('./src/models', 'models')],  # 打包静态资源
       ...
   )
   ```
2. 执行打包命令：
   ```bash
   pyinstaller reco.spec
   ```
3. 打包完成后，可执行文件位于 `dist/` 目录，双击即可运行，无需额外安装 Python 环境。

## ⚙️ 常用 Miniconda 命令
```bash
# 查看所有环境
conda env list

# 激活项目环境
conda activate reco_env

# 退出环境
conda deactivate

# 导出环境配置（同步给团队）
conda env export > environment.yml

# 删除环境（无用时）
conda remove -n reco_env --all
```

## ❗ 常见问题与解决方案
| 问题现象 | 原因 | 解决方案 |
| :--- | :--- | :--- |
| PaddleOCR 安装失败 | Python 版本不兼容 | 强制使用 Python 3.10：`conda install python=3.10` |
| WebSocket 连接失败 | 后端未启动/端口被占用 | 1. 确认 `main.py` 启动成功<br>2. 用 `netstat -ano | findstr :8765` 排查端口占用 |
| YOLOv8 加载模型报错 | 模型路径错误 | 核对 `settings.py` 中的 `YOLO_MODEL_PATH`，使用绝对路径更稳定 |
| 前端页面 404 | 静态资源未正确放置 | 确保 Vue 打包文件在 `src/html/` 目录，且 HTTP 服务启动正常 |
| 打包后缺少模型 | 打包配置遗漏 | 修改 `reco.spec` 的 `datas` 参数，重新打包 |

## 📝 开发规范
1. **代码结构**：所有业务代码放入 `src/`，遵循「单一职责原则」。
2. **配置管理**：所有常量、路径配置放入 `settings.py`，禁止硬编码。
3. **日志管理**：使用 Python 内置 `logging` 模块，日志输出到 `src/static/logs/`。
4. **版本控制**：忽略 `env/`、`__pycache__/`、`dist/`、`build/` 等目录（已配置 `.gitignore`）。

## 📄 许可证
本项目采用 MIT 许可证，详见 LICENSE 文件。

---

### 补充建议
1. 你可以将 `environment.yml` 内容补充为：
   ```yaml
   name: reco_env
   channels:
     - defaults
   dependencies:
     - python=3.10
     - pip
     - pip:
       - flask
       - flask-socketio
       - paddlepaddle
       - paddleocr
       - ultralytics
       - opencv-python
       - pillow
   ```
2. 若需要，我可以帮你补全 `src/settings.py`、`src/websocket_server.py` 的核心代码模板，让项目快速跑通。