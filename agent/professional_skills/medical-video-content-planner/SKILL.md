---
name: medical-video-content-planner
description: Plan evidence-based patient education topics, series boundaries, episode narratives, and reviewed story handoffs in this medical-video workbench. Use for content planning and medical copy updates, not rendering or backend operation.
metadata:
  short-description: 医学科普选题、系列与单集内容策划
---

# 医学科普内容策划

以显式 `workspace_root` 定位制作数据，按目标系列解析作者覆盖和后端档案。OPL 持有阶段运行；本 Skill 保留原工作台专业职责。下文 `scripts/`、`backends/`、`content/`、`productions/`、`work/`、`publish/` 均相对制作工作区，方法链接相对本 Skill。工具通过 [工作台工具接入](../../../docs/workspace-adapter.md) 定位：优先使用现有工作区入口，缺少通用工具时使用随包工具；不得默默替换工作区的专用修订入口。案例中的疾病、尺寸和作者选择只适用于对应案例。

负责把材料转成患者能理解并安全行动的内容。覆盖[十阶段SOP](../../../docs/medical-sop/04_医学科普视频系列SOP.md#0-十阶段流程与交接)的S02—S05、S06内容交接，以及S09医学问题溯源和S10文案/证据更新。阶段合同以SOP为准；内容方法以[医学科普内容生产](../../../docs/medical-sop/01_医学科普内容生产.md)为准。本Skill不替代具备相关诊疗经验的医生复核。

## 按需参考手册（Progressive Disclosure）

以下详细规程已按职责整编至 `references/`，按当前任务阶段按需读取：

- [调研范围界定与内容决策](references/01-scope-and-content-decisions.md) (3.5 KB)
- [交接审核、发布文案质量与主题集名交付](references/02-handoff-copy-quality-and-delivery.md) (6.9 KB)
