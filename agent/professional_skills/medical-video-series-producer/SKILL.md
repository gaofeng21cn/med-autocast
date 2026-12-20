---
name: medical-video-series-producer
description: Orchestrate end-to-end series production, batch continuation, status recovery, and delivery inside the medical-video workbench. Use only for work rooted in this project.
metadata:
  short-description: 医学科普视频系列总编排
---

# 医学科普视频系列制作入口

人物储备先查 `media_asset_library character-coverage`，按角色/姿态查精确候选并看原件，缺口回素材准备。新增入库需验证真实取用与 manifest 的锚点回读，再由代表动作与完整代表集验证下限；覆盖槽位和资产版本数量不能当动画成熟度。将已证问题回写导演、制作、策展与QA的最早责任入口，旧片按实际影响更新。

作者档案启用 `default_for_clinician` 时，所有医生身份、性别称谓、`generic` 查询、精确外库医生 ID、自定义别名或素材命中都解析到作者私有完整人物。恢复历史工程时同时检查源码实际加载路径与 manifest，建立独立修订并逐集回看；作者资产不进入公共库，也不为品牌一致性强制每集露脸。

## 模块化纸剧场生产

独立重制从本集最新可核实的产物恢复。先验证本集最难的可见事件和邻镜，输入稳定后复用未变声音与素材，再完成工程核验、正式编码和逐集审看。已有精确版本的审看材料时只补实际缺口。将可交审成果与完整动态、听感和医生审核分别记账，使待外部审核的单集可以交接，下一集继续独立制作。详见 [初版质量与高效返修](../../../runtime/workbench/docs/28_初版质量与高效返修流程.md)。

本集分镜、导演意图、构建输入和审看成片一致后，立即完成工作台交付与约定设备回读，再推进下一集。完整动态、完整听感、素材终审、医生审核和公开发布资格单独保留当前状态，不为等待外部审核暂停其他单集。具体返修绑定收到意见时的当前版本，只更新受影响的素材、镜头、声音和下游交付；保留本集独立导演和动作设计，不把排期变成镜头模板。

系列任务先从当前登记和真实指针列出精确单集集合，排期可以批量，审片与返修逐集独立。每集记录对象/关系/结果的反向读图、实际动态窗口、段首与接缝、最终 mix/MP4 及修后复核范围；没有问题的集也留下实际覆盖依据。代表集、批处理成功、评分或哈希不豁免其余单集。技术制作、基本表意、声音完整、动态、医学与上传分别记录。Progress First 允许候选、诊断与独立工作继续，但已知表意或声音缺陷不得记 passed/ready 或混入用户最新版。详见[逐集表意与段首完整性验收](../../../runtime/workbench/docs/39_逐集表意与段首完整性验收.md)。

系列与单集进入导演前先按[人物素材与画面尺度契约](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md)核对角色覆盖：患者、家属、医生的身份和动作，儿童、老人、孕妇的年龄/身体状态，以及站、坐、行走、卧、伸手和接取姿态。缺人物先准备完整素材包；故事、分镜和镜头数量可以按完整素材后的最佳表达重写，不为旧代码保留劣质人物关系。用 `scripts/first_draft_preflight.py` 核对各集素材与标定记录，再从预览核对人物比例。

整季排期使用 `scripts/build_episode_review_queue.py --workspace <工作台>` 从当前登记生成逐集证据队列；随后分批运行音频边界/波形 lineage 工具，并逐集完成语义审片与修后回看。队列只负责定位与分派，不打质量分、不签发通过，也不让单集缺项阻断其他集。

长时间全季优化必须文件化恢复：每集按 `retime → build → preview → mix → render → package` 写回阶段回执，使用 `scripts/rebuild_current_episodes.py` 的 `summary.json` 记录完成/失败集合。中断后先读取最近完整回执、`out/current.json`、当前 Score 与 publish manifest，再从最深未完成阶段继续；不重复生成已绑定的旁白，不用旧版本目录或修改时间猜当前版本。五小时级批处理的经验是：批次只负责推进和绑定，动作、表意、段首声音和医学质量仍必须逐集记录。

