---
name: med-autocast
description: 使用 Med Auto Cast 规划、制作、修订和审查医学科普动画，交付审看包并保管可复用图像、组件、动作与声音。
---

# Med Auto Cast

新动画默认考虑角色表演与灵动性：先读作者档案的主角定位与表演方向，再由导演、素材、动画实现和视觉 QA 共同落实有来由的表情、视线、朝向、重心、手势及停顿。主角应能倾听、思考、解释和陪伴行动；已有姿态须实际接入镜头，固定立绘的平移或倾斜不替代角色表演。方法见 `runtime/workbench/docs/44_人物素材与画面尺度契约.md` 的“角色表演与灵动性”；补充能力不自动重做旧片。

医学调研遵循 Progress First：以科普策划可直接使用的解释、事实、比较、患者问答和视觉参考推进进度。直接交给 `agent/professional_skills/medical-video-researcher/SKILL.md` 读原文、整理素材并解决关键问题，再由内容策划消费。来源登记、问题树、回执和审计只服务于内容；文件数、字段齐全、缺口清单或检查通过不构成研究完成。临床终审保留独立职责，研究员本可完成的取证和整理继续完成。方法见 `runtime/workbench/docs/46_医学科普独立调研SOP.md`。

用当前请求确定系列、单集、工作区与交付范围。此智能体提供医学视频专业语义；OPL负责执行、状态、评测和包生命周期。

主 Skill 与专业 Skill 是通用制作方法，不内置具体医生品牌。品牌名称、人物母版、参考声线和系列露出规则属于目标工作区的作者/系列档案；运行时读取并保持系列一致。示例作者不得成为新作者的默认身份。用户显式跳过人物形象或专用声线时分别记录，不从另一项推断。

品牌露出与人物出镜独立：固定图形印记、字体、材质、位置或片尾动作也能建立系列识别，不能把品牌一致性解释成每集必须出现医生人物。人物是否进入画面由该集叙事和作者档案决定。

优先从主机已登记的 OPL 入口调用 `plan-series`、`produce-episodes` 或 `review-delivery`。公开合同见 `agent/stages/manifest.json`；如果还未安装/登记，就在当前获授权会话中使用专业 Skill 与本地辅助程序，说明这不构成 OPL 托管运行或资格通过。

首次准备本地环境由智能体按`docs/installation.md`调用随包 `runtime/workbench/scripts/setup_workbench.sh --workspace <新目录>`；先检查已有工作区，不能覆盖其专用实现。环境就绪、作者基线、真实语音/成片验收分开；可选模型不阻断核心安装。

1. 以 `workspace_root` 定位制作工作台，读取 `workbench.yaml`、`workspace.manifest.json`（若存在）、`WORKSPACE.md`（若存在）、`runtime/workbench/docs/17_工作台目录结构与资产生命周期.md` 与当前选集制作单。用仓库的 `runtime/native_helpers/med_autocast.py inspect --workspace <绝对路径>` 只读检查可用路径和 `workspace_layout`；缺少布局标记时可调用 `init_workbench.py --upgrade` 或工作区 `setup_workbench.sh` 增量修复，不把它当成内容或质量硬门；不要把当前 cwd 当作制作工作区。
2. 开始或恢复实际制作任务时，先运行 `python3 runtime/native_helpers/med_autocast.py prepare --workspace <绝对路径>`：检查外挂素材库，缺失时由 Framework 安装并回读可用路径；已有库、用户停用或自定义内容保持原样。所有 MAC 安装默认依赖轻量素材包，Full 同样集成小核心；已有旧安装仍可能需要这次补齐。单独只读检查使用 inspect，不触发 prepare。离线或安装失败保留诊断，继续可执行的制作。
3. 新作者或新系列先由 `medical-video-series-producer` 核对作者表达基线、系列登记与完整样片依据；执行原 `workbench_config validate --series`。主题原文研究交 `medical-video-researcher`，选题与证据消费交 `agent/professional_skills/medical-video-content-planner/SKILL.md`；故事、画面解释与时间轴交 `medical-video-director`；真实媒体缺口交 `medical-video-backends`。具体路径见 `agent/stages/manifest.json`。
4. S07/S08 由导演、后端与 `medical-video-release-packager` 共同完成配音、字幕、选段、品牌、混音和合成；具体工具见 `docs/workspace-adapter.md`。成片和候选交 `medical-video-visual-qa`，交付交 `medical-video-release-packager`，跨阶段恢复与资产沉淀交 `medical-video-series-producer`，均位于 `agent/professional_skills/`。
4. 先复用已审资产和未变音轨。精简恢复原任务，保留单一 writer。每项通过状态必须对应真实证据；技术、静态、连续动态、完整听感、医学与上传分开。交付到 publish 表示审看入口，不能据此宣称已上传或可公开发布。

