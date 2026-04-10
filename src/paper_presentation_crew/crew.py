import re
from typing import Any, List

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task


@CrewBase
class PaperPresentationCrew:
    """課堂作業用的最小 CrewAI 骨架。"""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["researcher"],  # type: ignore[index]
            verbose=True,
        )

    @agent
    def writer(self) -> Agent:
        return Agent(
            config=self.agents_config["writer"],  # type: ignore[index]
            verbose=True,
        )

    @agent
    def reviewer(self) -> Agent:
        return Agent(
            config=self.agents_config["reviewer"],  # type: ignore[index]
            verbose=True,
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config["research_task"],  # type: ignore[index]
        )

    @task
    def write_task(self) -> Task:
        return Task(
            config=self.tasks_config["write_task"],  # type: ignore[index]
            context=[self.research_task()],
        )

    @task
    def review_task(self) -> Task:
        return Task(
            config=self.tasks_config["review_task"],  # type: ignore[index]
            context=[self.write_task()],
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )

    def _output_to_text(self, output: Any) -> str:
        return getattr(output, "raw", str(output))

    def _build_research_prompt(self, topic: str) -> str:
        task = self.tasks_config["research_task"]  # type: ignore[index]
        description = task["description"].format(topic=topic)
        expected_output = task["expected_output"]
        return (
            f"{description}\n\n"
            f"請以中文完成，並符合以下輸出要求：\n{expected_output}"
        )

    def _build_write_prompt(self, topic: str, research_summary: str) -> str:
        task = self.tasks_config["write_task"]  # type: ignore[index]
        description = task["description"].format(topic=topic)
        expected_output = task["expected_output"]
        return (
            f"主題：{topic}\n\n"
            f"以下是研究摘要：\n{research_summary}\n\n"
            f"{description}\n\n"
            f"請以中文完成，並符合以下輸出要求：\n{expected_output}"
        )

    def _build_rewrite_prompt(
        self, topic: str, research_summary: str, draft: str, review_feedback: str
    ) -> str:
        return (
            f"主題：{topic}\n\n"
            f"以下是研究摘要：\n{research_summary}\n\n"
            f"以下是上一版報告草稿：\n{draft}\n\n"
            f"以下是 reviewer 的審查意見：\n{review_feedback}\n\n"
            "請根據 reviewer 的意見重寫這份中文報告，只重寫這一次。"
            "請保留原有主題與基本結構，但優先修正 reviewer 指出的缺點。"
            "輸出請直接給出完整的新版 Markdown 報告內容。"
        )

    def _build_review_prompt(
        self, topic: str, research_summary: str, draft: str, round_number: int
    ) -> str:
        task = self.tasks_config["review_task"]  # type: ignore[index]
        description = task["description"].format(topic=topic)
        expected_output = task["expected_output"]
        return (
            f"主題：{topic}\n"
            f"目前審查輪次：第 {round_number} 次\n\n"
            f"以下是研究摘要：\n{research_summary}\n\n"
            f"以下是報告內容：\n{draft}\n\n"
            f"{description}\n\n"
            f"請以中文完成，並嚴格符合以下輸出格式：\n{expected_output}"
        )

    def _parse_review_result(self, review_text: str) -> tuple[int | None, str | None]:
        score_match = re.search(r"總分[:：]\s*(\d{1,3})", review_text)
        revision_match = re.search(r"是否需要修改[:：]\s*(是|否)", review_text)

        score = int(score_match.group(1)) if score_match else None
        needs_revision = revision_match.group(1) if revision_match else None
        return score, needs_revision

    def run_with_feedback(self, topic: str) -> dict[str, Any]:
        research_output = self.researcher().kickoff(self._build_research_prompt(topic))
        research_text = self._output_to_text(research_output)

        draft_output = self.writer().kickoff(
            self._build_write_prompt(topic, research_text)
        )
        draft_text = self._output_to_text(draft_output)

        review_output = self.reviewer().kickoff(
            self._build_review_prompt(topic, research_text, draft_text, round_number=1)
        )
        review_text = self._output_to_text(review_output)
        score, needs_revision = self._parse_review_result(review_text)

        rewritten = False
        final_draft = draft_text
        final_review = review_text
        final_score = score
        final_needs_revision = needs_revision

        should_rewrite = (score is not None and score < 80) or needs_revision == "是"
        if should_rewrite:
            rewritten = True
            rewrite_output = self.writer().kickoff(
                self._build_rewrite_prompt(topic, research_text, draft_text, review_text)
            )
            final_draft = self._output_to_text(rewrite_output)

            final_review_output = self.reviewer().kickoff(
                self._build_review_prompt(
                    topic, research_text, final_draft, round_number=2
                )
            )
            final_review = self._output_to_text(final_review_output)
            final_score, final_needs_revision = self._parse_review_result(final_review)

        return {
            "topic": topic,
            "research": research_text,
            "initial_draft": draft_text,
            "final_draft": final_draft,
            "initial_review": review_text,
            "final_review": final_review,
            "final_score": final_score,
            "final_needs_revision": final_needs_revision,
            "rewritten": rewritten,
        }
