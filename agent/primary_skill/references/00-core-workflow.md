# Med Auto Cast — Core Workflow & Constraints

首次准备本地环境由智能体按`docs/installation.md`调用随包 `opl-autocast/runtime/workbench/scripts/setup_workbench.sh --workspace <新目录>`；先检查已有工作区，不能覆盖其专用实现。环境就绪、作者基线、真实语音/成片验收分开；可选模型不阻断核心安装。

1. 以 `workspace_root` 定位制作工作台，读取 `workbench.yaml`、`workspace.manifest.json`（若存在）、`WORKSPACE.md`（若存在）、`docs/medical-sop/17_工作台目录结构与资产生命周期.md` 与当前选集制作单。用仓库的 `runtime/native_helpers/med_autocast.py inspect --workspace <绝对路径>` 只读检查可用路径和 `workspace_layout`；缺少布局标记时可调用 `init_workbench.py --upgrade` 或工作区 `setup_workbench.sh` 增量修复，不把它当成内容或质量硬门；不要把当前 cwd 当作制作工作区。
2. 开始或恢复实际制作任务时，先运行 `python3 runtime/native_helpers/med_autocast.py prepare --workspace <绝对路径>`：检查外挂素材库，缺失时由 Framework 安装并回读可用路径；已有库、用户停用或自定义内容保持原样。所有 MAC 安装默认依赖轻量素材包，Full 同样集成小核心；已有旧安装仍可能需要这次补齐。单独只读检查使用 inspect，不触发 prepare。离线或安装失败保留诊断，继续可执行的制作。
3. 新作者或新系列先由 `medical-video-series-producer` 核对作者表达基线、系列登记与完整样片依据；执行原 `workbench_config validate --series`。主题原文研究交 `medical-video-researcher`，选题与证据消费交 `agent/professional_skills/medical-video-content-planner/SKILL.md`；故事、画面解释与时间轴交 `medical-video-director`；真实媒体缺口交 `medical-video-backends`。具体路径见 `agent/stages/manifest.json`。
4. S07/S08 由导演、后端与 `medical-video-release-packager` 共同完成配音、字幕、选段、品牌、混音和合成；具体工具见 `docs/workspace-adapter.md`。成片和候选交 `medical-video-visual-qa`，交付交 `medical-video-release-packager`，跨阶段恢复与资产沉淀交 `medical-video-series-producer`，均位于 `agent/professional_skills/`。
4. 先复用已审资产和未变音轨。精简恢复原任务，保留单一 writer。每项通过状态必须对应真实证据；技术、静态、连续动态、完整听感、医学与上传分开。交付到 publish 表示审看入口，不能据此宣称已上传或可公开发布。

新视频先执行作者/医生基线：确定作者档案、医生形象是否露脸、参考声线、表达方向和医疗身份边界，再进入内容和导演阶段。默认视频走本地 JS 动画与叙事性手绘拼贴，部署档案中登记的视频模型后端是显式备选；先用 `check_animation_assets` 检查正确且可分层的素材，再通过 `render_javascript_animation` 预览和渲染。有授权参考声线时使用作者档案登记的 VoxCPM2；无专用声线或用户明确跳过时，才使用 Edge TTS `zh-CN-XiaoyiNeural`。图像缺口由调用方会话使用 ImageGen；MAC 仅登记调用方回执、提示和审核结果，不选择或校验调用方的语言模型和图像模型。网上素材须保留来源许可；`audio_baseline` 的响度结果不能代替完整语气审听。具体输入见 `docs/medical-sop/13_素材准入与配音基线.md`。

专业 Skill 及 SOP 可按当前任务选择加载，不要求用户重复批准已授权的本地工作。部署、生产媒体生成与发布须符合当前请求范围。详见 `agent/policies/production-policy.md`、`docs/workspace-adapter.md`。

默认纸剧场先把医学素材转为患者问题地图，再规划系列故事圣经和每集 `episode_blueprint`。blueprint 是创意交接，不是机器表单：推荐先写视觉处理稿、风格帧和带声音事件的分镜，再做完整粗动态分镜；低保真代码预览、独立镜头、声音准备和安全替代可以并行推进。这个顺序提高初稿质量，不是阶段启动门；信息不足或质量检查未通过时，保留可消费候选/诊断与质量债，继续不依赖该缺口的工作。被拒绝的医学素材不得进入渲染；没有安全替代时省略受影响镜头，不臆造解剖。新系列使用 `content/<topic>/` 与 `productions/<series>/<episode>/` 的分层结构；`work/`、`output/`、`deliveries/` 和 `archive/` 分别承担运行态、批量输出、交接记录和历史只读用途，不能互相充当制作权威。预览联系表和按关键状态取样的 strip 是导演的定位材料，不是机器质量门；透明素材出现图册残片时应回到单件生成或合法素材准入，不能靠遮挡卡片掩盖。可用 HyperFrames storyboard/Studio 或本地 HTML 预览做导演审片面；静帧、联系表和代码检查只辅助定位故障，不定义视频质量。方法见 `docs/medical-sop/15_纸剧场系列策划与制作.md`、`docs/medical-sop/16_纸剧场前置策划与质量门.md`、`docs/medical-sop/17_工作台目录结构与资产生命周期.md`。

