## 研究包目录

```text
content/<topic-or-series>/research/
├── 00_research_brief.md
├── 01_source_registry.yaml
├── 02_evidence_matrix.yaml
├── 03_conflict_log.md
├── 04_visual_research.yaml
├── 05_patient_question_map.md
├── 06_research_report.md
└── 07_research_receipt.yaml
```

研究包交给 `medical-video-content-planner` 后，内容策划将被接受的事实映射到主题事实库，并为每集引用 `fact_id`；导演只使用已标记可视化边界的材料。事实更新时先回到研究包的 claim 和 source，再定位受影响的故事、旁白、字幕和画面。

## 与 Codex 执行方式的适配

Codex 的联网搜索、网页读取、本地文件读取、Obsidian CLI 和 PDF/Office 抽取是可观察的工具调用，不等同于 Gemini/ChatGPT Deep Research 的隐式后台研究。联网优先使用专用搜索/来源连接器或 `agent-reach`，官方文档和论文原文优先；浏览器只作必要回退。每一次外部取证都必须物化到来源登记和定位；工具不可用时交付已完成部分与明确缺口，不编造“已检索”或“已核实”。独立查询可以并行，来源写入、冲突判定和研究回执按顺序完成；不把一次长文本回答当作研究完成证明。

本 Skill 不自动发邮件、不自动联系医生、不自动把材料写入 Obsidian 主库，也不把本地研究包标记为临床批准。需要把稳定知识回写 Obsidian 时，由用户明确授权后按其知识库入口和归属执行。
