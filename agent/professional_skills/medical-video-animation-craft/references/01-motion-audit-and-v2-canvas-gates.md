## 2026-10-18 全季返修经验：文字安全区与离屏标签

源码复查确认 `cardTitle` 曾把水平 `inset` 同时作为垂直内边距，短纸签因此只剩极小字形区域；现已分开水平/垂直安全区并将区域限制在纸件内。另一个待收口方案曾把离屏文字单独移回视口，但这样会让字脱离纸件，已撤去：`Stage.text` 保持导演的局部坐标，纸与字共用变换、遮挡与退场。近边缘需要可读时，调整整个纸件、镜头或同层排版，不偷偷移动字。新增或返修使用 `cardTitle`/`textBox`；这些源码修复不证明 89 集当前成片都已复核。

按实际依赖更新受影响的集：旁白或时码变更需 retime，动画源码/素材变更需 build/preview，声音变更需 mix，最终媒体变更需 render/package；只改方法文档不重渲染全季。布局与声音报告绑定当前产物；`audit_text_layout` 缺少 Pillow 时仍保留结构化报告。审计只提供定位，不替代逐集连续动态、完整听感和医学 Review。

## 2026-10-18 动作审计发现的逐镜处理

动作审计中的 `motion_phase_evidence_incomplete`、`long_motion_dead_zone`、重复事件、方向单一、代表镜头、承接物和转场告警先按定位材料消费。它们不是同数量的画面故障，也不能通过简单改事件名清零。对现有工程可运行：

```bash
python3 scripts/resolve_motion_audit.py --workspace <workspace>
```

该工具只汇集当前 Score 声明与实际引用，生成 work/review/ 下的待审材料；不写 Score，不读取源码/帧后假称动作已发生，不自动认证停留或跨镜连续性。历史 motion_director_evidence/v1 自动补写按未核实声明处理；不要为改变审计数量重渲染全季。真实画面改动后再重跑受影响构建/预览/混音/编码。

声明只帮助导航。是否已经发生、是否清楚和生动，必须查看真实动作及邻镜；没有发展与结果就改本集导演稿/实现，不能用 motion_quality_review 字段掩盖空洞。

## 动画实现与初稿防线指针

