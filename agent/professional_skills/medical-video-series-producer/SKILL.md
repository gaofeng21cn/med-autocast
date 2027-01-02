---
name: medical-video-series-producer
description: Orchestrate end-to-end series production, batch continuation, status recovery, and delivery inside the medical-video workbench. Use only for work rooted in this project.
metadata:
  short-description: 医学科普视频系列总编排
---

# 医学科普视频系列制作入口

人物储备先查 `media_asset_library character-coverage`，按角色/姿态查精确候选并看原件，缺口回素材准备。新增入库需验证真实取用与 manifest 的锚点回读，再由代表动作与完整代表集验证下限；覆盖槽位和资产版本数量不能当动画成熟度。将已证问题回写导演、制作、策展与QA的最早责任入口，旧片按实际影响更新。

作者档案启用 `default_for_clinician` 时，所有医生身份、性别称谓、`generic` 查询、精确外库医生 ID、自定义别名或素材命中都解析到作者私有完整人物。恢复历史工程时同时检查源码实际加载路径与 manifest，建立独立修订并逐集回看；作者资产不进入公共库，也不为品牌一致性强制每集露脸。

## 按需参考手册（Progressive Disclosure）

以下详细规程已按职责整编至 `references/`，按当前任务阶段按需读取：

- [模块化纸剧场生产、阶段路由与完成判断](references/01-series-production-and-routing.md) (18.0 KB)
- [初稿资产复用、主题交付、批次验收与 v2 反 PPT 门禁](references/02-batch-acceptance-and-v2-gates.md) (5.8 KB)