从 Video Shotcraft 吸收的镜头配方卡、单镜主运动、`prepare -> action -> reaction -> settle -> hold/rest` 动作弧、首帧/连续动作 strip/邻镜/整片的多轮审片，以及旁白、BGM、拟音分轨方法，见 `docs/video-shotcraft方法适配.md`。这里的 `shot_recipe` 是自然语言导演交接材料，不是阻断 Stage 的脚本 DSL；固定 seed、显式时间和 `window.__seek(t)` 只用于可复现预览。Remotion、HyperFrames 等可以辅助预览或作为替换渲染器，但不改变本地 Canvas 2D 纸剧场默认路线。

八个交接点的推荐顺序和返修优先级见 `docs/medical-sop/18_纸剧场导演流程与质量框架.md`：通常先收敛患者任务、故事卡、处理稿和 animatic，再准入透明单件并写逐镜 JS；Stage 可以按用户目标与已有产物跳转、并行或回退。去文字审片、视觉负担预算和线段/色带物理来源用于判断候选成熟度；未达标时继续返修或交接质量债，不阻止其他可消费进度。不能用脚本复杂度、标签堆叠或随机抖动补足没有视觉事件的镜头，也不能把欠项候选称为通过或 ready。

六阶段与原十阶段职责映射见 `agent/policies/production-policy.md`。完整专业方法、模板和通用工具随包存于 `runtime/workbench/`；旧制作单保留原入口；纸剧场统一使用随包 paper_project，避免预览和正式渲染调用不同版本。默认交付预检使用 `med_autocast.py preflight-workbench`，直接读取原制作单和交付清单，不另外维护 Med Auto Cast 制作状态。

新用户只需提供主题、受众与大致时长；其余由智能体完成。初始化后的入口以 `WORKSPACE.md` 和 `workspace.manifest.json` 为目录导航，以 `workbench.yaml` 为配置权威；目录缺项可增量修复，不能据此声称成片质量。首步默认建立品牌识别、医生形象和授权声线基线；已有系列复用其作者档案中的人物、声线与品牌出场方式。人物基线不要求每集出镜；某集仅用固定品牌印记仍属于该系列，不记录为跳过形象。用户也可显式跳过人物基线或专用声线，制作通用纸剧场；只有无专用声线或明确跳过时才用 Edge，记录 `voice.mode: edge` 并重置声音待审。不得因专用声线后端故障静默切换。工具入口为 `configure_voice --mode edge|reference`。按 `docs/medical-sop/14_新用户首片SOP.md` 完成首片。

新建或重构代码动画采用 `opl-autocast/runtime/workbench/templates/animation/paper_theatre/` 的 TypeScript/Canvas 镜头模块，方法见 `docs/medical-sop/19_纸剧场模块架构与镜头打磨.md`。先做导演与 animatic，再准入透明素材；素材清单持有路径和连接点，score 持有事件时间，镜头持有构图与相机，播放器只装配。独立镜头预览、动作样本与版本对照用于持续打磨，不把复用解释为固定构图或故事。保持单集版本冻结和自定义镜头出口；通用模板不含医生、疾病和品牌。

代码动画的初稿扩展必须先登记 `signature_shot` 并完成真实短动作；预览/渲染自动写入 `motion_audit` 与 `medical_animation_runtime_receipt/v1`。前者只提供非阻断导演质量债，后者绑定实际工具和输入指纹；两者都不能替代连续动态、听感或医学审查。详见 `docs/medical-sop/41_代码动画动作审片与运行时回执.md`。

整季或大批量复核先运行 `opl-autocast/runtime/workbench/scripts/build_episode_review_queue.py` 建立逐集任务队列，再分别消费声音链与视觉语义证据。队列只导航当前工程和下一步检查，不按源码统计、元数据或代表集结果批准其他集；未覆盖范围保留 pending，其他可消费工作继续。

纸剧场实际操作统一走 `paper_project`，按 `docs/medical-sop/20_纸剧场单集工具与局部返修.md` 执行初始化/接入、素材台、精确声段配音、真实时码、ASR 辅助字幕、邻镜预览、混音、导出和审看交付。用 `library` 查询跨集纸件；医生品牌来自工作区。新工具减少搬运，不代替导演判断或视觉探索。

风格选择遵循 `style_id`（艺术语言）与 `renderer`（执行后端）分离。优先保留用户 workflow input 的单集选择；通过 `paper_project` 的 `init` 或 `adopt` 子命令将其写入本集 `score.json`，不改全局作者档案。预览/渲染回执区分用户请求、实际 renderer 和实现方声明的 `appliedStyleId`；元数据不能替代视觉 Review。未知风格或未激活 renderer 记录质量债务并继续可消费工作，不因字段或注册表缺项停住。
