## 动作证据前置与长任务复盘

第一次 animatic 后结合实际动作写清本镜变化、阅读停留和邻镜承接，声明不冒充已观察的证据。resolve_motion_audit 只读汇集当前声明，不补反应/落定或修改 Score；audit_motion 仅定位。批处理按单集 checkpoint 恢复，不能替代逐集真实审片。

## 四层诊断与分镜表演职责边界

- **先诊后切**。返修前用 `opl-autocast/runtime/workbench/scripts/first_draft_preflight.py --project <单集工程> --pretty` 核对素材和标定，再看当前预览和 Score 的 `cues`。需要拆长镜时，选与口播停顿和语义转折一致的切点，配合 `mix --reuse-from-project` 保持音轨零漂移。
- **自然下限与分镜节奏**：自然动作是下限、生动创意是上限；短镜（3–5s）最多 1 次自然转折（单姿停留 `>= 1.8s`），长镜（6–10s）最多 2–3 态；半身像配纯墙与贴底前景桌，不置于镂空桌后；急症开场 `0.4–1.8s` 内给清视觉警示与行动入口；缺标定配角标为 `scale_contract.enforcement: "advisory"`。
- **逐镜蓝图与患者安全语义**：批产导演稿先定 30–50 行可执行逐镜蓝图（景别、纸艺隐喻、平视透视背景、反例卡二分：`×` 配错误做法本身、`!` 配否定劝诫句、字幕禁拆否定词）；徽章避让（`x >= 146`）、前景挡板分层、道具透视与 `folder` 入袋边界见[初稿动态表现与跨镜状态规范](../../../../docs/medical-sop/51_初稿动态表现与跨镜状态规范.md#十一人物自然表演引擎稳健自然默认策略与初稿实战防线)。
- **`papercut_theatre` 默认立体剪纸剧场导演准则（2026-12-09 双擎创意/生图与防穿帮加固定型）**：新剧集默认选用 `style_id=papercut_theatre`（读取 `opl-autocast/runtime/workbench/templates/animation/styles/papercut_theatre/STYLE.md`，按 `2.5` 头身剪纸偶 + V4.1 Ultimate Cloning 自然声线 + `f0_guard` + 常规集 `55–65s` / `220–260` 字 / `6–8 beats` / `7–10 shots` 五幕骨架、急症 `00_` `35–45s` 排片，存量 `paper_collage` 旧集保持不动）。患者钩子、口播脚本（`、` 并列长医学词组须前置按自然语义拆成 `8–16` 字逗号短句并保持 `content/` 与 `preproduction/` 双端同步）、五幕具象隐喻蓝图与发布文案必须由高创意多模态主模型原生亲写（严禁外包给保守纯编码模型导致教科书腔与同构三卡 PPT）。近景半身用 `drawPapercutCloseClinicRoom`（无地板纯墙）+ `drawPapercutDesk` 实心前景桌（`read_down -> open_palm`，禁用竖拳，借 `clipBottomY` 藏远拳；浅墙区 `y <= 480` 收尾字用深松墨色 `#163f3a` 禁用浅奶色 `cream`）；全身用 `drawPapercutClinicFullRoom`（地板+踢脚线+窗景）+ 四腿落地矮桌，用 `armFarUpperRot` 让远侧紫表手垂落胯侧，`point_card` 单臂斜向 `~26°–28°` 指卡与下垂臂拉开 `>=120px` 垂直间隔；实体对照撤除圆盘与白框直立木桌面，桌右立牌落在裸露桌面并带梯形底座+A字折翼；错落对比/反例双卡第 0 帧同显防半屏空等。

## 2026-12 v2 反 PPT 硬门禁、十大物理机关保底与无上限自由 Canvas 探索契约

1. **强制前置分镜（`preproduction/storyboard.json`, `autocast_storyboard/v2`）**：在编写 TypeScript 动画代码前必须先落盘逐镜配方，包含 `silent_read`（`?clean=1` 去字静音下可辨认的物理/生理动作事件，`>= 10` 字）、`visual_mechanism`、`camera_mode` 与 `host_blocking`。
2. **保底下限 + 无上限自由探索**：
   - `theatreDirector.ts` 十大物理纸剧场交互装置与 `actions.ts` 十一项纸艺动作（翻页病历、展开图谱、动平衡天平、双层剖面折叠揭秘、1.48x 真实圆镜放大、展开时间卷轴、物理撕纸反例对照、多米诺因果台、线索板、临床仪表盘）仅作为**最低质量下限**；
   - 鼓励 AI 导演与动画师围绕具体生理/病理机制自由创作**专属程序化 Canvas2D 动态机关**（`drawBespoke*` / `freeform_canvas:*`，如血管压力搏动计、肾单位钠钾交换泵、气道黏膜屏障开合、代谢节律钟等），效果优先于批产效率。
3. **反 PPT 硬门禁（`anti_ppt_gate.py`，已接入 `paper_project.py build/render`）**：
   - `depth: "flat"` 占比 `<= 25%`（默认启用 2.5D `depth: "theatre"` 暗盒视差与 `cameraDirector.ts` 主动运镜 `>= 70%`）；
   - `ChecklistCard` 占比 `<= 20%`，严禁相邻两镜连用或跨镜复制文字；局部标注优先用 `drawAnchoredObjectTag` 短签引线指物；
   - 严禁 `AUTO_SUBSHOTS` 克隆 `render()` 伪造切镜；
   - `Dr.咩` 走位须覆盖 `>= 3` 种空间模式（左右走入、讲台近景、`>= 20%` `offstage` 全屏医学机制特写），启用 `puppetRig.ts` v2 目标 IK 注视与指物、双臂协同、12fps 步态与保留 `warm/focus` 眼神的分层剪纸对口型；
   - **同语种配音字幕 100% 逐字逐词同源**：`narration.json` 中普通话配音段的 `cues` 必须与 `strip_annotations(text)` 100% 逐字一致，纯英文/外语配音段的下行 `subtext` 必须与外语配音 `text` 100% 逐词一致（严禁摘要改写、删减修饰语或 `...` 截词；超长句按词界拆多条连续字幕）。
   - 成片必须通过 `evaluate_rendered_video_50pt` 实测帧间动态与视觉密度 50 分制审计（`qa/visual_review_report.json` 绑定 `video_sha256`，废除硬编码高分）。
