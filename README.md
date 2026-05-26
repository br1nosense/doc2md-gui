# DOC to Markdown GUI Converter

[![Release](https://img.shields.io/github/v/release/baifeirong/doc2md-gui)](https://github.com/baifeirong/doc2md-gui/releases)
[![License](https://img.shields.io/github/license/baifeirong/doc2md-gui)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)](https://www.microsoft.com/windows)

一个简单易用的桌面工具，将 Word 文档（DOC/DOCX）批量转换为 Markdown 格式，尽可能保留完整格式。

## 功能特性

- ✅ 支持 DOC 和 DOCX 格式
- ✅ 批量转换，支持拖放添加文件
- ✅ 保留标题、粗体、斜体、列表、表格、图片、超链接
- ✅ Windows 11 Fluent 风格界面
- ✅ 转换进度实时显示
- ✅ 错误文件单独标记，不影响其他文件
- ✅ 输出目录自定义，支持重名处理策略（跳过/覆盖/重命名）

## 使用方法

### 1. 运行程序
```bash
# 安装依赖
pip install -r requirements.txt

# 启动程序
python main.py
```
或直接双击 `run.bat`

### 2. 添加文件
- 拖放文件到窗口区域
- 点击"添加文件"按钮
- 点击"添加文件夹"按钮（递归搜索）

### 3. 设置输出
- 选择输出目录
- 选择重名处理策略
- 点击"开始转换"

### 4. 获取结果
- 转换完成后自动提示
- 可选择打开输出文件夹
- Markdown 文件保存在指定目录
- 图片保存在 `images` 子文件夹

## 项目结构

```
doc2md-gui/
├── main.py              # 主程序入口
├── run.bat              # Windows启动脚本
├── requirements.txt     # 依赖列表
├── README.md           # 说明文档
├── ui/
│   ├── main_window.py  # 主窗口界面
│   └── styles.py       # Fluent风格样式表
└── core/
    ├── converter.py    # 转换引擎
    └── utils.py        # 工具函数
```

## 技术栈

- Python 3.8+
- PySide6（Qt for Python）- Fluent风格UI
- mammoth - DOCX转Markdown核心引擎
- python-docx - DOC文件预处理

## 下载

### 方式一：直接下载可执行文件
从 [Releases](https://github.com/baifeirong/doc2md-gui/releases) 页面下载最新版本的 `Doc2MdConverter.exe`，双击即可运行。

### 方式二：从源码运行
```bash
# 克隆仓库
git clone https://github.com/baifeirong/doc2md-gui.git
cd doc2md-gui

# 安装依赖
pip install -r requirements.txt

# 运行程序
python main.py
```

### 方式三：自行打包
使用 PyInstaller 打包为独立可执行文件：
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "Doc2MdConverter" --add-data "ui;ui" --add-data "core;core" main.py
```

## 注意事项

1. **DOC 文件支持**：部分老版 .doc 文件可能需要先手动转为 .docx 格式
2. **图片处理**：转换时会提取文档内嵌图片到 `images` 文件夹
3. **格式保留**：尽可能保留原文档格式，但某些复杂格式可能无法完美转换
4. **大文件**：处理大文件时请耐心等待，程序会显示进度

## 许可证

MIT License