from io import BytesIO

import pandas as pd

from src.data_loader import load_tabular_file
from src.llm_service import GameMarketingLLMService


class MockUpload:
    def __init__(self, name: str, data: bytes) -> None:
        self.name = name
        self._data = data

    def getvalue(self) -> bytes:
        return self._data


def test_csv_and_xlsx_loading() -> None:
    df = pd.read_csv("data/sample_data.csv")
    csv_upload = MockUpload("sample.csv", df.to_csv(index=False).encode("utf-8"))
    assert load_tabular_file(csv_upload).shape == (10, 11)

    buffer = BytesIO()
    df.to_excel(buffer, index=False)
    xlsx_upload = MockUpload("sample.xlsx", buffer.getvalue())
    assert load_tabular_file(xlsx_upload).shape == (10, 11)


def test_empty_file_raises() -> None:
    upload = MockUpload("empty.csv", b"")
    try:
        load_tabular_file(upload)
    except ValueError as exc:
        assert "上传文件为空" in str(exc)
    else:
        raise AssertionError("Expected ValueError for empty file upload")


def test_llm_service_handles_missing_key() -> None:
    service = GameMarketingLLMService(api_key=None)
    response = service.answer_question(
        "哪些达人值得继续合作？",
        agent_summary={"total_conversions": 100},
        platform_summary=pd.DataFrame([{"platform": "Douyin", "conversions": 100, "views": 1000, "likes": 10, "comments": 1, "shares": 1, "clicks": 10, "follows_gained": 5, "cost": 100, "engagement_rate": 0.01, "conversion_rate": 0.1, "follow_cost": 20, "cpa": 1}]),
        creator_metrics=pd.DataFrame([{"creator_id": "C1", "views": 1000, "likes": 10, "comments": 1, "shares": 1, "clicks": 10, "conversions": 5, "follows_gained": 5, "cost": 100, "engagement_rate": 0.01, "conversion_rate": 0.5, "follow_cost": 20, "cpa": 20}]),
        rule_summary=["测试结论"],
        raw_df=pd.DataFrame([{"creator_id": "C1", "platform": "Douyin", "content_type": "short_video", "views": 1000, "likes": 10, "comments": 1, "shares": 1, "clicks": 10, "conversions": 5, "follows_gained": 5, "cost": 100}]),
    )
    assert response.ok is False
    assert "OPENAI_API_KEY" in response.error or "openai" in response.error.lower()
