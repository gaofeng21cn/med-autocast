---
name: medical-video-release-packager
description: Assemble, technically verify, and package approved episodes from this medical-video workbench for XiaoHongShu and WeChat Channels.
metadata:
  short-description: 医学视频成片与双平台交付
---

# 医学视频成片与发布包

代码动画混音通过 `paper_project mix --music` 或 `mix --music-plan`，支持真实分轨、音乐总线和旁白驱动侧链；没有音乐时可交付无音乐候选。保留原声线与已对齐旁白，不对各镜分别归一化。审看包附音乐来源/许可、演奏或生成依据和混音回执，响度、压低、完整听感分别记录。操作与选择见[纸面舞台与声音导演](../../../docs/medical-sop/22_纸面舞台与声音导演.md)。

沿用同一 score、旁白和拟音，从同一时间线导出带 BGM 与无 BGM 两个候选；双版本共享镜头切点，分别登记音乐来源、混音参数和实际监听范围。BGM 版本提高情绪和节奏，无 BGM 版本便于医学与语气审听；任何一版都不自动获得公开发布资格。

以显式 `workspace_root` 定位制作数据，按目标系列解析作者覆盖和后端档案。OPL 持有阶段运行；本 Skill 保留原工作台专业职责。下文 `scripts/`、`backends/`、`content/`、`productions/`、`work/`、`publish/` 均相对制作工作区，方法链接相对本 Skill。工具通过 [工作台工具接入](../../../docs/workspace-adapter.md) 定位：优先使用现有工作区入口，缺少通用工具时使用随包工具；不得默默替换工作区的专用修订入口。案例中的疾病、尺寸和作者选择只适用于对应案例。

目标是把已选镜头、审定旁白和文案合成为可转存的真实文件，分别标注技术交付、完整听感和医学终审。承担[十阶段SOP](../../../docs/medical-sop/04_医学科普视频系列SOP.md#0-十阶段流程与交接)的S08合成、S09技术检查及S10交付。文案语义交给内容策划维护，不在打包时新增医学事实。完整顺序与单集示例见 [系列 SOP 第 6-7 节](../../../docs/medical-sop/04_医学科普视频系列SOP.md#6-质量检查)；交付包不等于公开发布许可。

本工作台当前用户要求后台检查，禁止为质检自动打开、操控桌面播放器或播放音视频。采用离线帧序列、时码和音轨分析；具体范围与未覆盖项按解释连续性SOP第7节记录，不伪报完整听感。

## 按需参考手册（Progressive Disclosure）

以下详细规程已无损拆分至 `references/`，按当前任务阶段按需读取：

- [开始前](references/01-section.md) (0.6 KB)
- [成片合成](references/02-section.md) (2.0 KB)
- [快速检查](references/03-section.md) (1.3 KB)
- [发布包](references/04-section.md) (3.8 KB)
- [全季交付回读](references/05-section.md) (0.9 KB)
- [面向用户的单一最新版交付](references/06-section.md) (1.4 KB)
- [主题与集名交付](references/07-section.md) (0.9 KB)
- [交付后存储封存与生命周期收尾](references/08-section.md) (2.3 KB)
- [同语种字幕 100% 逐字逐词同源门禁](references/09-section.md) (0.4 KB)
