def get_stylesheet():
    """返回Fluent风格样式表"""
    return """
    /* 主窗口 */
    QMainWindow {
        background-color: #f3f3f3;
    }

    /* 按钮 */
    QPushButton {
        background-color: #0078d4;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 8px 16px;
        font-weight: 500;
    }

    QPushButton:hover {
        background-color: #106ebe;
    }

    QPushButton:pressed {
        background-color: #005a9e;
    }

    QPushButton:disabled {
        background-color: #c7c7c7;
        color: #8a8a8a;
    }

    /* 文件列表区域 */
    QGroupBox {
        border: 1px solid #d2d2d2;
        border-radius: 6px;
        margin-top: 12px;
        padding-top: 10px;
        font-weight: 600;
        color: #323130;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 8px;
        padding: 0 4px 0 4px;
    }

    /* 拖放区域 */
    QFrame#drop_area {
        border: 2px dashed #0078d4;
        border-radius: 8px;
        background-color: rgba(0, 120, 212, 0.05);
    }

    QFrame#drop_area:hover {
        background-color: rgba(0, 120, 212, 0.1);
    }

    /* 文件列表 */
    QListWidget {
        border: 1px solid #d2d2d2;
        border-radius: 4px;
        background-color: white;
        alternate-background-color: #faf9f8;
    }

    QListWidget::item {
        padding: 6px 8px;
        border-bottom: 1px solid #f3f2f1;
    }

    QListWidget::item:selected {
        background-color: #edebe9;
    }

    /* 复选框 */
    QCheckBox {
        spacing: 8px;
    }

    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border: 2px solid #8a8886;
        border-radius: 3px;
    }

    QCheckBox::indicator:checked {
        background-color: #0078d4;
        border-color: #0078d4;
    }

    /* 进度条 */
    QProgressBar {
        border: 1px solid #d2d2d2;
        border-radius: 4px;
        text-align: center;
        background-color: white;
    }

    QProgressBar::chunk {
        background-color: #0078d4;
        border-radius: 3px;
    }

    /* 标签 */
    QLabel {
        color: #323130;
    }

    /* 输入框 */
    QLineEdit {
        border: 1px solid #d2d2d2;
        border-radius: 4px;
        padding: 6px 8px;
        background-color: white;
    }

    QLineEdit:focus {
        border: 2px solid #0078d4;
        padding: 5px 7px;
    }

    /* 组合框 */
    QComboBox {
        border: 1px solid #d2d2d2;
        border-radius: 4px;
        padding: 6px 8px;
        background-color: white;
    }

    QComboBox::drop-down {
        border: none;
    }

    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 5px solid #323130;
    }

    /* 滚动条 */
    QScrollBar:vertical {
        border: none;
        background-color: #f3f2f1;
        width: 10px;
        margin: 0px;
    }

    QScrollBar::handle:vertical {
        background-color: #c8c6c4;
        border-radius: 5px;
        min-height: 20px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #8a8886;
    }
    """