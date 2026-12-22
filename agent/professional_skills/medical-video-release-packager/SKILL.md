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

## 开始前

1. 从 `workbench.yaml.series` 读取目标系列的作者与目录，未覆盖的作者继承当前档案；再读取该系列发布目录、目标集 `production_plan.yaml` 和 `visual_delivery_manifest.json`。
2. 确认视觉 manifest 逐镜记录了旁白区间、视觉意图、动作审核和图文一致性审核，且制作输入与已审定旁白、字幕一致。
3. 核对最新源片准入结论和允许区间与当前制作单、构建时间轴一致；停用状态优先于历史可用范围。未审镜头交回导演和视觉QA，不能直接合成后宣称已审。

## 成片合成

执行[连续性SOP第0节](../../../docs/medical-sop/11_解释对应与叙事连续性SOP.md#0-视觉视频的首要原则)：合成器不替导演生成文字课件。第0.4节的基础素材必须真实存在、区间可用；只在已审对象上叠必要标签。生成前用当前画布预排文字，不能等昂贵素材齐备才发现字幕放不下。替代镜头按真实来源、时长和现行合同核对，不降低比例或伪造运动。技术QA前回读形式复核，来源、动作、听感与医学审核分别记录。

质量档按[H3调研策略第4.3节](../../../docs/medical-sop/12_H3调研与制作策略.md#43-区分质量档位)回读实际源片与成片尺寸；共享合成器已支持制作单画布及按基准坐标缩放，608×352和1344×768的实际合成测试通过。当前高血压按用户要求继续608×352，不把画质升级设为内容迭代前置条件。新尺寸仍须检查字幕、品牌、裁切和比例；放大旧源不算高分辨率生成，高质量候选也重新接受视觉审核。

- 最终旁白是主时间轴；只改画面就复用原 WAV/SRT，按制作单显式路径取用，不猜字幕文件名。
- 字幕、Logo 和品牌元素按作者档案在后期确定性叠加；只使用档案指向且已审定的独立资产。
- BGM、相对音量和淡入淡出参数从作者档案的 `audio_mix` 读取；旁白始终是主声道，风险和行动段不抢戏。
- 单集构建与 QA 分别使用 `build_series_videos.py`、`qa_series_videos.py` 的 `--series <series_id> --episode <episode_id>`。唯一合成器为 `scripts/build_episode_video.py`；先做候选时可直接调用它，审核后不重复渲染同一成片。显式覆盖写入构建记录。
- `visual_annotations` 只放必要短标签；字幕仍由 SRT 排版。`brand_character_segments` 非空会关闭全部额外头像，不仅对应区间；无品牌镜头而需关头像时用 `--no-avatar`，不伪造人物段。BGM 与品牌实际参数从档案、CLI 及 `build-manifest.json` 核对，详见配置文档第 7 节。

## 快速检查

交付前按 [解释对应与叙事连续性 SOP](../../../docs/medical-sop/11_解释对应与叙事连续性SOP.md) 回读当前母版的整篇理解路线与切点。解码和动画比例通过不替代解释连续性；确定性图形变化如实登记类别，不冒充生成动画。保留完整听感、医学终审和解释复核各自的状态及方法。

在当前制作单、审核和publish manifest一致指向的母版上执行并回读；先区分正式final与review审看包，不能硬编码旧final路径。

完成后后台核对全时长帧序列与旁白时码：切镜是否承接意义变化，当前画面是否与当前句子同向，字幕是否完整，形式与品牌是否符合作者档案，结尾是否保留行动边界。音轨检查电平、异常静音与ASR差异；必要的编码、画幅、时长和完整解码一起回读。发现问题定位到镜头或时间段，修完核对受影响段及整篇衔接；未做的连续动态/完整听感保留pending，不为质检打开播放器。

明确记录检查方法与范围。逐秒联系表、ASR、音轨电平/差分和播放器结束状态均不能替代完整听感。QA 单集入口保留其他集 JSON 报告，但系列联系表只展示本次选择，不能把它作为全季观看证明。

## 发布包

打包前必须存在绑定当前成片、制作单和实际检查范围的人物构图复核记录；逐镜检查人物完整头部或明确的纯对象构图。发现半头、无头躯干或推近截头时阻止该版本作为已修复交付。共享合成器默认等比缩小并补边，避免隐式居中裁切；补边不能修复源片已经缺失的头部。显式裁切先在源素材完成并审定，所有被引用集同步更换、重新检查和打包，不能只修首次发现的一集。

交付位置与审核状态分开：用户要求的整篇或整季可审看成片统一进入登记的`publish_root`，在说明和manifest中如实标注待确认项，不另建平行的`deliveries`交付入口。放入publish不授予动画门、医学终审或公开发布通过；旧交付先归档，复制实际已审视频并逐字节回查，不为迁移目录重渲染。

去重复修复必须落到母版与发布包：确认生产单和 manifest 引用的是已审新候选，不能把同源裁切或仅下载新素材当完成。新场景可通过单条 `visual_annotations.offset` 避让主体，具体值以成片复看为准。双平台文案按医学信息是否变化决定修改；纯画面替换不强行改稿，但仍核对文案没有依赖旧画面表达。

发布文字只在系列登记的 `release_catalog` 维护。先按[系列SOP第7.1节](../../../docs/medical-sop/04_医学科普视频系列SOP.md#71-单集更新与回读)核对打包器与当前source/Schema匹配；审看包沿登记的已验证更新入口，不能用旧脚本回退新版。下列命令仅用于匹配的正式final合同：

发布前先运行 `audit_audio_freshness --workspace W --output work/audio-freshness.json`；若本轮涉及分段配音或历史丢头字疑点，再运行 `audit_narration_samples --workspace W --output work/narration-samples.json`。它们分别检查下游字节是否同版、源 take 是否逐段完整落在原始 PCM 中；均不替代首词听辨、语气稳定性、完整听感、动画表意或医学终审。发现旧 publish 或中间回执过期时，按当前项目真实依赖顺序重新执行 retime、build、mix、render、package，回读后再发布。

```bash
python3 scripts/build_release_packages.py --series <series_id>
python3 scripts/build_release_packages.py --series <series_id> --check
```

上述命令处理整季，没有 `--episode`。只改一集时按SOP第7.1节选匹配入口；符合上述正式合同才复用示例公开函数，限定目标集及系列索引；未完成篇目导致整季 check 失败，不代表本集失败。正式final的SHA256字段按既有接口合同保留；日常审看包不新增哈希。复制字节、元数据、文案全文、字幕和下游记录按SOP第7.1节回读；只改画面时以新旧成片整段解码音轨比较证明声轨未变，不能只看WAV路径。文案语义按 [内容文档第 7.1 节](../../../docs/medical-sop/01_医学科普内容生产.md#71-小红书与微信视频号文案同步)；只改文案不渲染视频。

已通过动画门的每篇必须在登记的 `<publish_root>/<集号_标题>/` 包含真实文件：

```text
video.mp4
小红书文案.txt
微信视频号文案.txt
发布交付包.md
```

没有合格动画的篇目先交付文案和状态说明，等成片准备好再补视频；不从 animatic 冒充正式成片。每篇目录保留一个真实 `video.mp4`、两个独立 UTF-8 TXT 和一份交付说明，方便用户直接压缩转存。

纸剧场使用 paper_project mix/build/render/package；旧制作单仍用对应原包器。preflight-workbench 同时接受 project.json，回读当前母版与交付字节；审看记录必须绑定当前视频，pending 不变成发布批准。 具体命令见[单集工具与局部返修](../../../docs/medical-sop/20_纸剧场单集工具与局部返修.md)。

## 全季交付回读

全季打包时逐集读取当前制作单、`out/current.json`、内部交付 manifest 和 publish 视频；代码纸剧场的母版必须是 `out/current.json` 实际指向的文件，`--delivery` 传内部 `deliveries/<series>/<episode>/manifest.json` 文件。预检返回 `passed` 只表示当前性、引用和字节一致，不能把待审的连续动态、完整听感或医学状态写成通过。

用户每集目录直接保留唯一最新版视频、封面、字幕和文案。被替换的交付移到工作台 `archive/deliveries/<series>/<episode>/<revision>/`，文档生成器从真实目录读取归档，不使用全季固定归档路径。发布清单、观看索引、SHA-256 清单和平台文案生成后必须回读；标题已有问号或感叹号时不要追加重复句号。具体方法见[全季交付回读与经验沉淀](../../../docs/medical-sop/25_全季交付回读与经验沉淀.md)。

## 面向用户的单一最新版交付

`publish/<系列展示名>/` 是唯一面向用户的交付目录：首页/观看页和各集成片。每集直接放 `video.mp4`、`封面.jpg`（可用时）、字幕、两平台 TXT 和简明交付说明；不放 `current/`、日期/版本子目录、旧版、源码、旁白 WAV、Score、预览或 QA。用户无需在版本间挑选。交付位置不改变原有动态、听感、医学或上传状态。

过程按 OPL 已声明的 Stage 拆分输入、输出与 owner。自然语言交接引用实际内容、工程和审查材料，保存在 `deliveries/<series>/stages/<stage_id>/`；推荐位置用于找材料，不是阻断字段门。精确交付 manifest 位于 `deliveries/<series>/<episode>/manifest.json`，用户最新版指针仍由 `deliveries/<series>/<episode>.json` 记录。旧包完整移到 `archive/deliveries/<series>/<episode>/<revision>/`，再安装新包并回读；不在 publish 留旧入口或归档链接。

代码动画用 `paper_project package` 默认替换本集唯一最新版并在交付目录外保留旧包；`--output` 只用于交付目录外的过程导出。旧多版本纸剧场包可运行 `scripts/organize_delivery.py --workspace <工作区> --series <系列>`，只按精确指针整理，不猜最大版本、不重渲染、不升级审核状态。Stage 职责与交付结构见工作台目录规范。

## 主题与集名交付

用户交付采用系列展示名和“集号_标题”目录，英文 series_id/episode_id 留在内容、制作、Stage 交接和内部 manifest。系列规划时登记 delivery.display_name，首次交付登记 delivery.episode_dirs；已交付名称固定，正文或标题修订不自动改路径。总入口为 publish/观看与发布.html，各系列统一观看页与全季文案合集，不以制作批次、日期或版本组织用户目录。

单集包器共享 delivery_layout.locations，更换后保持同一用户目录并刷新导航。publish_catalog 负责实际导航、只读链接检查和显式可恢复迁移；旧版与批次入口归 archive，指针和审看记录归 deliveries。缺少名字或导航仍保留有效候选与诊断，不升级审核状态，也不重编码未变媒体。方法见[用户交付目录与导航](../../../docs/medical-sop/30_用户交付目录与导航SOP.md)。

## 交付后存储封存与生命周期收尾

- 每次 `delivery_layout.install()` 在原子切换指针后，自动将移入 `archive/deliveries/` 的旧备份 WAV 经双向 SHA-256 校验转为无损 FLAC，并按 `delivery_policy.archive_keep_latest`（默认每集最新 `1` 份）自动裁剪超龄旧备份。
- 单集交付回读确认 `out/current.json` 与 `publish/.../video.mp4` 字节一致后，执行 `paper_project seal --apply` 转入定稿封存态（清理已定稿 `mix-history` 与无引用重图 `qa/`、无损 FLAC 归档混音与分段、库素材与成品副本写入 `storage-hydration.json` 脱水；后续任意编辑/构建/`revise` 会自动解冻还原）。未与 `publish/` 同步的在制集会被自动跳过保护。
- 系列或批次交付结案时，运行 `project_lifecycle optimize --apply`（一键串行执行断链与常规清理、退役修订谱系归档退场、批量定稿封存、APFS CoW 物理块去重及可选 `--include-work-prune`）并运行 `plan_workspace_retention check` 确认 `status == "clean"`。规范见[媒体文件生命周期与存储治理规范](../../../docs/medical-sop/50_媒体文件生命周期与存储治理规范.md)。
- 浏览器 CDP 无人值守上架、链式排队与存量原帖替换：外层绑定防休眠守护进程（如 `caffeinate -dimsu`），保持锁屏防遮挡自愈机制（归正可见性、自愈 `rAF` 看门狗、遮挡态瞬时关窗 CSS 与小尺寸截图合成帧泵）与批次前单窗口可视区整备，**严禁凭锁屏预检 0 次尝试退机、锁屏期严禁重启浏览器主进程或调 `Finder` AppleEvent**；发布、编辑、`repair-cover` 与回读全程强制 `foreground` 前台活动标签页；小红书短标题硬限 `<= 20` 字符并在打包入列前与全量历史台账+在途清单完成 0 撞名去重；混合队列遵循单写者「先存量原帖替换（0 新帖）、后授权新系列首发」顺序，上游波次运行或跨日配额等待期采用只读轮询上游 `publish-acceptance.json` 与目标台账数的轻量链式守卫衔接下一波（零抢锁），状态采集优先识别活跃 `publish_*.py` 执行器以将日配额等待（`-14000`）准确汇报为 `paused` 而非卡死。规范见[制作与交付运维 SOP](../../../docs/delivery-sop.md)。

## 同语种字幕 100% 逐字逐词同源门禁

- 交付与预检强制执行 `audit_timed_cues_and_srt_verbatim`（已内置于 `first_draft_preflight.py`、`audit-episode`、`audit_delivery_compliance` 与 `emit-vault-bundle`）：核验编译态 `score.json#cues` 与 `subtitles.srt` 同 `narration.json` 配音正文 100% 逐字逐词一致（仅粤语 `language: "yue"` 及显式 `allow_non_verbatim_cues: true` 风控合规替换豁免）。