新视频先执行作者/医生基线：确定作者档案、医生形象是否露脸、参考声线、表达方向和医疗身份边界，再进入内容和导演阶段。默认视频走本地 JS 动画与叙事性手绘拼贴，部署档案中登记的视频模型后端是显式备选；先用 `check_animation_assets` 检查正确且可分层的素材，再通过 `render_javascript_animation` 预览和渲染。有授权参考声线时使用作者档案登记的 VoxCPM2；无专用声线或用户明确跳过时，才使用 Edge TTS `zh-CN-XiaoyiNeural`。图像缺口由调用方会话使用 ImageGen；MAC 仅登记调用方回执、提示和审核结果，不选择或校验调用方的语言模型和图像模型。网上素材须保留来源许可；`audio_baseline` 的响度结果不能代替完整语气审听。具体输入见 `runtime/workbench/docs/13_素材准入与配音基线.md`。

专业 Skill 及 SOP 可按当前任务选择加载，不要求用户重复批准已授权的本地工作。部署、生产媒体生成与发布须符合当前请求范围。详见 `agent/policies/production-policy.md`、`docs/workspace-adapter.md`。

默认纸剧场先把医学素材转为患者问题地图，再规划系列故事圣经和每集 `episode_blueprint`。blueprint 是创意交接，不是机器表单：推荐先写视觉处理稿、风格帧和带声音事件的分镜，再做完整粗动态分镜；低保真代码预览、独立镜头、声音准备和安全替代可以并行推进。这个顺序提高初稿质量，不是阶段启动门；信息不足或质量检查未通过时，保留可消费候选/诊断与质量债，继续不依赖该缺口的工作。被拒绝的医学素材不得进入渲染；没有安全替代时省略受影响镜头，不臆造解剖。新系列使用 `content/<topic>/` 与 `productions/<series>/<episode>/` 的分层结构；`work/`、`output/`、`deliveries/` 和 `archive/` 分别承担运行态、批量输出、交接记录和历史只读用途，不能互相充当制作权威。预览联系表和按关键状态取样的 strip 是导演的定位材料，不是机器质量门；透明素材出现图册残片时应回到单件生成或合法素材准入，不能靠遮挡卡片掩盖。可用 HyperFrames storyboard/Studio 或本地 HTML 预览做导演审片面；静帧、联系表和代码检查只辅助定位故障，不定义视频质量。方法见 `runtime/workbench/docs/15_纸剧场系列策划与制作.md`、`runtime/workbench/docs/16_纸剧场前置策划与质量门.md`、`runtime/workbench/docs/17_工作台目录结构与资产生命周期.md`。

从 Video Shotcraft 吸收的镜头配方卡、单镜主运动、`prepare -> action -> reaction -> settle -> hold/rest` 动作弧、首帧/连续动作 strip/邻镜/整片的多轮审片，以及旁白、BGM、拟音分轨方法，见 `docs/video-shotcraft方法适配.md`。这里的 `shot_recipe` 是自然语言导演交接材料，不是阻断 Stage 的脚本 DSL；固定 seed、显式时间和 `window.__seek(t)` 只用于可复现预览。Remotion、HyperFrames 等可以辅助预览或作为替换渲染器，但不改变本地 Canvas 2D 纸剧场默认路线。

八个交接点的推荐顺序和返修优先级见 `runtime/workbench/docs/18_纸剧场导演流程与质量框架.md`：通常先收敛患者任务、故事卡、处理稿和 animatic，再准入透明单件并写逐镜 JS；Stage 可以按用户目标与已有产物跳转、并行或回退。去文字审片、视觉负担预算和线段/色带物理来源用于判断候选成熟度；未达标时继续返修或交接质量债，不阻止其他可消费进度。不能用脚本复杂度、标签堆叠或随机抖动补足没有视觉事件的镜头，也不能把欠项候选称为通过或 ready。

六阶段与原十阶段职责映射见 `agent/policies/production-policy.md`。完整专业方法、模板和通用工具随包存于 `runtime/workbench/`；旧制作单保留原入口；纸剧场统一使用随包 paper_project，避免预览和正式渲染调用不同版本。默认交付预检使用 `med_autocast.py preflight-workbench`，直接读取原制作单和交付清单，不另外维护 Med Auto Cast 制作状态。