- **一等原语与人物表演引擎**：修订旧工程优先执行 `paper_project.py revise --from-project <old> --refresh-kit` 同步模板 `src/kit/*.ts`；桌面落地用 `kit/staging.ts`（`contactShadow()`、`landGroup()`），呼吸用 `kit/motion.ts`（`shotBreath()`），人物走 `kit/actor.ts`（`drawActorAtlas` / `drawActorPose` / `drawActorWalk`，禁异构全身立绘跨姿半透明 `blendWindow` 重影）。
- **半身实景与前景桌坐标系**：齐腰半身像配 `drawCloseWallBackdrop()` + 贴底实心 `drawForegroundDesk()`（`heading()` 置于 `stage.camera()` 外、自左上徽章右侧 `x >= 146` 起排）；利用 `drawForegroundDesk()` 返回的 `surfaceSafeBottomY` / `frontPanelCardTopY` / `wallSafeBottomY` 精确落位，绝不混用镂空 `desk()` 或把 `y=518..572` 结论卡压入字幕区。
- **透视、字效与字幕安全底线**：保持 `src/kit/overlays.ts`（`wrapCaptionLine`）与权威模板一致——已内置 `Intl.Segmenter("zh-CN", {granularity: "word"})` 与医学复合词词界保护双行折行，严禁逐集魔改；背景/道具容器设 `tracking=false`，平视镜不贴俯拍 `bg_home`/`bg_desk` 或未压扁大圆盘；360px 卡片用高不透明浅护底配深色无衬线粗体；对检验报告、资料夹、`skinRecord`、评估短签等低位大尺寸纸卡，编码阶段主动按卡片高度做字幕安全区夹紧（`y <= 548 - h / 2`），从源头避免字幕压主体返工。
- **构建与重构防错**：批量抽取或封装 `sprite()` 等图片绘制 helper 时，严禁在实现体内自递归替换 `stage.image(...)` 造成预览栈溢出；从旧工程 `revise` 派生后重编译前先清理可能继承只读属性的旧 `dist/` 目录，确保构建产物与最新源码一致。
- **宿主机渲染解耦与完整细则**：受控编码阶段仅做 `mix --reuse-from-project`、`build` 与秒级静态预检，将 Chromium `render` / `preview` 交宿主机并发脚本完成；其余坐标阈值与 13 条细则统一查权威文档[初稿动态表现与跨镜状态规范](../../../../docs/medical-sop/51_初稿动态表现与跨镜状态规范.md#十一人物自然表演引擎稳健自然默认策略与初稿实战防线)。
- **`papercut_theatre` 立体卡纸舞台、自适应排版与 2.5 头身骨架规范（2026-12-16 升级）**：新集优先复用 `templates/animation/paper_theatre/src/kit/papercutStage.ts`（`drawStackedCard` 三叠层卡纸与锯齿胶带、`drawWashiTape`、`drawPapercutHeading` `x=158`、`fitCanvasFontSize`、`drawFittedStageHeading` 保持完整语法标题按 Canvas `measureText <= 940px` 自动缩字避让左上徽标且**严禁 `[:22]` 半词机械截断**、`drawFittedPillTag` / `drawFittedChecklistCard` 分栏限宽自动缩字防 22–32 字临床阈值穿出纸边、`drawFittedStageNote` 深色底板自动切换 `#fff3d8` 高对比暖奶油亮墨而近景浅绿墙区 `y <= 480` 强制深松墨 `#163f3a`、`drawAspectMatchedReveal` 按宽高比容差归一化混合兼容 `768×768` 与 `860×860` 同比例 1:1 病理剪纸对；当正反病理素材固有宽高比不一致如方形外耳道剖面配宽幅内镜鼓膜图时，**严禁强行 1:1 叠化导致渲染期抛错或拉伸**，一律改用左右均衡并排的 `piece(...)` 或 `drawAdaptiveRevealOrCompare` 同时登记双素材 `bounds` 保持 `unused_asset_ids == []`）及 `kit/puppetRig.ts`（必须成套绑定 `1225×1313` `papercut-atlas.png` + `papercut-rig.json`，由 `first_draft_preflight.py` 同步执行 `puppet_rig_atlas_bounds_mismatch` 与 `G10/G12/G23_reveal_aspect_ratio_mismatch` 静态渲染前 `guardrail_lint`；近景 `read_down -> open_palm` 禁用竖拳并用 `clipBottomY` 藏起远拳，全身用 `armFarUpperRot` 下放远侧臂至胯侧并与 `-26°..-28°` 指卡单臂拉开 `>=120px` 高度落差）；新角色打包用 `media_asset_library.py precipitate --mode {desk,fullbody}`。

- **多语种舞台纯粹性、选择性双语字幕与零溢出卡片防线（2026-12-19 升级）**：① 纯外语双语字幕集（如 `Dr. Mie` 英文版）舞台画布（含左上 `brand.json`、标题、圆形/胶囊锚点徽标、清单卡与文献角注）必须保持 **100% 纯目标外语**，零中文锚点混杂；双语信息仅置于底部深胡桃木字幕台（`cue.text` 中文 + `cue.subtext` 外语）；② 面向中文观众的中外语混用集仅在外语示范句段挂 `subtext` 双语字幕，普通中文口播句保持单行 `<=20` 字纯中文字幕；③ `brandMark` 自适应拉丁品牌宽（`<=212px`），`drawFittedChecklistCard` / `drawFittedPillTag` 严格夹紧画框内侧 `edgeMargin=82`（右缘 `<=1198px`，三栏右卡 `x>=970` 限宽 `maxCardW=396`）并在单行 `17px` 超宽时自动按词界均衡折为双行，详见 [多语种配音与排版规范](../../../../docs/multilingual-production.md)。

## 2026-12 v2 初稿反 PPT 硬门禁与自由 Canvas2D 标准

- 构建前必有 `preproduction/storyboard.json` (`autocast_storyboard/v2`) 并通过 `first_draft_preflight.py` 与 `anti_ppt_gate.py`（`depth:"flat" <= 25%`、`camera >= 70%`、`ChecklistCard <= 20%` 禁连用、禁 `AUTO_SUBSHOTS`、纯英文集从 `cue.subtext` 取舞台英文标题防空标点或中文泄漏、`drawPapercutClinicFullRoom(c, 536)` 传有限数值 `floorY`）。
- 视觉层以 `theatreDirector.ts` 十大物理机关保底，优先用 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 自由创作贴合病理生理的动态 Canvas2D 机关；`Dr.咩` 启用 `puppetRig.ts` v2 目标 IK 指物、12fps 步态、保留眼神的分层剪纸对口型及 `>= 20%` `offstage` 全屏特写；成片由 `evaluate_rendered_video_50pt` 实测帧内动态 `dM` 出具 `qa/visual_review_report.json` (`>= 43.0/50`)。