新集先看真实道具状态图和本集代表动作，再看整集 animatic；其他独立工作继续。resolve_motion_audit 只读导出声明，不写动作证据或宣布修好；动作问题回本集导演/实现。方法见 [纸剧场制作方法适配](../../../runtime/workbench/docs/42_paper-collage-mv制作方法适配.md)，复用技法不统一全季故事。

默认从[纸剧场模块](../../../runtime/workbench/templates/animation/paper_theatre/README.md)开始；先保留系列基线，再推进内容、导演、素材、动画与剪辑审片。单集锁定源码版本和依赖，已有片不随模板升级自动改写。通用纸件/动作不持有疾病或品牌；医生身份、授权声音、品牌露出归目标档案。

逐镜可独立预览，返修后放回整片检查邻接关系；构建后才用既有渲染器导出。时间以单集 `score.json` 为源，画面与混音共享命名事件。技术制作、有限采样、全片动态、听感、医学终审分开交付。职责和路径见[模块架构](../../../runtime/workbench/docs/19_纸剧场模块架构与镜头打磨.md)。

跨集制作另维护版式、空间、主物件和主运动差异表：可复用纸件、组件和动作配方，但不要复制整套构图。每镜先有可读 `shot_recipe`，再进入代码与素材复用；缺配方时保留候选并记录质量债，不阻断已有声音、素材策展或审片工作。全季联系表用于发现重复，不能替代整片观看。


每个新系列或新作者的第一步是作者/医生基线：读取作者档案，确认医生形象、是否露脸、参考声线、表达方向、品牌边界和样片依据。默认由智能体建立基线，不要求用户提供私人素材；未设定声线或用户明确跳过时可记录“无专用声线，使用 Edge”。已有授权声线按档案使用本地 VoxCPM2 或等效后端。

不把用户未主动提供素材解释为“跳过”。已有系列复用作者档案登记的人物母版、视觉风格、声线与品牌出场规则；本集可以只有品牌印记而无人出镜，这不改变人物基线。只有用户明确放弃人物基线时才记录为跳过；声线是否跳过独立记录，不能由画面是否露脸推断。

本 Skill 定义品牌一致性的通用方法；具体品牌名、人物、声线、片头片尾及片中露出方式由作者/系列档案持有。不得把案例品牌或某种固定出场动作写成所有作者的必选项。

品牌露出可以是固定印记、字形、材质与片尾动作，与医生人物出镜独立。默认先建立人物与声线基线，不等于每集必须用人物。系列故事圣经先规划患者任务、物件变化与跨集变化，再为每集填写 `episode_blueprint`，交 beat grid、分镜、透明层和编码前预览；方法见[纸剧场制作](../../../runtime/workbench/docs/15_纸剧场系列策划与制作.md)和[前置策划与质量门](../../../runtime/workbench/docs/16_纸剧场前置策划与质量门.md)。

编排时把八个交接点作为推荐的质量顺序，而不是禁止继续的硬闸。故事卡、animatic 或单件素材尚未通过时，仍可制作低保真 JS 预览、补齐独立镜头、试安全替代方案、整理声音与交付诊断；结果保持候选/质量债状态，并可交给下一 Stage 消费。被拒绝的素材不得进入画面或渲染引用；精细素材、正式候选和发布资格仍按相应 Review 证据判断。去文字审片未过时继续返修或生成审看候选，不得宣称质量通过或 ready。系列扩展先审完整代表样片以提高复用下限；被否决的线段、色带、卡片和素材保留返修原因，不回填为可复用默认。

以显式 `workspace_root` 定位制作数据，按目标系列解析作者覆盖和后端档案。OPL 持有阶段运行；本 Skill 保留原工作台专业职责。下文 `scripts/`、`backends/`、`content/`、`productions/`、`work/`、`publish/` 均相对制作工作区，方法链接相对本 Skill。工具通过 [工作台工具接入](../../../docs/workspace-adapter.md) 定位：优先使用现有工作区入口，缺少通用工具时使用随包工具；不得默默替换工作区的专用修订入口。案例中的疾病、尺寸和作者选择只适用于对应案例。


这个 Skill 负责让一季视频顺畅往前走：明确当前做到哪一步，调用正确的专业 Skill，复用已经做好的产物，把一篇做完再进入下一篇。