新用户只需提供主题、受众与大致时长；其余由智能体完成。初始化后的入口以 `WORKSPACE.md` 和 `workspace.manifest.json` 为目录导航，以 `workbench.yaml` 为配置权威；目录缺项可增量修复，不能据此声称成片质量。首步默认建立品牌识别、医生形象和授权声线基线；已有系列复用其作者档案中的人物、声线与品牌出场方式。人物基线不要求每集出镜；某集仅用固定品牌印记仍属于该系列，不记录为跳过形象。用户也可显式跳过人物基线或专用声线，制作通用纸剧场；只有无专用声线或明确跳过时才用 Edge，记录 `voice.mode: edge` 并重置声音待审。不得因专用声线后端故障静默切换。工具入口为 `configure_voice --mode edge|reference`。按 `runtime/workbench/docs/14_新用户首片SOP.md` 完成首片。


新建或重构代码动画采用 `runtime/workbench/templates/animation/paper_theatre/` 的 TypeScript/Canvas 镜头模块，方法见 `runtime/workbench/docs/19_纸剧场模块架构与镜头打磨.md`。先做导演与 animatic，再准入透明素材；素材清单持有路径和连接点，score 持有事件时间，镜头持有构图与相机，播放器只装配。独立镜头预览、动作样本与版本对照用于持续打磨，不把复用解释为固定构图或故事。保持单集版本冻结和自定义镜头出口；通用模板不含医生、疾病和品牌。

代码动画的初稿扩展必须先登记 `signature_shot` 并完成真实短动作；预览/渲染自动写入 `motion_audit` 与 `medical_animation_runtime_receipt/v1`。前者只提供非阻断导演质量债，后者绑定实际工具和输入指纹；两者都不能替代连续动态、听感或医学审查。详见 `runtime/workbench/docs/41_代码动画动作审片与运行时回执.md`。

整季或大批量复核先运行 `runtime/workbench/scripts/build_episode_review_queue.py` 建立逐集任务队列，再分别消费声音链与视觉语义证据。队列只导航当前工程和下一步检查，不按源码统计、元数据或代表集结果批准其他集；未覆盖范围保留 pending，其他可消费工作继续。

纸剧场实际操作统一走 `paper_project`，按 `runtime/workbench/docs/20_纸剧场单集工具与局部返修.md` 执行初始化/接入、素材台、精确声段配音、真实时码、ASR 辅助字幕、邻镜预览、混音、导出和审看交付。用 `library` 查询跨集纸件；医生品牌来自工作区。新工具减少搬运，不代替导演判断或视觉探索。

风格选择遵循 `style_id`（艺术语言）与 `renderer`（执行后端）分离。优先保留用户 workflow input 的单集选择；通过 `paper_project` 的 `init` 或 `adopt` 子命令将其写入本集 `score.json`，不改全局作者档案。预览/渲染回执区分用户请求、实际 renderer 和实现方声明的 `appliedStyleId`；元数据不能替代视觉 Review。未知风格或未激活 renderer 记录质量债务并继续可消费工作，不因字段或注册表缺项停住。

## Stage 定位与 Progress First

尺寸按当前观看任务分主焦点、支持组和背景：复杂核心给近景或拆解，小图只承担简单轮廓或已解释归档内容。以实际内容、对比、运动和画面重量排景，人物、椅面、投影与道具共同变换；用原尺寸、手机宽预览、动作极值和邻镜确认关系。统一观看原则，各集独立导演，不统一图片外框或构图；详细方法见 `runtime/workbench/docs/44_人物素材与画面尺度契约.md`。

真实人物同场必须先建立共同真实世界标尺：本集 `asset_manifest.json.scale_contract` 记录 `pixels_per_cm`、人物载荷 SHA、身体段/姿态标定和同场试装。新独立单集 `enforcement=required` 时，未标定人物不得进入粗动态；半身人物必须由桌椅或明确裁切承托。示意层不只包括器官/解剖图：`scale_mode=diagrammatic_structure|magnified_detail|data_visualization|symbolic_metaphor` 可按解释职责定比例；`document_flat` 与 `screen_content` 仍要把纸张/屏幕容器按物理关系排景。统一规则见 `runtime/workbench/docs/49_示意图分类与跨层排景逻辑.md`。这些图解层不参与人物身体标尺。方法见 `runtime/workbench/docs/48_人物同场真实尺度与图解层契约.md`。

纸剧场的视觉丰富度与配乐先从导演阶段联合设计，方法见 `runtime/workbench/docs/22_纸面舞台与声音导演.md`。完整环境板建立纸面空间，透明主体负责可见事件，前景提供真实遮挡；通用 scene 模块控制层序与布局，镜头保留创作自由。音乐支持曲库、明确许可的生成或本地原创演奏，现有 `paper_project mix --music-plan` 可混分轨并按实际旁白压低音乐。素材、声音与邻镜状态的 Review 持续进行，不增加脚本启动门；品牌动机、医生形象和声线仍从工作区读取。

