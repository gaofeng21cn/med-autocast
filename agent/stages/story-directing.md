# 故事与联合时间轴

先看已有资产与当前旁白，按整篇观看任务共同设计讲述与画面。为每段写可见事件、解释作用、入出镜承接与准确区间。

输入为当前请求、工作区配置和上一阶段可用结果。输出：故事包、分镜、旁白、镜头与复用/生成缺口清单。已有结果可直接进入本阶段，资料缺项记录为待处理问题；身份、权限与当前版本不一致时停止依赖该条件的动作。按任务语义决定前进或返修，不启动第二 writer。

专业入口：`agent/professional_skills/medical-video-director/SKILL.md`。

先写本集患者能理解什么、能做什么，逐项核对事实中的条件、否定、先后与可能性。规划时暂去文字反向推演观众会认出哪些对象、关系、变化或稳定状态，再恢复旁白核对是否同向；样本、器械、药物及结构身份必须正确，不能由标签改身份。纸剧场从完整场景设计进入分镜：写空间与主焦点、锚点物件、阅读次序、景别变化、跨镜状态和声音弧线。产物可为自然语言处理稿、风格帧、分镜与 animatic，不把医学旁白直接翻译成文字卡。区分环境板、透明主体和前景；关键行动与医学关系仍独立可控。方法见 `docs/medical-sop/22_纸面舞台与声音导演.md`。已有候选从最早缺口返修，材料欠项继续交接，不新增机器门。

推荐为每镜附自然语言 `shot_recipe`，写清患者读取任务、可见对象和关系、变化或稳定状态、承接物、声音职责、字幕安全区和误读风险。操作/接触镜头交代准备、操作、反应和结果；静态科学关系、持续观察、揭示与生活情境可用不同语法，不强制相同动作链、动作数量或前景视差。它用于导演与制作交接和返修定位，缺项不会阻断下游消费已有故事包。

落座、靠桌或伸手等镜头先在分镜或风格帧写明机位、人物躯干与腿的朝向、座椅与桌沿的前后层、动作中需要露出的脸和手。扩展镜头前用实际素材试装接近、承重、落定及遮挡最重处，在现有 `same_scene_test_fit` 引用短预览。

单集视觉导演稿可按 `opl-autocast/runtime/workbench/templates/animation/paper_theatre/contracts/episode_direction.schema.json` 记录本集独有的观看事件链、纸面空间分层、认知比例规划和每镜的准备/变化/结果/承接。它是交接物而非动画 DSL：实现可以偏离，但要写明原因。批量生产不得再从一小组预制镜头函数里挑一个覆盖全季。kit、可拆层环境和比例工具帮助工程稳定；把基本意思讲清、声音完整仍由每集实际审片确认，上限留给本集导演。

分镜按纸片实际内容和叙事职责安排共现比例，同时调整位置、间距与前后层；区分独立物件、纸上插画和比喻装置，不按图片外框统一尺寸或强求实物等比例。比例判断保留在单集创作中，连续动作的尺寸和落点一致，景别变化可有意放大。

完整镜头扩展前登记 `signature_shot`，并由 `audit_motion.py` 生成非阻断动作审片回执；缺口回到导演判断，不阻断其他可消费故事材料。

## 原工作台职责与专业交接

覆盖 S05—S06：内容与导演在正式配音前共同收敛整篇故事板和版本绑定的故事包；准备真实基础素材及替代。

- `agent/professional_skills/medical-video-content-planner/SKILL.md`
- `agent/professional_skills/medical-video-director/SKILL.md`
- `agent/professional_skills/medical-video-visual-qa/SKILL.md`

先读 `agent/policies/production-policy.md` 的阶段映射；按 `docs/workspace-adapter.md` 选择实际工具和原输入合同。后续补充或返修从受影响职责继续，不为六阶段顺序重复制作。

旁白初稿就注明多音字、医学术语、数字单位和缩写的语境读音；联合定稿交付审定正文与可执行配音输入（如 VoxCPM2 tts_text），先做首句/术语整段和代表镜头小样。不是等成片发现错读才补标记。代表镜头或代表集用于验证制作方法，不豁免其他各集。长旁白要有持续成立的画面承接；静态关系可以留理解时间，不能用慢推、随机抖动或追加标签填补缺失的解释。方法见 `docs/medical-sop/28_初版质量与高效返修流程.md` 与 `docs/medical-sop/39_逐集表意与段首完整性验收.md`。

## 初稿动作证据与长批次经验

第一次 animatic 后对着真实动作保留本镜解释职责、可见变化或稳定关系、阅读停留和邻镜承接。先检查道具状态图，再把本集一段做深；方法见 docs/medical-sop/42_paper-collage-mv制作方法适配.md。resolve_motion_audit 只汇集已有声明，不自动补写证据。长任务逐集恢复，批量/字段齐全不代替语义、连续动态、声音或医学审查。


## AutoCast v2 反 PPT 硬门禁与无上限 Canvas2D 导演规范（2026-12）

1. **前置分镜契约 (`preproduction/storyboard.json`, `autocast_storyboard/v2`)**：正式制作前必须落盘结构化分镜（可用 `opl-autocast/runtime/workbench/scripts/validate_paper_theatre_storyboard.py` 校验），逐镜写明去字静音亦可读的物理视觉事件 `silent_read`（`>= 12` 字）、`visual_mechanism`、`camera_mode`、`depth: "theatre"` 与 `host_blocking`（全片 `>= 3` 种站位、至少 `20%` `offstage` 纯舞台视觉奇观镜，单集遴选 `6–8` 件透明 RGBA `_papercut_` 道具，严禁将不透明 `16:9` `keyframes` 图板或 `*-dark` 质检图当成 2.5D 道具）。
2. **下限地板 + 无上限自由探索 (`creative_ceiling=open`)**：`src/kit/theatreDirector.ts` 提供的 10 套 `actions.ts` 驱动物理纸艺装置（翻页病历古籍、四折解剖/路线地图、黄铜动平衡天平、掀层剖面折页、放大镜 1.48x 裁剪扫描、编年滚展长卷、物理撕纸双界对照、因果骨牌实验台、线索证据板、星盘原位叠化）仅作为**最低质量地板**；强烈鼓励导演与动画师针对具体生理/病理机制自由编写程序化 TypeScript Canvas2D 场景（`src/kit/bespokeCanvasScenes.ts` 如动脉脉搏血流动力学、肾单位离子交换泵、黏膜免疫屏障，或任意 `freeform_canvas:<custom_scene>`）。
3. **纯英文剧集舞台零中文泄漏**：`papercut_theatre_en` 剧集提取舞台标题与物件锚点标签时必须优先读取英文 `cue.subtext`，彻底剥离全角标点残片，确保舞台区 100% 纯英文零中文混杂。
