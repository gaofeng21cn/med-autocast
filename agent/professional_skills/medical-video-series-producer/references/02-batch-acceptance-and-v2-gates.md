## 初稿质量与资产复用

批量系列制作在导演稿前先查询外挂医学视频资产库，先完成代表镜头和完整代表集 animatic，再扩展同类镜头；按内容 bounds 和认知比例重新布局，不复制整套构图。资产库仅提供稳定下限，缺库、缺样例或质量债不阻断不依赖该缺口的 Stage。

## 主题与集名交付

用户交付采用系列展示名和“集号_标题”目录，英文 series_id/episode_id 留在内容、制作、Stage 交接和内部 manifest。系列规划时登记 delivery.display_name，首次交付登记 delivery.episode_dirs；已交付名称固定，正文或标题修订不自动改路径。总入口为 publish/观看与发布.html，各系列统一观看页与全季文案合集，不以制作批次、日期或版本组织用户目录。

单集包器共享 delivery_layout.locations，更换后保持同一用户目录并刷新导航。publish_catalog 负责实际导航、只读链接检查和显式可恢复迁移；旧版与批次入口归 archive，指针和审看记录归 deliveries。缺少名字或导航仍保留有效候选与诊断，不升级审核状态，也不重编码未变媒体。方法见[用户交付目录与导航](../../../../docs/medical-sop/30_用户交付目录与导航SOP.md)。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../../docs/medical-sop/50_媒体文件生命周期与存储治理规范.md)区分**制作态过程数据**与**必存权威数据**（`working` → `sealed` → `retired`）。严禁在单集目录单独执行 `npm ci`/`npm install` 生成项目级 `node_modules`，统一通过 `paper_project build` 复用工作区共享构建依赖池（`.cache/node-deps/<fingerprint>`）；单集审看收尾运行 `paper_project prune --apply`，正式交付验收后运行 `paper_project seal --apply` 转入封存态（后续返修或构建会自动 `hydrate` 还原）；批次结束后运行 `project_lifecycle optimize --apply`（一键完成常规清理、退役修订谱系归档退场、交付备份限额裁剪、批量封存、APFS CoW 物理块去重与可选 `--include-work-prune`），并以 `plan_workspace_retention check` + `project_lifecycle report` 核对膨胀项归零。源文件、来源/许可、在制返修和问题单引用受保护；不可重建的唯一来源先保全。

初稿逐集消费[重拍经验与初稿进化](../../../../docs/medical-sop/50_纸剧场重拍经验与初稿进化.md)：核对相邻集实际故事、构图与事件、手物接触、现实尺度和图解层；缺失或低质量主体用 ImageGen 补透明原件，并在浅、深、彩底实际合成看边缘；去除“非真实影像”等无医学作用文字。完成后填写单集经验沉淀卡 (`opl-autocast/runtime/workbench/templates/series/09_episode_experience_note.md`)，把真实证据、可复用范围和失败条件带入下一集。

## 稳健自然批次验收、修订同步与精确分层台账

- 新制作或返修批次统一采用 `paper_project.py revise --from-project <old> --refresh-kit` 同步模板 `src/kit/*.ts`；纯视觉或分镜说明更新时 `mix --reuse-from-project <old>` 自动唤醒脱水源工程并保 `audio_sha256` 零漂移；交付后及时执行 `project_lifecycle.py verify-rollback`、共享全局资产哈希索引的高速批量封存 `project_lifecycle.py seal --project <p1> --project <p2> ... --apply`（或 `paper_project.py seal --batch-project ... --apply`，一次构建 `global_index` 避免逐集子进程重复全盘哈希、内置单集文件互斥锁防并发池重叠竞争、并在 `storage-hydration.json` 原子落盘后一并清理重渲残留的旧版 `out/review-*.mp4`）与 `project_lifecycle.py pin-delivery`。
- 批次验收回看各集当前预览，检查换姿、人物承托和推镜时的标题裁切，按实际审过的版本统计。
- 整季批产按「确定性脚手架与封存 → 轻量导演蓝图 → 系列互斥编码（单工程 `workbench.yaml` 单写者、`--output` 锚定单集目录；独立沙盒试验传 `--no-register` 免改 `workbench.yaml`）× 双 GPU 语音合成后接 `opl-autocast/runtime/workbench/scripts/paper_project.py mix --workers 4` 并行对齐混音 × 宿主机确定性并发渲染与机检（正式 QA 预览严禁传 `--clean`，必核 `primary_view === "final"`）→ 短生命周期视觉 QA（50 分制 `>= 40` 且单项 `>= 7`）」流水线收口；新集默认绑 V4.1 Ultimate Cloning 声线 + `f0_guard` + per-beat 响度对齐 + `align_narration` 与三项声学硬门禁（`f0_p98_max < 295 Hz`、`f0_med_span < 35 Hz`、`rms_span <= 2.2 dB`）；每波开拍前先同步并按 `--style papercut_theatre` 检索公共资产库，收尾执行 RSI L1–L4 沉淀并双向回哺工作台与智能体规范。具体舞台与视觉规则参见[初稿动态表现与跨镜状态规范](../../../../docs/medical-sop/51_初稿动态表现与跨镜状态规范.md#十一人物自然表演引擎稳健自然默认策略与初稿实战防线)。

## 2026-12 v2 初稿反 PPT 硬门禁与自由 Canvas2D 标准

- 构建前必有 `preproduction/storyboard.json` (`autocast_storyboard/v2`) 并通过 `first_draft_preflight.py` 与 `anti_ppt_gate.py`（`depth:"flat" <= 25%`、`camera >= 70%`、`ChecklistCard <= 20%` 禁连用、禁 `AUTO_SUBSHOTS`、纯英文集从 `cue.subtext` 取舞台英文标题防空标点或中文泄漏、`drawPapercutClinicFullRoom(c, 536)` 传有限数值 `floorY`）。
- 视觉层以 `theatreDirector.ts` 十大物理机关保底，优先用 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 自由创作贴合病理生理的动态 Canvas2D 机关；`Dr.咩` 启用 `puppetRig.ts` v2 目标 IK 指物、12fps 步态、保留眼神的分层剪纸对口型及 `>= 20%` `offstage` 全屏特写；成片由 `evaluate_rendered_video_50pt` 实测帧内动态 `dM` 出具 `qa/visual_review_report.json` (`>= 43.0/50`)。
