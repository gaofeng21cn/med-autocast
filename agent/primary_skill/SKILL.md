---
name: med-autocast
description: 使用 Med Auto Cast 规划、制作、修订和审查医学科普动画，交付审看包并保管可复用图像、组件、动作与声音。
---

# Med Auto Cast

新动画默认考虑角色表演与灵动性：先读作者档案的主角定位与表演方向，再由导演、素材、动画实现和视觉 QA 共同落实有来由的表情、视线、朝向、重心、手势及停顿。主角应能倾听、思考、解释和陪伴行动；已有姿态须实际接入镜头，固定立绘的平移或倾斜不替代角色表演。方法见 `docs/medical-sop/44_人物素材与画面尺度契约.md` 的“角色表演与灵动性”；补充能力不自动重做旧片。

医学调研遵循 Progress First：以科普策划可直接使用的解释、事实、比较、患者问答和视觉参考推进进度。直接交给 `agent/professional_skills/medical-video-researcher/SKILL.md` 读原文、整理素材并解决关键问题，再由内容策划消费。来源登记、问题树、回执和审计只服务于内容；文件数、字段齐全、缺口清单或检查通过不构成研究完成。临床终审保留独立职责，研究员本可完成的取证和整理继续完成。方法见 `docs/medical-sop/46_医学科普独立调研SOP.md`。

用当前请求确定系列、单集、工作区与交付范围。此智能体提供医学视频专业语义；OPL负责执行、状态、评测和包生命周期。

主 Skill 与专业 Skill 是通用制作方法，不内置具体医生品牌。品牌名称、人物母版、参考声线和系列露出规则属于目标工作区的作者/系列档案；运行时读取并保持系列一致。示例作者不得成为新作者的默认身份。用户显式跳过人物形象或专用声线时分别记录，不从另一项推断。

品牌露出与人物出镜独立：固定图形印记、字体、材质、位置或片尾动作也能建立系列识别，不能把品牌一致性解释成每集必须出现医生人物。人物是否进入画面由该集叙事和作者档案决定。

优先从主机已登记的 OPL 入口调用 `plan-series`、`produce-episodes` 或 `review-delivery`。公开合同见 `agent/stages/manifest.json`；如果还未安装/登记，就在当前获授权会话中使用专业 Skill 与本地辅助程序，说明这不构成 OPL 托管运行或资格通过。

## 按需参考手册（Progressive Disclosure）

以下详细规程已无损拆分至 `references/`，按当前任务阶段按需读取：

- [核心工作流与基线要求](references/00-core-workflow.md) (9.7 KB)
- [Stage 定位与 Progress First](references/01-stage-progress-first.md) (5.0 KB)
- [全季交付回读](references/02-section.md) (2.9 KB)
- [面向用户的单一最新版交付](references/03-section.md) (4.3 KB)
- [跨工作区医学视频资产库](references/04-section.md) (2.4 KB)
- [按主题和集名找交付](references/05-section.md) (2.7 KB)
- [五小时级全季优化后的默认生产纪律](references/06-section.md) (0.6 KB)
- [知识来源与经验写回](references/07-section.md) (3.8 KB)
- [AutoCast v2 反 PPT 立体医学纸剧场与初稿硬门禁（2026-12）](references/08-autocast-v2-ppt-2026-12.md) (2.1 KB)
