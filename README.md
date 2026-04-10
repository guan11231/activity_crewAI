# paper_presentation_crew

以 CrewAI 建立的課堂作業骨架，主題是「多代理中文主題研究與報告生成系統」。

## 目前內容

- 採用官方推薦的 YAML 專案結構
- 提供研究、撰寫、審查三個代理
- 保留原始 `Researcher -> Writer -> Reviewer` 基本流程
- 新增課堂展示用的 reviewer feedback control 改進版流程
- 最多只會重寫 1 次，避免無限循環

## 啟動方式

```bash
uv sync
uv run paper-presentation-crew
```

## 預設示範主題

`台灣生成式 AI 在教育現場的應用`

## 流程說明

### 原始流程

`Researcher -> Writer -> Reviewer -> Output`

### 改進後流程

`Researcher -> Writer -> Reviewer -> 判斷是否需要修改 -> Writer 重寫一次 -> Reviewer 再檢查一次 -> Output`

### Feedback Control 規則

- 若 reviewer 的總分 `< 80`
- 或 reviewer 判定「是否需要修改」為「是」
- 就觸發一次重寫
- 最多只重寫 1 次
