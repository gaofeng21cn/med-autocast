## AutoCast v2 反 PPT 立体医学纸剧场与初稿硬门禁（2026-12）

- **前置分镜契约 (`preproduction/storyboard.json`, `autocast_storyboard/v2`)**：初稿写 TS 前必先定义逐镜 `silent_read`（去字静音下可看懂的生理/临床物理事件）、`visual_mechanism`、`camera_mode` 与 `host_blocking`；超 `12.5s` 长镜严格沿 `score.cues` 气口做视觉切分，零音频重配漂移。
- **十大物理机关保底 + 自由医学 Canvas2D 探索无上限**：`theatreDirector.ts` 十大纸艺交互装置保底，同时鼓励编写 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 生理机制动画（动脉搏动与水银柱、肾单位钾钠旋转交换泵、黏膜上皮免疫屏障等）；禁用三栏 `ChecklistCard` 幻灯片（`<= 20%`，改用引线短签 `drawAnchoredObjectTag` 并避开左右走位纸偶白大褂边缘），纯英文集 (`papercut_theatre_en`) 必须从英文 `cue.subtext` 提取舞台标题/物签。
- **2.5D 运镜、v2 目标 IK 与 Dr.咩分层剪纸口型**：默认 `depth: "theatre"` + `cameraDirector.ts` 主动运镜（`>= 70%`）；`puppetRig.ts` v2 驱动 2D 目标 IK 注视与指物、双臂协同、12fps 进场步态及保留 `warm/focus` 眼神的 `dr_mie_papercut_fullbody_v1` 分层剪纸对口型，全片保留 `>= 20%` `offstage` 全屏机制特写。
- **同语种配音字幕 100% 逐字同源红线**：编写 `narration.json` 与编译 `score.json#cues` / `subtitles.srt` 时，普通话段 `cues` 必须 100% 逐字等于 `strip_annotations(text)`，英文及外语段下行 `subtext` 必须 100% 逐词等于外语配音 `text`（严禁把字幕写成摘要稿或缩写从句；长句一律按词界跨多条顺序字幕切分；仅粤语 `language: "yue"` 与显式 `allow_non_verbatim_cues: true` 风控合规替换豁免）。
- **初稿前置拦截与实测 50 分制审计**：`first_draft_preflight.py`、`audit-episode`、`emit-vault-bundle` 与 `paper_project.py build/render` 强制执行编译态逐字字幕核验、`anti_ppt_gate.py` 与 `evaluate_rendered_video_50pt`（绑定 `video_sha256` 落盘 `qa/visual_review_report.json`，废除硬编码高分）。