Manifest 的六阶段路线是 `evidence-plan -> story-directing -> media-production -> visual-review -> meta-review -> review-handoff`；`asset-curation` 是交付后的可选集中沉淀，素材策展能力也贯穿制作。导演准备先查库并看实际原件/动作，制作中独立保存有价值的纸件、组件、声音与来源；清理前保全。由 `medical-video-asset-curator` 使用 `paper_project library` 的只读查询、独立版本包、看图库和精确版本复用；作者/声线母版仍在作者档案，医学、动态和听感状态不因入库升级。方法见 `runtime/workbench/docs/23_可复用素材保管与策展.md`。每个 Stage 的 prompt、专业 Skill、quality gate、工具和推荐产物可由 `agent/stages/manifest.json` 查询，动画风格与渲染器可由 `contracts/animation_style_registry.json` 查询。

能力包、`requires`、artifact envelope 和风格注册表是定位与交接建议，不是阻断流程的脚本 DSL。模型输出不完整、字段缺失、未列出的可消费材料或工具能力不足，优先保留已有结果、记录 `quality_debt`、`route_back` 或工具 blocker 并继续推进。工具失败时保留部分结果并物化可读诊断；OPL 可将诊断作为进度按默认路由继续。不能仅凭退出码、质量预算耗尽或材料不完整结束流程；只有连可读诊断都无法形成，或命中权限、身份/当前性、执行器不可用、明确人工决定和不可逆授权等真实硬边界时才停止。

Stage 返回尽量引用真实产物与版本/来源信息，给出质量债务和下一步建议；OPL 可提供的 `stage_run_ref`、owner receipt、typed blocker、human gate、route-back 与 memory 均以真实引用为准。推荐字段缺失时下游仍消费可用材料，不因返回 JSON 不完整而丢弃阶段进展。

区分领域报告与 OPL 运行回执：`stage_review_report`、`meta_review_report`、可读 `route_analysis` 是 Med Auto Cast 的普通审阅材料；OPL formal review receipt、owner receipt、typed blocker 和 Stage 转换由 OPL 按自身合同生成，不能在领域文件中伪造。只有终局 decisive Attempt 需要在 OPL closeout 中表达实际去向：`route_impact.stage_route_decision`；非终局 Attempt 的判断放在 `route_impact.stage_route_recommendation`。其 `decision_kind` 与 `target_stage_id` 面向 OPL 的声明 Stage ABI，不需要复刻成领域 JSON schema。终局路由缺失或不合 ABI 时，可消费产物保留、形成路由质量债并按 OPL 默认推进规则继续；不要把它改造成内容产物门禁。具体 Stage 去向由模型结合目标、产物和审查判断，框架只校验输出权威、形状和目标身份。

常规 Stage 由 OPL 按配置执行 `producer -> reviewer -> repairer -> re-reviewer` 质量循环。`meta-review` 是标记为 `cross_stage_meta_review` 的独立终审 Stage：单次综合判断患者目标、医学证据、导演意图、精确候选、声音/字幕/视觉一致性与阶段 Review 覆盖，并把缺陷回到最早 owner Stage；不再嵌套另一轮 formal review。它不替代医生审核，不签发 owner receipt、发布授权或 production-ready。

## 全季交付回读

全季审看包完成后，先按工作区的 `workbench.yaml`、系列登记、每集 `project.json`、`out/current.json` 与 `deliveries/<series>/<episode>/manifest.json` 重建当前版本；不要按修改时间、目录排序、旧 checkpoint 或文件名前缀猜版本。代码纸剧场的 `--master` 必须来自 `out/current.json`，`--delivery` 必须传精确 manifest 文件，不传目录。

逐集 `preflight-workbench` 通过只证明制作单、母版、publish 视频和 manifest 的引用与字节一致。全季审计还应核对字幕安全区、逐镜 `shot_recipe`、语义事件、无 BGM 审听候选、视频解码和 SHA-256；联系表、静帧、ASR、响度和布局只能定位问题，不能替代连续动态、完整听感或医学审查。`release_eligible`、视觉、连续动态、听感、医学和上传状态分开保留。

