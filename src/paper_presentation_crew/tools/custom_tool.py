from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class TopicEchoInput(BaseModel):
    """Input schema for the placeholder tool."""

    topic: str = Field(..., description="要處理的主題名稱")


class TopicEchoTool(BaseTool):
    name: str = "topic_echo_tool"
    description: str = "回傳主題名稱的簡單範例工具，方便未來擴充。"
    args_schema: Type[BaseModel] = TopicEchoInput

    def _run(self, topic: str) -> str:
        return f"目前主題：{topic}"
