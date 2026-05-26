import os
import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QListWidget, QListWidgetItem,
    QLineEdit, QFileDialog, QProgressBar, QGroupBox,
    QCheckBox, QMessageBox, QFrame, QComboBox,
    QApplication
)
from PySide6.QtCore import Qt, QThread, Signal, QSize
from PySide6.QtGui import QFont, QDragEnterEvent, QDropEvent

from core.converter import convert_file, validate_file
from core.utils import collect_doc_files, format_file_size, get_unique_paths


class ConvertWorker(QThread):
    """后台转换线程"""
    progress = Signal(int, int, str)   # current, total, filename
    file_done = Signal(int, str, str)  # index, output_path, message
    file_error = Signal(int, str)      # index, error message
    all_done = Signal()                # 全部完成

    def __init__(self, files, output_dir, exist_strategy):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.exist_strategy = exist_strategy

    def run(self):
        total = len(self.files)
        for i, file_path in enumerate(self.files):
            self.progress.emit(i, total, os.path.basename(file_path))
            success, output_path, msg = convert_file(
                file_path, self.output_dir, self.exist_strategy
            )
            if success:
                self.file_done.emit(i, output_path, msg)
            else:
                self.file_error.emit(i, msg)
        self.all_done.emit()


class DropFrame(QFrame):
    """拖放区域"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setObjectName("drop_area")
        self.setMinimumHeight(100)
        self.setMaximumHeight(120)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        icon_label = QLabel("📄")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 28px;")
        layout.addWidget(icon_label)

        text_label = QLabel("将DOC/DOCX文件拖放到此处")
        text_label.setAlignment(Qt.AlignCenter)
        text_label.setStyleSheet("font-size: 14px; color: #605e5c;")
        layout.addWidget(text_label)

        hint_label = QLabel("或点击下方按钮添加文件")
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet("font-size: 11px; color: #a19f9d;")
        layout.addWidget(hint_label)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        paths = []
        for url in event.mimeData().urls():
            local_path = url.toLocalFile()
            if local_path:
                paths.append(local_path)
        if paths:
            self.parent().parent().add_files_from_paths(paths)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DOC to Markdown 转换器")
        self.resize(700, 600)
        self.setMinimumSize(550, 450)

        self.file_items = {}   # file_path -> QListWidgetItem
        self.checked_files = set()
        self.output_dir = os.path.expanduser("~\\Documents")
        self.worker = None
        self.results = []      # (file_path, output_path, success, message)

        self._setup_ui()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(20, 16, 20, 16)

        # ---- 拖放区域 ----
        self.drop_frame = DropFrame(self)
        main_layout.addWidget(self.drop_frame)

        # ---- 按钮栏 ----
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)

        add_files_btn = QPushButton("添加文件")
        add_files_btn.clicked.connect(self.add_files)
        btn_layout.addWidget(add_files_btn)

        add_folder_btn = QPushButton("添加文件夹")
        add_folder_btn.clicked.connect(self.add_folder)
        btn_layout.addWidget(add_folder_btn)

        clear_btn = QPushButton("清空列表")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #f3f3f3;
                color: #323130;
                border: 1px solid #d2d2d2;
            }
            QPushButton:hover {
                background-color: #edebe9;
            }
        """)
        clear_btn.clicked.connect(self.clear_files)
        btn_layout.addWidget(clear_btn)

        btn_layout.addStretch()
        main_layout.addLayout(btn_layout)

        # ---- 文件列表 ----
        file_group = QGroupBox("文件列表")
        file_layout = QVBoxLayout(file_group)

        self.file_list = QListWidget()
        self.file_list.setAlternatingRowColors(True)
        self.file_list.setSelectionMode(QListWidget.SingleSelection)
        self.file_list.itemDoubleClicked.connect(self._toggle_item_check)
        file_layout.addWidget(self.file_list)

        # 列表底部：全选/取消
        list_bottom = QHBoxLayout()
        select_all_btn = QPushButton("全选")
        select_all_btn.setFlat(True)
        select_all_btn.setStyleSheet("color: #0078d4; font-size: 12px;")
        select_all_btn.clicked.connect(self.select_all)
        list_bottom.addWidget(select_all_btn)

        deselect_all_btn = QPushButton("取消全选")
        deselect_all_btn.setFlat(True)
        deselect_all_btn.setStyleSheet("color: #0078d4; font-size: 12px;")
        deselect_all_btn.clicked.connect(self.deselect_all)
        list_bottom.addWidget(deselect_all_btn)

        list_bottom.addStretch()
        self.file_count_label = QLabel("共 0 个文件")
        self.file_count_label.setStyleSheet("color: #605e5c; font-size: 12px;")
        list_bottom.addWidget(self.file_count_label)
        file_layout.addLayout(list_bottom)

        main_layout.addWidget(file_group)

        # ---- 输出设置 ----
        output_group = QGroupBox("输出设置")
        output_layout = QVBoxLayout(output_group)

        dir_layout = QHBoxLayout()
        dir_layout.addWidget(QLabel("输出目录："))
        self.output_edit = QLineEdit(self.output_dir)
        self.output_edit.textChanged.connect(self._on_output_changed)
        dir_layout.addWidget(self.output_edit)

        browse_btn = QPushButton("浏览...")
        browse_btn.setFixedWidth(70)
        browse_btn.setStyleSheet("padding: 6px 10px; font-size: 12px;")
        browse_btn.clicked.connect(self.browse_output_dir)
        dir_layout.addWidget(browse_btn)
        output_layout.addLayout(dir_layout)

        # 重名策略
        strategy_layout = QHBoxLayout()
        strategy_layout.addWidget(QLabel("存在同名文件时："))
        self.strategy_combo = QComboBox()
        self.strategy_combo.addItems(["跳过", "覆盖", "自动重命名"])
        self.strategy_combo.setCurrentIndex(0)
        strategy_layout.addWidget(self.strategy_combo)
        strategy_layout.addStretch()
        output_layout.addLayout(strategy_layout)

        main_layout.addWidget(output_group)

        # ---- 进度区域 ----
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(False)
        main_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #605e5c; font-size: 12px;")
        main_layout.addWidget(self.status_label)

        # ---- 底部按钮 ----
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        self.convert_btn = QPushButton("开始转换")
        self.convert_btn.setMinimumHeight(40)
        self.convert_btn.setMinimumWidth(140)
        self.convert_btn.setStyleSheet("font-size: 15px; font-weight: bold;")
        self.convert_btn.clicked.connect(self.start_conversion)
        bottom_layout.addWidget(self.convert_btn)

        bottom_layout.addStretch()
        main_layout.addLayout(bottom_layout)

    # ---------- 文件操作 ----------

    def add_files_from_paths(self, paths):
        """从路径列表添加文档文件"""
        files = collect_doc_files(paths)
        if files:
            self._append_files(files)

    def add_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "选择文档文件", "",
            "Word文档 (*.doc *.docx);;所有文件 (*.*)"
        )
        if paths:
            self._append_files(paths)

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder:
            files = collect_doc_files([folder])
            if files:
                self._append_files(files)
            else:
                QMessageBox.information(self, "提示", "所选文件夹中没有找到DOC/DOCX文件")

    def _append_files(self, new_files):
        """追加文件到列表，去重"""
        all_files = get_unique_paths(list(self.file_items.keys()) + new_files)
        self.file_items.clear()
        self.file_list.clear()

        for path in all_files:
            name = os.path.basename(path)
            size = os.path.getsize(path)
            size_str = format_file_size(size)

            item = QListWidgetItem(f"{name}  ({size_str})")
            item.setData(Qt.UserRole, path)
            item.setCheckState(Qt.Checked)
            item.setToolTip(path)
            self.file_list.addItem(item)
            self.file_items[path] = item
            self.checked_files.add(path)

        self._update_count()

    def clear_files(self):
        self.file_items.clear()
        self.checked_files.clear()
        self.file_list.clear()
        self._update_count()

    def select_all(self):
        for item in self.file_items.values():
            item.setCheckState(Qt.Checked)
        self.checked_files = set(self.file_items.keys())
        self._update_count()

    def deselect_all(self):
        for item in self.file_items.values():
            item.setCheckState(Qt.Unchecked)
        self.checked_files.clear()
        self._update_count()

    def _toggle_item_check(self, item):
        """双击切换勾选状态"""
        if item.checkState() == Qt.Checked:
            item.setCheckState(Qt.Unchecked)
        else:
            item.setCheckState(Qt.Checked)

    def _update_count(self):
        checked = sum(1 for item in self.file_items.values() if item.checkState() == Qt.Checked)
        total = len(self.file_items)
        self.file_count_label.setText(f"共 {total} 个文件，已选 {checked} 个")
        self.convert_btn.setEnabled(checked > 0)

    def browse_output_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "选择输出目录", self.output_dir)
        if folder:
            self.output_dir = folder
            self.output_edit.setText(folder)

    def _on_output_changed(self, text):
        if os.path.isdir(text):
            self.output_dir = text

    # ---------- 转换 ----------

    def start_conversion(self):
        # 收集选中的文件
        selected = []
        for path, item in self.file_items.items():
            if item.checkState() == Qt.Checked:
                selected.append(path)

        if not selected:
            QMessageBox.warning(self, "提示", "请选择至少一个文件")
            return

        # 验证输出目录
        if not os.path.isdir(self.output_dir):
            try:
                os.makedirs(self.output_dir, exist_ok=True)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"无法创建输出目录：{e}")
                return

        # 预验证文件
        invalid = []
        for f in selected:
            ok, err = validate_file(f)
            if not ok:
                invalid.append(f"{os.path.basename(f)}：{err}")
        if invalid:
            msg = "\n".join(invalid[:5])
            if len(invalid) > 5:
                msg += f"\n... 还有 {len(invalid) - 5} 个"
            reply = QMessageBox.question(
                self, "警告",
                f"以下文件可能无法转换：\n{msg}\n\n是否继续？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return

        # 禁用按钮，开始转换
        self._set_ui_enabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setMaximum(len(selected))
        self.progress_bar.setValue(0)
        self.results = []
        self.status_label.setText("正在转换...")

        strategy_map = {"跳过": "skip", "覆盖": "overwrite", "自动重命名": "rename"}
        strategy = strategy_map[self.strategy_combo.currentText()]

        self.worker = ConvertWorker(selected, self.output_dir, strategy)
        self.worker.progress.connect(self._on_progress)
        self.worker.file_done.connect(self._on_file_done)
        self.worker.file_error.connect(self._on_file_error)
        self.worker.all_done.connect(self._on_all_done)
        self.worker.start()

    def _on_progress(self, current, total, filename):
        self.progress_bar.setValue(current)
        self.status_label.setText(f"正在处理：{filename} ({current + 1}/{total})")

    def _on_file_done(self, index, output_path, message):
        self.results.append(("success", output_path, message))

    def _on_file_error(self, index, message):
        file_path = list(self.file_items.keys())[index] if index < len(self.file_items) else ""
        self.results.append(("error", file_path, message))

    def _on_all_done(self):
        self.progress_bar.setValue(self.progress_bar.maximum())
        self._set_ui_enabled(True)
        self.progress_bar.setVisible(False)

        success_count = sum(1 for r in self.results if r[0] == "success")
        error_count = len(self.results) - success_count

        if error_count == 0:
            self.status_label.setText(f"全部完成！成功转换 {success_count} 个文件")
            reply = QMessageBox.question(
                self, "转换完成",
                f"成功转换 {success_count} 个文件\n\n是否打开输出文件夹？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                os.startfile(self.output_dir)
        else:
            self.status_label.setText(f"完成：成功 {success_count} 个，失败 {error_count} 个")

            # 构建错误汇总
            errors = [r for r in self.results if r[0] == "error"]
            err_msg = "\n".join(
                f"• {os.path.basename(r[1])}：{r[2]}" for r in errors[:10]
            )
            if len(errors) > 10:
                err_msg += f"\n... 还有 {len(errors) - 10} 个"

            reply = QMessageBox.question(
                self, "转换完成",
                f"成功：{success_count} 个\n失败：{error_count} 个\n\n"
                f"失败详情：\n{err_msg}\n\n是否打开输出文件夹？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                os.startfile(self.output_dir)

    def _set_ui_enabled(self, enabled):
        self.convert_btn.setEnabled(enabled)
        self.drop_frame.setAcceptDrops(enabled)

    # 全局拖放支持
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        paths = [url.toLocalFile() for url in event.mimeData().urls()]
        if paths:
            self.add_files_from_paths(paths)