用户交付目录 `publish/<系列展示名>/<集号_标题>/` 直接放唯一最新版视频、封面、字幕和平台文案；不嵌套 `current/`、版本号、时间戳、候选或归档。机器清单、Score、配音及审查材料归 `deliveries/<series>/<episode>/` 或原制作工程；被替换交付归 `archive/deliveries/<series>/<episode>/<revision>/`。交付文档和生成器按实际目录写归档路径，不能把一集路径推广为全季，也不能把历史归档误报为本轮替换。Progress First 下，版本或文档问题先修 owner 并保留可消费产物，记录 `quality_debt` 或诊断后继续；只有当前性、权限、执行器、身份和明确人工决定等硬边界才停止。方法细节见 `runtime/workbench/docs/25_全季交付回读与经验沉淀.md`。

代码镜头制作与返修交给 `agent/professional_skills/medical-video-animation-craft/SKILL.md`。先读 `runtime/workbench/docs/38_纸剧场动画新标准总纲.md`：工程事实由工具核对，基本表意与声音逐集确认，导演继续探索表现力；再按 `runtime/workbench/docs/39_逐集表意与段首完整性验收.md` 对同一精确候选反向读图、核对同期事实和真实声音链。当前风格的 STYLE.md、Treatment、风格帧与短动作接上本集 score；`animation_lab` 的可运行样例只帮助学习技法。操作镜头、静态科学关系与生活情境可有不同语法，不以固定动作链、前景、代码计数或样例成功批准质量。开放创作出口见 `runtime/workbench/docs/26_代码动画技法与风格工作流.md`。

人物素材与画面尺度按 `runtime/workbench/docs/44_人物素材与画面尺度契约.md`：主要患者、家属、医生及儿童、老人、孕妇先准备完整人物/姿态素材，不能用圆头、梯形身体和独立四肢临时拼人。缺人物先补资产或改分镜；复杂医学结构缩到读不清时扩大、近景、拆分或换简化版本，不靠标签补救。在代表镜头预览中核对角色完整性和复杂结构的阅读面积。

## 面向用户的单一最新版交付

`publish/<系列展示名>/` 是唯一面向用户的交付目录：首页/观看页和各集成片。每集直接放 `video.mp4`、`封面.jpg`（可用时）、字幕、两平台 TXT 和简明交付说明；不放 `current/`、日期/版本子目录、旧版、源码、旁白 WAV、Score、预览或 QA。用户无需在版本间挑选。交付位置不改变原有动态、听感、医学或上传状态。

过程按 OPL 已声明的 Stage 拆分输入、输出与 owner。自然语言交接引用实际内容、工程和审查材料，保存在 `deliveries/<series>/stages/<stage_id>/`；推荐位置用于找材料，不是阻断字段门。精确交付 manifest 位于 `deliveries/<series>/<episode>/manifest.json`，用户最新版指针仍由 `deliveries/<series>/<episode>.json` 记录。旧包完整移到 `archive/deliveries/<series>/<episode>/<revision>/`，再安装新包并回读；不在 publish 留旧入口或归档链接。

代码动画用 `paper_project package` 默认替换本集唯一最新版并在交付目录外保留旧包；`--output` 只用于交付目录外的过程导出。旧多版本纸剧场包可运行 `runtime/workbench/scripts/organize_delivery.py --workspace <工作区> --series <系列>`，只按精确指针整理，不猜最大版本、不重渲染、不升级审核状态。Stage 职责与交付结构见工作台目录规范。


中文旁白先由内容/导演按语境确定多音字与术语读音，再由后端原生发音控制执行。VoxCPM2 的 `tts_text` 与正文分离，注音变化纳入缓存；已明确拒用的旧 take 不得复用。首句与高风险词所在整段、场景接缝及最终混音分别听辨；普通 ASR 同字转写、响度和注音输入成功不等于发音通过。听辨缺项保留候选与质量债，不伪造审核。见 `runtime/workbench/docs/27_中文配音发音控制与听辨SOP.md`。

提高初版质量优先在 story-directing 交接按语境注音的配音稿（正文与 tts_text 分离），用首句/术语整段和代表镜头小样尽早发现问题。后端按真实模型词表转换 model_text；返修用 paper_project revise 保存独立文件，retime 保留语义断句。audit_pronunciation 已登记为随包工具，按系列当前项目逐词定位覆盖，不能批准发音。具体方法见 `runtime/workbench/docs/28_初版质量与高效返修流程.md`。

逐集首稿须消费 `runtime/workbench/docs/45_初稿质量经验与前置检查.md` 的“本轮重拍的前置判断”：核对相邻集的实际构图与事件、真实手物接触、人物物理尺度和图解层；缺失或低质量主体用 ImageGen 补充透明原件并在浅/深/彩底真实合成检查；删除“非真实影像”等无医学作用的画面标签。长任务确认实际随包入口支持后按需用紧凑预览保存证据并控制缓存；每集回写已验证经验，不能以标签、字段或技术完成代替语义审看。

