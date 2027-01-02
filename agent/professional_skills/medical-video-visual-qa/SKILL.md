---
name: medical-video-visual-qa
description: Review generated video candidates and completed medical explainers for motion, identity, coherence, readability, and patient-safe meaning.
metadata:
  short-description: 医学视频视觉质检
---

# 医学视频视觉质检

先用 `interaction_source` 和 `preview.json` 找到镜号、接触点和最大遮挡。到实际画面看动作全程、翻页后可读文字、急症切入和邻镜。把新发现与验证范围回写单集经验卡。 [初稿前置检查](../../../docs/medical-sop/45_初稿质量经验与前置检查.md#历史返修回流到新集初稿)。

同时消费[初稿动态表现与跨镜状态规范](../../../docs/medical-sop/51_初稿动态表现与跨镜状态规范.md)对应的预览产物：`cut-pairs.jpg`（逐处内切点 `N-1 / N` 精确配对帧，查提前清空、跳切与遮罩回归）、`mobile-360.jpg`（真实 360px 手机阅读宽与缩放后真实字号）、`preview.json` 的 `poster_frame`（`poster_frame_blank_risk` 查首帧空屏）、`motion_profiles`（`possible_static_shot` / `possible_motion_dead_time` / `possible_rushed_ending` 同时查空转死区与落位即切）、`font_observations`（按字体资源 -> 360px 层级 -> 内容适配三层排障）及 `audit_motion.py` 的镜尾保护带/开镜空等/均等节奏定位；核对修改定格帧与后镜重现帧无状态回滚，必答“冷眼审片三问”（哪段走神/哪里像 PPT/最弱一镜）；局部改动涉及动作相位或音频偏移时不得继承旧同步或切点结论。

在正式编码的原尺寸和手机宽查看急症镜头切入帧，确认触发条件与对应行动同屏可读，急救号码和阈值按实际字形核对。纸件分叠和折页翻面要看动作中间与落定帧，文字只在所属纸面完整可辨时显示。分别落桌的道具若轮廓相切，确认承托关系是否符合导演意图。 固定竖件以实际可见底边贴合台面。结合接触近景和手机宽全景，复核透明留边、投影与承托是否一致。

## 按需参考手册（Progressive Disclosure）

以下详细规程已无损拆分至 `references/`，按当前任务阶段按需读取：

- [核心工作流与基线要求](references/00-core-workflow.md) (7.2 KB)
- [模块化镜头审片](references/01-section.md) (8.4 KB)
- [候选观看法](references/02-section.md) (2.0 KB)
- [成片观看法](references/03-section.md) (2.9 KB)
- [记录与交接](references/04-section.md) (8.1 KB)
- [四层问题根因路由与视觉 QA 复核](references/05-section.md) (3.0 KB)
- [2026-12 v2 初稿反 PPT 硬门禁与自由 Canvas2D 标准](references/06-2026-12-v2-ppt-canvas2d.md) (0.9 KB)
- [同语种字幕 100% 逐字逐词同源门禁](references/07-section.md) (0.4 KB)
