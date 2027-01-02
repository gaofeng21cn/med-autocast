# 医学视频资产库与初稿前置质量 SOP

## 目标

把系列制作中反复出现的素材、动作、配乐和初稿问题沉淀为可检索的通用能力，提高第一版的视觉、声音和交付下限；库只负责发现、保管和复用，不替代导演、配音审听或医学终审。

## 目录职责

| 位置 | 职责 | 是否面向用户发布 |
| --- | --- | --- |
| `assets/paper-theatre/`、`assets/keyframes/` | 当前工作台的本地缓存、兼容入口和看图索引 | 否 |
| `/path/to/mac-media-assets/` | 跨工作区统一资产库，保存载荷、manifest、来源、版本和 Review 边界 | 否 |
| `productions/`、`work/`、`deliveries/` | 单集工程、Stage 交接、审看和过程回执 | 否 |
| `publish/<series>/` | 每集唯一最新版视频、字幕、封面和发布文案 | 是 |

外挂库是独立 repo，MAC 通过 `workbench.yaml.asset_library` 读取路径和工具；不把真实医学素材复制进 Skill 源码，也不把品牌、人物和声线写死进通用资产库。

## 新系列与新集顺序

1. 读取作者/医生与声线基线，再明确患者任务、事实边界和系列故事线。
2. 查询资产库并实际看图，人物先查 `character-coverage` 与角色/姿态，登记用途、content bounds、透明度、连接点、来源/许可、复用范围和质量债；缺姿态先补同一母版的完整人物。具体见[人物与尺度契约](44_人物素材与画面尺度契约.md)。
3. 先写视觉处理稿和每镜事件链，再做一张代表风格帧、一段连续动作和一集完整 animatic；代表镜头解决技法，代表集解决叙事、节奏和声音。
4. 按认知比例和画面重量安排纸件，不按图片外框统一缩放。环境是纸景，透明主体承担事件，固定件、接触阴影和前景遮挡承担纸剧场的物理关系。
5. 旁白稿保存正文、`tts_text`、语境多音字/术语读音、数字单位和停顿。先试听首句和高风险术语完整声段，再批量制作；有授权声线优先本地 VoxCPM2，Edge TTS 只作备用。
6. 在真实纸景上排字幕，做去文字审片；隐藏文字后主要对象、关系变化和结果仍应成立。删除只服务文字的大色块、色带和线段。
7. 用同一套 `paper_project build -> preview -> render` 生成预览和正式视频，检查精确零秒、切入、接触、停留、切出、字幕、BGM 和拟音；变更后重新生成受影响证据。
8. 交付后把有复用价值的纸件、组件、动作源码、BGM 原声/分轨/工程和失败原因同步到外挂库，保留旧 revision 与 SHA-256。

## 复用素材在生成前就设计

按故事动作拆部件，先决定整体后景、完整结构图、独立物件和分别运动的部件。不要把静态关键帧或多物件合图当成可操作素材；药瓶与瓶盖、血糖仪与试纸等分别准备并登记接触点、内容边界、朝向及装配意图。独立分层用 `asset_bundle` 保管，取用会完整复制并逐件写入单集 manifest。

入库前检查真实alpha和浅/深/彩底合成，再做装配/动作小样。伪棋盘、外围光晕、缺失的被遮挡内容、无法承担预定动作的合图先处理/重新准备；不能用底板遮盖。没有明确复用能力的版本退出默认推荐，只保留恢复与拒用证据。完整后景与医学整图仍可按其整体用途复用，不宣称内部结构可以分别移动。

外挂库的 `mac-media-assets/docs/asset-coverage.md` 持有分类储备与缺口，`mac-media-assets/docs/README.md` 持有可复用清单；导演按配置返回的库路径读取。公开库只收录当前可复用元素，按精确版本清理不能复用或被替代的原件；过程参考留在制作工作区。缺库/缺材时继续新创，文件完整性与来源保护不成为创意或Stage启动的硬门。

## 初稿 Review 记录

每集记录以下证据，但不把表单变成阻断门：资产实际查看范围；代表镜头/代表集 animatic；首句和高风险术语声段；去文字审片；字幕真实背景帧；音频无 BGM 与最终混音；机器文件与哈希校验。缺项保留候选和质量债，继续不依赖该缺口的 Stage；被拒绝医学素材和错读音频不得进入有效渲染。

## 资产状态与边界

`reference_only` 只能参考构图；`review_candidate` 可进入标注的候选镜头；`approved_direct_use` 只表示原件在登记范围内可直接取用。三者都不自动代表连续动作、完整听感、医学批准或公开发布。静态关键帧永远不冒充透明运动素材，BGM 分轨永远不冒充已混旁白成片。

## 常用命令

```sh
python3 /path/to/mac-media-assets/tools/query_assets.py --query 纸景
python3 opl-autocast/runtime/workbench/scripts/media_asset_library.py character-coverage --workspace .
python3 opl-autocast/runtime/workbench/scripts/media_asset_library.py query --workspace . --character-role 老年男性 --pose walk
python3 /path/to/mac-media-assets/tools/sync_from_workbench.py \
  --workspace /path/to/workbench \
  --root /path/to/mac-media-assets
python3 /path/to/mac-media-assets/tools/verify_catalog.py
```

校验只证明登记、文件存在和 SHA-256 一致；资产库不可用时继续 Progress First，记录诊断和质量债，不静默声称资产或成片通过。

新素材入库后真实 `use` 到独立小样工程，回读本集 manifest 的 bounds 与 registration，以及取用回执 `registration_readback`。版本能重建、实际载荷可读、连接点已复制三项都成立后，才说明管理与调用链可用；原件、组合、连续动作、声音和当前镜头分别复核。更新公开包前重建内容锁并校验，避免新增素材只在源码目录可见。


独立公开资产库随标准 MAC 软件包安装自动安装；工作台 setup 优先发现已安装库，已有本地库不覆盖，离线或无合适素材时保留诊断并继续新创。导演先 query 并看原件，制作 use 复制精确版本后重新审查当前镜头；不设复用率。实际命令及载体安装边界见 [独立库接入](../media-assets-integration.md)。

分类、中文发现、可重组装配与事件取用见 [资产发现与可重组事件 SOP](32_资产发现与可重组事件SOP.md)。按对象、动作和叙事用途查库，先看小样；部件几何随版本独立记录，集合欠项不阻断其他工作。