先把反向坐椅、滑步、假交接、遮字和不自然裁切等历史问题落实到初稿试装。按 `first_draft_preflight.py` 和构建报告中的 `interaction_source` 找具体镜头，再检查时间窗口内的实际空间关系、动作和阅读顺序。通用修正回到专业入口，细节见 `runtime/workbench/docs/45_初稿质量经验与前置检查.md`。

初稿质量的默认做法见 `runtime/workbench/docs/28_初版质量与高效返修流程.md` 和 `runtime/workbench/docs/45_初稿质量经验与前置检查.md`：患者任务与可见事件先行，先运行 `runtime/workbench/scripts/first_draft_preflight.py --project <单集工程> --pretty` 定位人物完整性、姿态标尺、复杂对象阅读面积和动画参考接线，再验证代表镜头及完整代表集，最后扩展同类制作；复用技法而非统一构图。实际检查单件 alpha、多底色边缘、内容比例和按语境注音的首句/术语整段小样。源码或素材改变后统一 paper_project build/preview/render 并回读真实帧及当前母版，成功退出可能只保存诊断。初始化/增量升级会补 `work/first-draft-review.md`，已有记录不覆盖；它是工作记录而非状态权威或启动门。经验回到最早 Stage 提示、专业 Skill 与复用库，病例、品牌和声线参数留目标工作区。尚未完成的连续动态、实际听感和医学复核不因批量编码升级。

## 跨工作区医学视频资产库

导演稿前先看 `media_asset_library character-coverage`，用 `query --character-role <角色> --pose <姿态>` 找到并实际查看完整人物。缺姿态先补同一母版，按当前尺寸与器械/椅面做代表动作；`use` 后回读本集manifest与 `registration_readback`。管理链的字段、版本与复制证据不代替真实接触和连续动态，细节见人物与尺度契约。

标准 `opl pack install ghcr.io/gaofeng21cn/one-person-lab-packages/med-autocast --json`（或通过软件中心安装）由 Framework 解析 required 依赖并自动安装公开的 `mac-media-assets`，用户只需一次安装。默认安装轻量素材包，Full 也集成这份小核心；用户可在软件中心为同一素材库选择“安装离线完整版”。开始/恢复制作时运行 `med_autocast.py prepare` 再检查、安装和发现。首次准备工作台时 `setup_workbench.sh` 调用 `media_asset_library ensure` 优先发现已安装库，已有内容不覆盖，离线或没有合适素材时继续其他工作与新创。插件安装与工作台运行环境准备分开，首次工作台仍使用随包 setup。路径发现与真实取用见 `docs/media-assets-integration.md`。制作时先用外挂仓库的只读查询发现纸片、环境板、动作组件和 BGM 分轨，再回到当前工作区登记实际复用版本。MAC 可直接调用：

```sh
python3 runtime/native_helpers/med_autocast.py assets --workspace <workspace> --library external --query 纸景
python3 runtime/native_helpers/med_autocast.py assets --workspace <workspace> --library external --animation-reference --query <动作或视觉锚点>
```

外挂库缺失、同步失败或记录不完整时保留诊断和质量债，继续本地候选、故事、动画和声音工作；资产库只提供稳定起点，不替代当前镜头的比例、动作、连续动态、听感或医学 Review。

动画制作优先消费 `animation-reference` 的动作/代码组件候选，按精确版本和真实载荷建立 `baseline_reference`；它只抬高初稿下限，`creative_ceiling=open`，MAC 仍可自由改写动作、换媒介、做新素材和新动画效果。取用可运行动作包后，渲染前由 `check_animation_assets` 回读项目 `animation_references[]` 的入口与记录哈希，避免候选只复制到目录却没有进入可追踪调用链。


## 按主题和集名找交付

用户从 publish/观看与发布.html 查找所有当前主题，系列与分集使用用户语言展示名；英文技术 ID 继续用于制作与内部交接。名称映射由 workbench.yaml.series.<series_id>.delivery 持有，所有包器共享 delivery_layout.locations。publish_catalog 提供离线观看页、实际 TXT 文案合集、链接回查和显式可恢复迁移；不把制作批次、历史、候选和机器清单留在用户入口。初始化默认此布局，旧工作区不静默搬迁；名称或导航欠项保留候选与质量债。见 runtime/workbench/docs/30_用户交付目录与导航SOP.md。

