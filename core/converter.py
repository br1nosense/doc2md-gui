import os
import re
import tempfile
import base64
from pathlib import Path

import mammoth
from docx import Document


SUPPORTED_EXTENSIONS = {".doc", ".docx"}


def validate_file(file_path):
    """验证文件是否支持转换"""
    if not os.path.isfile(file_path):
        return False, "文件不存在"
    ext = Path(file_path).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        return False, f"不支持的格式：{ext}"
    return True, None


def get_output_path(input_path, output_dir, exist_strategy="skip"):
    """获取输出文件路径，处理重名策略"""
    name = Path(input_path).stem
    output_path = os.path.join(output_dir, f"{name}.md")

    if os.path.exists(output_path):
        if exist_strategy == "skip":
            return None
        elif exist_strategy == "overwrite":
            return output_path
        elif exist_strategy == "rename":
            counter = 1
            while os.path.exists(output_path):
                output_path = os.path.join(output_dir, f"{name}_{counter}.md")
                counter += 1
    return output_path


def convert_docx_to_markdown(docx_path, output_dir):
    """
    将DOCX转换为Markdown，提取图片到输出目录下的images文件夹
    返回 (success, markdown_content, message)
    """
    try:
        # 图片处理：提取到 images 文件夹
        image_dir = os.path.join(output_dir, "images")
        os.makedirs(image_dir, exist_ok=True)

        docx_name = Path(docx_path).stem
        image_counter = [0]
        image_map = {}  # src -> saved_path

        def image_converter(image):
            image_counter[0] += 1
            ext = image.content_type.split("/")[-1]
            if ext == "jpeg":
                ext = "jpg"
            filename = f"{docx_name}_img_{image_counter[0]}.{ext}"
            save_path = os.path.join(image_dir, filename)
            with image.open() as img:
                with open(save_path, "wb") as f:
                    f.write(img.read())
            image_map[f"img_{image_counter[0]}"] = f"images/{filename}"
            return {"src": f"images/{filename}"}

        result = mammoth.convert_to_markdown(docx_path, convert_image=mammoth.images.img_element(image_converter))
        warnings = result.messages
        if warnings:
            warning_msg = "; ".join(str(w) for w in warnings)
            return True, result.value, warning_msg
        return True, result.value, None

    except Exception as e:
        return False, None, str(e)


def convert_doc_to_markdown(doc_path, output_dir):
    """
    将DOC转换为Markdown（通过先转为DOCX再转换）
    返回 (success, markdown_content, message)
    """
    try:
        # 尝试用python-docx直接读取（某些.doc实际上是.docx格式）
        try:
            return convert_docx_to_markdown(doc_path, output_dir)
        except Exception:
            pass

        # 方案：用python-docx读取并重建为docx
        doc = Document(doc_path)
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            tmp_path = tmp.name
        doc.save(tmp_path)

        success, content, msg = convert_docx_to_markdown(tmp_path, output_dir)
        os.unlink(tmp_path)
        return success, content, msg

    except Exception as e:
        return False, None, f"DOC转换失败：{e}，请尝试手动将DOC另存为DOCX格式"


def convert_file(file_path, output_dir, exist_strategy="skip"):
    """
    单文件转换入口
    返回 (success, output_path, message)
    """
    # 验证文件
    valid, err = validate_file(file_path)
    if not valid:
        return False, None, err

    # 获取输出路径
    output_path = get_output_path(file_path, output_dir, exist_strategy)
    if output_path is None:
        return False, None, "文件已存在（跳过）"

    # 根据扩展名选择转换方法
    ext = Path(file_path).suffix.lower()
    if ext == ".docx":
        success, content, msg = convert_docx_to_markdown(file_path, output_dir)
    elif ext == ".doc":
        success, content, msg = convert_doc_to_markdown(file_path, output_dir)
    else:
        return False, None, f"不支持的格式：{ext}"

    if not success:
        return False, None, msg

    # 写入Markdown文件
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    if msg:
        return True, output_path, f"转换完成（有警告：{msg}）"
    return True, output_path, "转换完成"