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
