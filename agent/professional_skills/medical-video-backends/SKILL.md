---
name: medical-video-backends
description: Select, invoke, and verify registered local and LAN video or narration backends for this medical-video workbench.
metadata:
  short-description: 医学视频后端运行
---

# 医学视频后端运行

以显式 `workspace_root` 定位制作数据，按目标系列解析作者覆盖和后端档案。OPL 持有阶段运行；本 Skill 保留原工作台专业职责。下文 `scripts/`、`backends/`、`content/`、`productions/`、`work/`、`publish/` 均相对制作工作区，方法链接相对本 Skill。工具通过 [工作台工具接入](../../../docs/workspace-adapter.md) 定位：优先使用现有工作区入口，缺少通用工具时使用随包工具；不得默默替换工作区的专用修订入口。案例中的疾病、尺寸和作者选择只适用于对应案例。

这个 Skill 负责从部署档案登记的媒体后端中选择路径、提交任务，并把结果验收到可交给剪辑和视觉 QA 的程度。生产前先读取作者/医生基线，确认参考音频和表达方向。新视频默认走 JavaScript/SVG/Canvas 动画与手绘拼贴；其他视频生成能力，包括远端、本地和 MLX ComfyUI 路线，只有部署档案显式登记、状态可用并在制作单明确选择时才调用。先查已审关键帧与插图库，图像缺口由调用方会话提供 ImageGen 或使用授权网上素材补齐；MAC 记录调用方回执、提示和审核结果，不路由或校验调用方的语言模型与图像模型。有授权参考声线时按作者档案调用唯一生产后端 **Breeze TTS 2 (`breeze_tts_2`, `voice_engine = 3.0.0`)**。按[十阶段SOP](../../../docs/medical-sop/04_医学科普视频系列SOP.md#0-十阶段流程与交接)，S06仅按需确认能力和具体替代，S07接收已审故事包/生成计划并产出实际媒体与回执；选题、故事设计或文档更新不触发模型调用。

始终先读 `workbench.yaml` 的 `active_profiles.media_backends`、`backends/config/media_backends.yaml` 和 `docs/05_多后端本地与远程运行.md`。能力目录定义已接入的运行能力，部署档案定义当前可调用的实例与默认选择。实际生产再读 `docs/06_媒体后端运行SOP.md`；只有诊断当前机器或复核性能时才读 `docs/local/`。

## 按需参考手册（Progressive Disclosure）

以下详细规程已无损拆分至 `references/`，按当前任务阶段按需读取：

- [首次环境准备](references/01-section.md) (0.6 KB)
- [选择方法](references/02-section.md) (1.8 KB)
- [实际运行](references/03-section.md) (2.1 KB)
- [生成视频经验](references/04-section.md) (2.5 KB)
- [交接](references/05-section.md) (4.4 KB)