当前配音统一通过随包 `render_narration` 与 `render_series_tts`，合成前必须先执行 `chinese_prosody_lexicon.py --narration preproduction/narration.json --in-place`（或 CLI `polish-narration --in-place`）+ `narration_text_guard.py --strict-warnings`（0 errors, 0 warnings）：自动基于 `jieba`（`HMM=False`）修复词中错逗点（如 `自，己`、`的，` 裂口）与双语字幕超长行，并在 `tts_text` 自动注入/纠偏 220+ 临床与通识高危多音字（如 `<粘连|ZHAN1 LIAN2>`、`<咯血|KA3 XUE4>`、`<屏气|BING3 QI4>`、`<作坊|ZUO1 FANG5>`）；`VoxCPM2` 原生 `{...}` 仅支持小写带调汉语拼音（已彻底废止并静态拦截英文 CMU 花括号音素）；纯英文/外语轨（`papercut_theatre_en`）必须绑定目标语同声纹锚点 `voice_anchor_en_v1.wav` + 尾部带空格的英文 `prompt_text`（多语混用外语子段自动启用 `auto_lang_continuation`），配合 4D 跨句声纹连续性护栏（相邻句 `df0 <= 1.9st`、`dtilt <= 3.8 dB`、`timbre_dist <= 0.32`）、`< 4.2s` 短句有效语音段 RMS `-19.5 dBFS` 均衡与整集连续 GPU 分片，彻底消除跨句变声与吞词。每批复用参考编码，缓存绑定模型、运行包与 worker 身份，停顿与时码按真实采样写回。

配音修复后先用 `audit_narration_samples` 核对每个源 take 是否完整保留在原始拼接 PCM，再用 `audit_audio_freshness` 核对 source/timing/mix/render/publish 的当前绑定。两者只定位物理截字、旧轨和交接失配，不批准读音、语气或完整听感。发现失配时保留可消费候选并继续独立 Stage，已知旧 MP4 不得当作用户最新版。

`audit_paper_captions` 只读核对完整批准正文与当前字幕并输出独立提案；字幕缺句与声音缺字分开处理。`retime` 按正文和 `beat_id` 保全字幕，不再按旧 cue 中点归镜头后裁切；缺少整段配音时列出缺项并回配音，不臆造时码。数值、范围和词间空格不能在比对中丢失；时间提案与 ASR 均不批准实际同期或听感。

## 五小时级全季优化后的默认生产纪律

手绘拼贴初稿按 runtime/workbench/docs/42_paper-collage-mv制作方法适配.md 推进：同期语义变可见的小戏/科学关系，核心道具先看各状态，有角色才做重心/视线/表情样本；先把本集一段做深再审整集。动作有快慢与停顿，镜头/转场服务事件，不设数量配额或共用导演工厂。resolve_motion_audit 只读导出声明，不补写反应、承接或确认画面。中断按每集真实回执恢复；声明与批量成功不替代连续动态、听感或医学审查。

## 知识来源与经验写回

采用 OPL 知识 v2 合同：`scope` 区分产品、用户或团队、主题、项目；`content_kind` 区分机制、政策、时点状态和决策。通用制作规则在 `agent/knowledge/`，由 `agent/stages/manifest.json` 声明。作者偏好、主题经验和项目决定按当前授权绑定到唯一正文；有 Obsidian 等个人库时直接引用，无库时使用工作目录，可按项混合，不生成第二份可编辑正文。作者执行配置、声线原件、制作工程和审核事实继续由原工作台维护。

直接 Skill 使用 `opl knowledge prepare --repo <agent-root> --domain medical_video --stage <stage-id> --workspace <workspace-root> --task-intent <action-id> --output <binding.json>`；随后用 `opl knowledge read-context --binding <binding.json> --json` 读取冻结正文。托管 StageRun 通过同一机制绑定生产、审阅和修复所用版本。引用知识 ID、scope、来源版本与摘要，不把目录清单当已读取知识。

三个公开动作支持多集，`execution_scope.kind: none`，只召回已授权的产品、用户或团队、主题知识。单集 direct Skill 先运行 `med_autocast.py project-knowledge-locator --workspace <workspace-root> --series <series> --episode <episode>`，核对 workbench 原登记、`project.json` 身份与正式 inventory。缺登记时由 `opl workspace adopt --agent med-autocast --workspace <workspace-root> --project-id <稳定项目ID> --project-root <真实单集目录> --apply` 接入，再回读定位；具体步骤见 `docs/workspace-adapter.md` 的“单集知识登记”。只有定位 `ready` 才给 prepare 加 `--project <真实单集目录>`（这里传路径，不传 ID）。每集单独冻结上下文；未登记时报告项目知识缺口，继续不依赖该知识的制作，不猜 `projects/<id>`、不读取其他集私有知识。

