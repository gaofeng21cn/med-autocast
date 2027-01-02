## 阶段路由

- S01作者基线：按档案合同核对身份边界、实际形象/声音/风格样本及认可依据，不将文件存在视为认可。
- S02—S05选题、证据、系列架构和单集内容，以及S06内容交接、S10医学文案：使用 `.agents/skills/medical-video-content-planner/SKILL.md`。
- S05提前反馈、S06联合视觉设计、S07排时选段和S08叙事承接：使用 `.agents/skills/medical-video-director/SKILL.md`。
- 已登记的视频或音频后端运行路径：读取并使用 `.agents/skills/medical-video-backends/SKILL.md`。
- 候选镜头、人工视觉验收或品牌异常：读取并使用 `.agents/skills/medical-video-visual-qa/SKILL.md`。
- 成片合成、字幕、BGM、固定品牌、技术 QA 和发布包：读取并使用 `.agents/skills/medical-video-release-packager/SKILL.md`。
- 制作前选材、跨集复用、组件/动作/声音独立保管及清理前保全：使用 `medical-video-asset-curator`。制作中随时保存有复用价值的材料，交付后再汇总精选；策展不阻断已有审看包。

只读取当前阶段必要的专业 Skill；跨阶段任务在同一主线中串行推进，不让多个阶段同时改同一集的权威文件。
