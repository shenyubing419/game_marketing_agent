from __future__ import annotations

from io import BytesIO

import pandas as pd


SUPPORTED_FILE_TYPES = ("csv", "xlsx", "xls")


def load_tabular_file(uploaded_file) -> pd.DataFrame:
    """Read CSV or Excel uploads and raise clear errors for unsupported or broken files."""
    if uploaded_file is None:
        raise ValueError("未检测到上传文件，请先选择一个 CSV 或 Excel 文件。")

    file_name = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise ValueError("上传文件为空，请检查文件内容后重新上传。")

    try:
        if file_name.endswith(".csv"):
            return pd.read_csv(BytesIO(file_bytes))
        if file_name.endswith((".xlsx", ".xls")):
            return pd.read_excel(BytesIO(file_bytes))
    except Exception as exc:
        raise ValueError(f"无法解析文件 `{uploaded_file.name}`，请确认文件格式和内容是否正确。原始错误：{exc}") from exc

    supported = ", ".join(SUPPORTED_FILE_TYPES)
    raise ValueError(f"不支持的文件类型：`{uploaded_file.name}`。当前仅支持：{supported}。")
