#!/usr/bin/env python
from paper_presentation_crew.crew import PaperPresentationCrew


def run() -> None:
    topic = "台灣生成式 AI 在教育現場的應用"
    result = PaperPresentationCrew().run_with_feedback(topic)

    print("\n=== 改進版 Workflow 最終報告 ===\n")
    print(result["final_draft"])
    print("\n=== 最終 Reviewer 結果 ===\n")
    print(result["final_review"])


if __name__ == "__main__":
    run()
