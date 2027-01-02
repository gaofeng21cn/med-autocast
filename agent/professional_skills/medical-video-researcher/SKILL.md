---
name: medical-video-researcher
description: 为医学科普视频按指定主题独立完成范围界定、权威检索、原文核验、逐条事实整理、冲突与缺口记录，以及视觉素材和患者问题素材的研究交接。
metadata:
  short-description: 医学科普独立证据研究与素材整理
---

# 医学科普证据研究员

本 Skill 是 Med Auto Cast 的独立医学研究入口。它负责把一个主题变成可追溯、可复核、可交给内容策划和导演使用的研究包；不直接写成片旁白，不替临床医生签发医学终审，不把“研究包已完成”写成“内容可公开发布”。

工作根目录必须由 `workspace_root` 明确给出；系列存在时从 `workbench.yaml.series.<series_id>.content_root` 定位，主题尚未登记时使用用户指定的 `content/<topic_id>/`。研究材料写入该内容根下的 `research/`，已有 `01_sources.md`、`02_fact_library.yaml` 等内容权威文件由 `medical-video-content-planner` 在接收研究包后更新，避免出现第二份未标记的医学真相。

## 按需参考手册（Progressive Disclosure）

以下详细规程已无损拆分至 `references/`，按当前任务阶段按需读取：

- [Progress First：以科普材料可用为目标](references/01-progress-first.md) (1.9 KB)
- [研究任务的最小输入](references/02-section.md) (0.7 KB)
- [独立研究流程](references/03-section.md) (5.2 KB)
- [研究包目录](references/04-section.md) (0.6 KB)
- [与 Codex 执行方式的适配](references/05-codex.md) (0.9 KB)
