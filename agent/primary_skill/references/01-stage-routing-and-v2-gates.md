## Stage 定位与 Progress First

尺寸按当前观看任务分主焦点、支持组和背景：复杂核心给近景或拆解，小图只承担简单轮廓或已解释归档内容。以实际内容、对比、运动和画面重量排景，人物、椅面、投影与道具共同变换；用原尺寸、手机宽预览、动作极值和邻镜确认关系。统一观看原则，各集独立导演，不统一图片外框或构图；详细方法见 `docs/medical-sop/44_人物素材与画面尺度契约.md`。

真实人物同场必须先建立共同真实世界标尺：本集 `asset_manifest.json.scale_contract` 记录 `pixels_per_cm`、人物载荷 SHA、身体段/姿态标定和同场试装。新独立单集 `enforcement=required` 时，未标定人物不得进入粗动态；半身人物必须由桌椅或明确裁切承托。示意层不只包括器官/解剖图：`scale_mode=diagrammatic_structure|magnified_detail|data_visualization|symbolic_metaphor` 可按解释职责定比例；`document_flat` 与 `screen_content` 仍要把纸张/屏幕容器按物理关系排景。统一规则见 `docs/medical-sop/49_示意图分类与跨层排景逻辑.md`。这些图解层不参与人物身体标尺。方法见 `docs/medical-sop/48_人物同场真实尺度与图解层契约.md`。

纸剧场的视觉丰富度与配乐先从导演阶段联合设计，方法见 `docs/medical-sop/22_纸面舞台与声音导演.md`。完整环境板建立纸面空间，透明主体负责可见事件，前景提供真实遮挡；通用 scene 模块控制层序与布局，镜头保留创作自由。音乐支持曲库、明确许可的生成或本地原创演奏，现有 `paper_project mix --music-plan` 可混分轨并按实际旁白压低音乐。素材、声音与邻镜状态的 Review 持续进行，不增加脚本启动门；品牌动机、医生形象和声线仍从工作区读取。

Manifest 的六阶段路线是 `evidence-plan -> story-directing -> media-production -> visual-review -> meta-review -> review-handoff`；`asset-curation` 是交付后的可选集中沉淀，素材策展能力也贯穿制作。导演准备先查库并看实际原件/动作，制作中独立保存有价值的纸件、组件、声音与来源；清理前保全。由 `medical-video-asset-curator` 使用 `paper_project library` 的只读查询、独立版本包、看图库和精确版本复用；作者/声线母版仍在作者档案，医学、动态和听感状态不因入库升级。方法见 `docs/medical-sop/23_可复用素材保管与策展.md`。每个 Stage 的 prompt、专业 Skill、quality gate、工具和推荐产物可由 `agent/stages/manifest.json` 查询，动画风格与渲染器可由 `opl-autocast/runtime/workbench/templates/animation/styles/index.json` 查询。

能力包、`requires`、artifact envelope 和风格注册表是定位与交接建议，不是阻断流程的脚本 DSL。模型输出不完整、字段缺失、未列出的可消费材料或工具能力不足，优先保留已有结果、记录 `quality_debt`、`route_back` 或工具 blocker 并继续推进。工具失败时保留部分结果并物化可读诊断；OPL 可将诊断作为进度按默认路由继续。不能仅凭退出码、质量预算耗尽或材料不完整结束流程；只有连可读诊断都无法形成，或命中权限、身份/当前性、执行器不可用、明确人工决定和不可逆授权等真实硬边界时才停止。

Stage 返回尽量引用真实产物与版本/来源信息，给出质量债务和下一步建议；OPL 可提供的 `stage_run_ref`、owner receipt、typed blocker、human gate、route-back 与 memory 均以真实引用为准。推荐字段缺失时下游仍消费可用材料，不因返回 JSON 不完整而丢弃阶段进展。

