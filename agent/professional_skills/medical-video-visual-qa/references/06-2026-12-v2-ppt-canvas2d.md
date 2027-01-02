## 2026-12 v2 初稿反 PPT 硬门禁与自由 Canvas2D 标准

- 构建前必有 `preproduction/storyboard.json` (`autocast_storyboard/v2`) 并通过 `first_draft_preflight.py` 与 `anti_ppt_gate.py`（`depth:"flat" <= 25%`、`camera >= 70%`、`ChecklistCard <= 20%` 禁连用、禁 `AUTO_SUBSHOTS`、纯英文集从 `cue.subtext` 取舞台英文标题防空标点或中文泄漏、`drawPapercutClinicFullRoom(c, 536)` 传有限数值 `floorY`）。
- 视觉层以 `theatreDirector.ts` 十大物理机关保底，优先用 `bespokeCanvasScenes.ts` / `freeform_canvas:*` 自由创作贴合病理生理的动态 Canvas2D 机关；`Dr.咩` 启用 `puppetRig.ts` v2 目标 IK 指物、12fps 步态、保留眼神的分层剪纸对口型及 `>= 20%` `offstage` 全屏特写；成片由 `evaluate_rendered_video_50pt` 实测帧内动态 `dM` 出具 `qa/visual_review_report.json` (`>= 43.0/50`)。