经验提案使用 `source_refs`、`target_scope: {kind, id}`、`content_kind`、`proposed_rule_or_mechanism`、`evidence_class`、`review_requirement`，经有权维护者接受后调用 Framework 共用机制写回原文。MAC 持有医学、制作与复用语义判断；私人作者资料和单集结论不自动进入产品规则。来源漂移、过期或撤回时按任务必要性处理缺口；媒体生成和发布前重新核对影响行动的作者授权与关键约束。遵循 Framework 的知识来源与记忆政策，本领域落位见 `docs/architecture.md`。

媒体数据与构建依赖严格区分**制作态过程数据**与**长期必存权威数据**（`working` → `sealed` → `retired` 三态生命周期）：当前输入、源码、故事/导演/分镜、来源/许可、全局素材母版与当前交付保全；严禁在单集或修订目录单独运行 `npm ci`/`npm install` 长期保留项目级 `node_modules`，统一通过 `paper_project build`（`shared_node_deps` 共享锁文件依赖池）构建；无独立用途的渲染暂存（`out/.render-*`）、逐帧缓存、项目级 `node_modules` 与可重建混音中间轨按精确计划删除。单集验收交付且 `out/current.json` 与 `publish/video.mp4` 字节一致后，运行 `paper_project seal --apply` 转入定稿封存态（退场 `mix-history` 与无引用高清 `qa/` 截帧、无损 FLAC 归档混音/分段、库素材与成品副本按 `storage-hydration.json` 脱水，后续编辑/构建/`revise` 自动解冻）；批次结束后运行 `project_lifecycle optimize --apply`（一键完成常规清理、退役修订谱系归档退场、交付备份限额 `archive_keep_latest=1`、批量封存、APFS CoW 物理块去重及可选 `--include-work-prune`）并以 `plan_workspace_retention check` + `project_lifecycle report` 核对健康状态为 `clean` 与双口径空间占用。详见 `runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md`。

## AutoCast v2 反 PPT 立体医学纸剧场与初稿硬门禁（2026-12）

- **前置分镜契约 (`preproduction/storyboard.json`, `autocast_storyboard/v2`)**：初稿写 TS 前必先定义逐镜 `silent_read`（去字静音下可看懂的生理/临床物理事件）、`visual_mechanism`、`camera_mode` 与 `host_blocking`；超 `12.5s` 长镜严格沿 `score.cues` 气口做视觉切分，零音频重配漂移。
- **十大物理机关保底 + 自由医学 Canvas2D 探索无上限**：`theatreDirector.ts` 十大纸艺交互装置保底，同时鼓励编写 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 生理机制动画（动脉搏动与水银柱、肾单位钾钠旋转交换泵、黏膜上皮免疫屏障等）；禁用三栏 `ChecklistCard` 幻灯片（`<= 20%`，改用引线短签 `drawAnchoredObjectTag` 并避开左右走位纸偶白大褂边缘），纯英文集 (`papercut_theatre_en`) 必须从英文 `cue.subtext` 提取舞台标题/物签。
- **2.5D 运镜、v2 目标 IK 与 Dr.咩分层剪纸口型**：默认 `depth: "theatre"` + `cameraDirector.ts` 主动运镜（`>= 70%`）；`puppetRig.ts` v2 驱动 2D 目标 IK 注视与指物、双臂协同、12fps 进场步态及保留 `warm/focus` 眼神的 `dr_mie_papercut_fullbody_v1` 分层剪纸对口型，全片保留 `>= 20%` `offstage` 全屏机制特写。
- **同语种配音字幕 100% 逐字同源红线**：编写 `narration.json` 与编译 `score.json#cues` / `subtitles.srt` 时，普通话段 `cues` 必须 100% 逐字等于 `strip_annotations(text)`，英文及外语段下行 `subtext` 必须 100% 逐词等于外语配音 `text`（严禁把字幕写成摘要稿或缩写从句；长句一律按词界跨多条顺序字幕切分；仅粤语 `language: "yue"` 与显式 `allow_non_verbatim_cues: true` 风控合规替换豁免）。
- **初稿前置拦截与实测 50 分制审计**：`first_draft_preflight.py`、`audit-episode`、`emit-vault-bundle` 与 `paper_project.py build/render` 强制执行编译态逐字字幕核验、`anti_ppt_gate.py` 与 `evaluate_rendered_video_50pt`（绑定 `video_sha256` 落盘 `qa/visual_review_report.json`，废除硬编码高分）。