本工作台当前用户要求后台检查，禁止为质检自动打开、操控桌面播放器或播放音视频。采用离线帧序列、时码和音轨分析；具体范围与未覆盖项按解释连续性SOP第7节记录，不伪报完整听感。

## 开始时

1. 在工作台根目录读取 `workbench.yaml`、`README.md`、`docs/04_医学科普视频系列SOP.md` 和 `docs/17_工作台目录结构与资产生命周期.md`。按目录职责区分内容、制作、稳定资产、运行态、交付和历史文件。
2. 先确定目标 `series_id`，再从 `workbench.yaml.series` 读取该系列作者及目录，未覆盖的作者继承当前档案；运行 `python3 scripts/workbench_config.py validate --series <series_id> --pretty`，不从历史对话猜配置。多系列入口优先传 `--series`，不自行拼接生产目录。
3. 按[十阶段SOP](../../../runtime/workbench/docs/04_医学科普视频系列SOP.md#0-十阶段流程与交接)从真实文件、QA和manifest重建当前阶段与缺口；README和workbench状态只是摘要。交付已完成但医学待审可以并存，不能恢复到旧的整季生成任务。新建内容与制作使用系列/单集目录；旧的扁平历史路径只按已有引用读取，未经引用检查不得批量搬迁。

恢复按 [系列 SOP 第 9 节](../../../runtime/workbench/docs/04_医学科普视频系列SOP.md#9-失败恢复)：先读精简checkpoint，不导入旧对话媒体或base64；核对当前应处理清单、原进程、后端任务ID/history和精确输出，确认没有同一任务仍在写入，再从最近完整产物继续。对话 `/v1/responses` 断流不能证明 H3/TTS 失败，不重复排队。

同段加密上下文反复无法验证、解密或解析时，保留旧对话，用精简可读 checkpoint 和当前工程/产物在健康上下文恢复。重复“继续”不能修复该历史；不编辑密文，不整段回灌旧历史或媒体 base64，不凭对话错误判断网络、素材或媒体后端损坏。恢复后仍从真实指针核对当前版本、原写入者和已完成工作，继续剩余任务。

新作者或迁移机器时，先按 `docs/09_工作台配置与档案.md` 和 `docs/10_安装与迁移.md` 配置；系列内容目录中的 `legacy_tools/` 只作该系列历史复核，不是新系列模板。

## 阶段路由

- S01作者基线：按档案合同核对身份边界、实际形象/声音/风格样本及认可依据，不将文件存在视为认可。
- S02—S05选题、证据、系列架构和单集内容，以及S06内容交接、S10医学文案：使用 `.agents/skills/medical-video-content-planner/SKILL.md`。
- S05提前反馈、S06联合视觉设计、S07排时选段和S08叙事承接：使用 `.agents/skills/medical-video-director/SKILL.md`。
- 已登记的视频或音频后端运行路径：读取并使用 `.agents/skills/medical-video-backends/SKILL.md`。
- 候选镜头、人工视觉验收或品牌异常：读取并使用 `.agents/skills/medical-video-visual-qa/SKILL.md`。
- 成片合成、字幕、BGM、固定品牌、技术 QA 和发布包：读取并使用 `.agents/skills/medical-video-release-packager/SKILL.md`。
- 制作前选材、跨集复用、组件/动作/声音独立保管及清理前保全：使用 `medical-video-asset-curator`。制作中随时保存有复用价值的材料，交付后再汇总精选；策展不阻断已有审看包。

只读取当前阶段必要的专业 Skill；跨阶段任务在同一主线中串行推进，不让多个阶段同时改同一集的权威文件。

## 完整链路

当前按[连续性SOP第0节](../../../runtime/workbench/docs/11_解释对应与叙事连续性SOP.md#0-视觉视频的首要原则)生产，第0.4节维护可靠下限、具体替代和累计预算。先排已有素材能支撑的基础版本，再尝试有收益的新镜头；基础表达缺资产或实现时先补该缺口，不启动整季生成。先共同设计旁白与视觉事件；已存音轨适配时复用。完整代表样片先审形式，不能以文字课件或单镜smoke通过代替。批量复用工具与已审动作，不复制整篇镜头排列。

H3按[调研策略](../../../runtime/workbench/docs/12_H3调研与制作策略.md)限定生产范围：已审文件、同类尝试证据和未知能力分开。先攻克最难镜头已不作为生产步骤；Ref2VA、上下文引导及高质量档仅作独立可选实验。当前高血压保持608×352，恢复时读 `work/hypertension-s01/visual-v3/checkpoint.md` 中真实文件与最新授权，不把旧暂停状态固化为Skill规则，不恢复旧batch。以预定替代是否可执行、计划外改设计和总耗时判断流程收益；用户认可完整样片并要求扩展时直接完成已授权整季。

新制作遵循 [解释对应与叙事连续性 SOP](../../../runtime/workbench/docs/11_解释对应与叙事连续性SOP.md)：系列计划之后先确定每篇解释路线，生成前审整篇故事板；代表样片的整篇对应和承接成立后再扩展同类制作。不能把单镜稳定、去重复或技术通过当整季解释质量证据。新规则不授权重做未请求的旧片。

阶段编号和每阶段输入/输出只在SOP第0节维护，不再另用七步编号。执行时重点守住三处交接：

- S04到S05：先有篇目范围、每集核心问题/判断/行动、事实归属和独立观看边界，再写各集旁白；不把教材目录直接变成系列。
- S05到S07：导演与内容先共同收敛完整故事板、实际基础素材和审定故事包，随后配音/生成；最终音轨负责校准时码，不能倒过来成为首次设计入口。
- S09到S10：分别记录动作、视觉语义、技术QA、完整动态、听感和医学复核；只完成有限检查时按用户授权交审看包并保留待审，不补填通过。打包使用实际审过的同一母版与双平台TXT，复制后逐字节回读；先按SOP第7.1节核对当前source和Schema，防止旧打包入口回写旧版。

在已有系列README/checkpoint记录stage、输入版本、产物路径、实际状态/证据、下一步；新系列模板有对应表格。计划或阶段标签不作为完成证据。事实变化回S03、篇目边界变化回S04、旁白变化回S05—S06、纯视觉变化回S06—S08、纯文案物化留在S10；仅更新受影响下游。

一篇按上述顺序逐层推进；已有合格音轨、镜头或成片时直接复用。批处理时只替换篇目输入，不改变已经验证的脚本、模板和节奏原则。对话中断或网络报错后，从最近的完整文件继续。

## 完成判断

人物截头或构图反馈先按实际制作单检查全部引用集，同时看患者与家属；样片获认可不豁免专项检查。修复后更新当前publish、制作单、审核记录和恢复checkpoint，防止恢复时引用旧版。具体成因分层、替代取舍和抽帧陷阱见[人物构图复盘](../../../runtime/workbench/docs/production-lessons.md)，仅在处理同类问题时读取。

全季去重复时，按[差异化SOP第3.2节](../../../runtime/workbench/docs/07_角色与视觉差异化SOP.md#32-全季与跨季时间轴复核)核对真实使用，任务涉及多个共享素材系列时跨季比较。合格区间缩短后重排整篇，拦住碎镜和重复动作；新素材通过源片、切点及整篇复核并进入当前publish后再计为替换完成。图片关键帧故障按后端 SOP 4.1 恢复，不能因此跳过图生步骤。保留当前队列的任务ID和精确回执，接续未完成镜头；不重复生成已通过音轨。经验依据见制作文档6.3.3与差异化SOP3.1。

每篇分别记录内容、动画、技术制作、完整听感、医学终审和公开发布状态。缺镜头时先定位原因、复用或重设表达；不要堆提示词和随机重抽。技术 QA 通过但未完整试听时，明确写“技术制作完成，完整听感和医学终审待确认”。manifest 的 `release_eligible` 不等于公开发布许可；本轮复盘证据与未验证边界见 SOP 第 10.1 节。

纸剧场新集使用 paper_project init；现有作品使用 adopt 原地登记，不重建已审媒体。inspect 回读当前项目；library 只读检索并支持独立归档、完整看图库和精确版本复制。源码、动作样例、分轨音乐及来源随包保存，旧片不随库升级改变。恢复先读实际输入和回执，避免重新生成未变音轨。具体命令见[单集工具与局部返修](../../../runtime/workbench/docs/20_纸剧场单集工具与局部返修.md)、[素材策展](../../../runtime/workbench/docs/23_可复用素材保管与策展.md)。

全季恢复或交付时，先从 `workbench.yaml`、系列登记、每集 `project.json` 与 `out/current.json` 重建当前版本，再检查内部交付 manifest 与 publish 视频；不要从旧 checkpoint、目录排序或修改时间猜版本。逐集技术预检通过后再汇总全季审计。用户每集目录直接保留唯一最新版文件，Score、旁白和QA留过程目录；旧交付归档到工作台 `archive/deliveries/<series>/<episode>/<revision>/`；文档应按实际目录记录归档路径。发现版本漂移、旧文档或审计缺口时，保留可消费媒体并记录质量债务，修复 owner 后继续，不把 Progress First 改成脚本硬阻断。方法见[全季交付回读与经验沉淀](../../../runtime/workbench/docs/25_全季交付回读与经验沉淀.md)。

提高初版下限靠患者任务、联合导演稿、语境注音、首句/术语小样与代表镜头。返修用 paper_project revise 复制独立文件，不硬链接可编辑工程；只重做受影响依赖，一次正式编码与打包。 方法见[初版质量与高效返修](../../../runtime/workbench/docs/28_初版质量与高效返修流程.md)。

批量编排默认先做代表镜头与完整代表集，消费[初稿复核记录](../../../runtime/workbench/templates/series/08_first_draft_review.md)的实际范围与欠项；在导演稿进入制作前运行 `scripts/first_draft_preflight.py --project <单集工程> --pretty`，把程序拼片、姿态标尺、小尺寸复杂对象和动画参考接线作为初稿定位项。其他集研究、故事和独立素材继续，不把表单或预检变启动门。复用已成立技法/声线而非同一整篇镜头。源码更新后统一 paper_project build/preview/render，批次逐集回读真实帧、MP4与当前指针，保留成功产物和诊断，不凭退出码推进完成状态。新工作区自带初稿记录；既有工作区增量补缺不覆盖已有记录。

## 初稿质量与资产复用

批量系列制作在导演稿前先查询外挂医学视频资产库，先完成代表镜头和完整代表集 animatic，再扩展同类镜头；按内容 bounds 和认知比例重新布局，不复制整套构图。资产库仅提供稳定下限，缺库、缺样例或质量债不阻断不依赖该缺口的 Stage。

## 主题与集名交付

用户交付采用系列展示名和“集号_标题”目录，英文 series_id/episode_id 留在内容、制作、Stage 交接和内部 manifest。系列规划时登记 delivery.display_name，首次交付登记 delivery.episode_dirs；已交付名称固定，正文或标题修订不自动改路径。总入口为 publish/观看与发布.html，各系列统一观看页与全季文案合集，不以制作批次、日期或版本组织用户目录。

单集包器共享 delivery_layout.locations，更换后保持同一用户目录并刷新导航。publish_catalog 负责实际导航、只读链接检查和显式可恢复迁移；旧版与批次入口归 archive，指针和审看记录归 deliveries。缺少名字或导航仍保留有效候选与诊断，不升级审核状态，也不重编码未变媒体。方法见[用户交付目录与导航](../../../runtime/workbench/docs/30_用户交付目录与导航SOP.md)。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md)区分**制作态过程数据**与**必存权威数据**（`working` → `sealed` → `retired`）。严禁在单集目录单独执行 `npm ci`/`npm install` 生成项目级 `node_modules`，统一通过 `paper_project build` 复用工作区共享构建依赖池（`.cache/node-deps/<fingerprint>`）；单集审看收尾运行 `paper_project prune --apply`，正式交付验收后运行 `paper_project seal --apply` 转入封存态（后续返修或构建会自动 `hydrate` 还原）；批次结束后运行 `project_lifecycle optimize --apply`（一键完成常规清理、退役修订谱系归档退场、交付备份限额裁剪、批量封存、APFS CoW 物理块去重与可选 `--include-work-prune`），并以 `plan_workspace_retention check` + `project_lifecycle report` 核对膨胀项归零。源文件、来源/许可、在制返修和问题单引用受保护；不可重建的唯一来源先保全。

初稿逐集消费[重拍经验与初稿进化](../../../runtime/workbench/docs/50_纸剧场重拍经验与初稿进化.md)：核对相邻集实际故事、构图与事件、手物接触、现实尺度和图解层；缺失或低质量主体用 ImageGen 补透明原件，并在浅、深、彩底实际合成看边缘；去除“非真实影像”等无医学作用文字。完成后填写[单集经验沉淀卡](../../../runtime/workbench/templates/series/09_episode_experience_note.md)，把真实证据、可复用范围和失败条件带入下一集。

## 稳健自然批次验收、修订同步与精确分层台账

- 新制作或返修批次统一采用 `paper_project.py revise --from-project <old> --refresh-kit` 同步模板 `src/kit/*.ts`；纯视觉或分镜说明更新时 `mix --reuse-from-project <old>` 自动唤醒脱水源工程并保 `audio_sha256` 零漂移；交付后及时执行 `project_lifecycle.py verify-rollback`、共享全局资产哈希索引的高速批量封存 `project_lifecycle.py seal --project <p1> --project <p2> ... --apply`（或 `paper_project.py seal --batch-project ... --apply`，一次构建 `global_index` 避免逐集子进程重复全盘哈希、内置单集文件互斥锁防并发池重叠竞争、并在 `storage-hydration.json` 原子落盘后一并清理重渲残留的旧版 `out/review-*.mp4`）与 `project_lifecycle.py pin-delivery`。
- 批次验收回看各集当前预览，检查换姿、人物承托和推镜时的标题裁切，按实际审过的版本统计。
- 整季批产按「确定性脚手架与封存 → 轻量导演蓝图 → 系列互斥编码（单工程 `workbench.yaml` 单写者、`--output` 锚定单集目录；独立沙盒试验传 `--no-register` 免改 `workbench.yaml`）× 双 GPU 语音合成后接 `scripts/batch_align_mix.py --workers 4` 并行对齐混音 × 宿主机确定性并发渲染与机检（正式 QA 预览严禁传 `--clean`，必核 `primary_view === "final"`）→ 短生命周期视觉 QA（50 分制 `>= 40` 且单项 `>= 7`）」流水线收口；新集默认绑 V4.1 Ultimate Cloning 声线 + `f0_guard` + per-beat 响度对齐 + `align_narration` 与三项声学硬门禁（`f0_p98_max < 295 Hz`、`f0_med_span < 35 Hz`、`rms_span <= 2.2 dB`）；每波开拍前先同步并按 `--style papercut_theatre` 检索公共资产库，收尾执行 RSI L1–L4 沉淀并双向回哺工作台与智能体规范。具体舞台与视觉规则参见[初稿动态表现与跨镜状态规范](../../../runtime/workbench/docs/51_初稿动态表现与跨镜状态规范.md#十一人物自然表演引擎稳健自然默认策略与初稿实战防线)。

## 2026-12 v2 初稿反 PPT 硬门禁与自由 Canvas2D 标准

- 构建前必有 `preproduction/storyboard.json` (`autocast_storyboard/v2`) 并通过 `first_draft_preflight.py` 与 `anti_ppt_gate.py`（`depth:"flat" <= 25%`、`camera >= 70%`、`ChecklistCard <= 20%` 禁连用、禁 `AUTO_SUBSHOTS`、纯英文集从 `cue.subtext` 取舞台英文标题防空标点或中文泄漏、`drawPapercutClinicFullRoom(c, 536)` 传有限数值 `floorY`）。
- 视觉层以 `theatreDirector.ts` 十大物理机关保底，优先用 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 自由创作贴合病理生理的动态 Canvas2D 机关；`Dr.咩` 启用 `puppetRig.ts` v2 目标 IK 指物、12fps 步态、保留眼神的分层剪纸对口型及 `>= 20%` `offstage` 全屏特写；成片由 `evaluate_rendered_video_50pt` 实测帧内动态 `dM` 出具 `qa/visual_review_report.json` (`>= 43.0/50`)。