区分领域报告与 OPL 运行回执：`stage_review_report`、`meta_review_report`、可读 `route_analysis` 是 Med Auto Cast 的普通审阅材料；OPL formal review receipt、owner receipt、typed blocker 和 Stage 转换由 OPL 按自身合同生成，不能在领域文件中伪造。只有终局 decisive Attempt 需要在 OPL closeout 中表达实际去向：`route_impact.stage_route_decision`；非终局 Attempt 的判断放在 `route_impact.stage_route_recommendation`。其 `decision_kind` 与 `target_stage_id` 面向 OPL 的声明 Stage ABI，不需要复刻成领域 JSON schema。终局路由缺失或不合 ABI 时，可消费产物保留、形成路由质量债并按 OPL 默认推进规则继续；不要把它改造成内容产物门禁。具体 Stage 去向由模型结合目标、产物和审查判断，框架只校验输出权威、形状和目标身份。

常规 Stage 由 OPL 按配置执行 `producer -> reviewer -> repairer -> re-reviewer` 质量循环。`meta-review` 是标记为 `cross_stage_meta_review` 的独立终审 Stage：单次综合判断患者目标、医学证据、导演意图、精确候选、声音/字幕/视觉一致性与阶段 Review 覆盖，并把缺陷回到最早 owner Stage；不再嵌套另一轮 formal review。它不替代医生审核，不签发 owner receipt、发布授权或 production-ready。

## 五小时级全季优化后的默认生产纪律

手绘拼贴初稿按 docs/medical-sop/42_paper-collage-mv制作方法适配.md 推进：同期语义变可见的小戏/科学关系，核心道具先看各状态，有角色才做重心/视线/表情样本；先把本集一段做深再审整集。动作有快慢与停顿，镜头/转场服务事件，不设数量配额或共用导演工厂。resolve_motion_audit 只读导出声明，不补写反应、承接或确认画面。中断按每集真实回执恢复；声明与批量成功不替代连续动态、听感或医学审查。

## AutoCast v2 反 PPT 立体医学纸剧场与初稿硬门禁（2026-12）

- **前置分镜契约 (`preproduction/storyboard.json`, `autocast_storyboard/v2`)**：初稿写 TS 前必先定义逐镜 `silent_read`（去字静音下可看懂的生理/临床物理事件）、`visual_mechanism`、`camera_mode` 与 `host_blocking`；超 `12.5s` 长镜严格沿 `score.cues` 气口做视觉切分，零音频重配漂移。
- **十大物理机关保底 + 自由医学 Canvas2D 探索无上限**：`theatreDirector.ts` 十大纸艺交互装置保底，同时鼓励编写 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 生理机制动画（动脉搏动与水银柱、肾单位钾钠旋转交换泵、黏膜上皮免疫屏障等）；禁用三栏 `ChecklistCard` 幻灯片（`<= 20%`，改用引线短签 `drawAnchoredObjectTag` 并避开左右走位纸偶白大褂边缘），纯英文集 (`papercut_theatre_en`) 必须从英文 `cue.subtext` 提取舞台标题/物签。
- **2.5D 运镜、v2 目标 IK 与 Dr.咩分层剪纸口型**：默认 `depth: "theatre"` + `cameraDirector.ts` 主动运镜（`>= 70%`）；`puppetRig.ts` v2 驱动 2D 目标 IK 注视与指物、双臂协同、12fps 进场步态及保留 `warm/focus` 眼神的 `dr_mie_papercut_fullbody_v1` 分层剪纸对口型，全片保留 `>= 20%` `offstage` 全屏机制特写。
- **同语种配音字幕 100% 逐字同源红线**：编写 `narration.json` 与编译 `score.json#cues` / `subtitles.srt` 时，普通话段 `cues` 必须 100% 逐字等于 `strip_annotations(text)`，英文及外语段下行 `subtext` 必须 100% 逐词等于外语配音 `text`（严禁把字幕写成摘要稿或缩写从句；长句一律按词界跨多条顺序字幕切分；仅粤语 `language: "yue"` 与显式 `allow_non_verbatim_cues: true` 风控合规替换豁免）。
- **初稿前置拦截与实测 50 分制审计**：`first_draft_preflight.py`、`audit-episode`、`emit-vault-bundle` 与 `paper_project.py build/render` 强制执行编译态逐字字幕核验、`anti_ppt_gate.py` 与 `evaluate_rendered_video_50pt`（绑定 `video_sha256` 落盘 `qa/visual_review_report.json`，废除硬编码高分）。
