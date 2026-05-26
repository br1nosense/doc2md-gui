import os
from pathlib import Path


SUPPORTED_EXTENSIONS = {".doc", ".docx"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp"}


def collect_doc_files(paths):
    """
    从路径列表中收集所有支持的文档文件
    如果是文件夹则递归搜索
    """
    files = []
    for p in paths:
        if os.path.isdir(p):
            for root, _, filenames in os.walk(p):
                for f in filenames:
                    ext = Path(f).suffix.lower()
                    if ext in SUPPORTED_EXTENSIONS:
                        files.append(os.path.join(root, f))
        elif os.path.isfile(p):
            ext = Path(p).suffix.lower()
            if ext in SUPPORTED_EXTENSIONS:
                files.append(p)
    return sorted(set(files), key=str.lower)


def get_unique_paths(files):
    """去重并按文件名排序"""
    return sorted(set(files), key=lambda f: os.path.basename(f).lower())


def format_file_size(size_bytes):
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def ensure_dir(path):
    """确保目录存在"""
    os.makedirs(path, exist_ok=True)
    return path