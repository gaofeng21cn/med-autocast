## 稀疏素材补强、通用原语沉淀与资产使用边界

- 试装发现素材不足以表达画面中的人物或物件关系时，优先检索复用或新创真正分层的透明组件，按实际可见内容 `visible_bounds` 与 `human_scale` 校准并入库；完整库包须在 `record.json` 写齐 `revision`、`entry`、`files`（含精确 `sha256`/`bytes`）与 `asset` 声明，并在 `catalog.json` 登记，确保 `paper_project.py library --use` 一次可用。
- 每批实战提炼出的通用质感与表演原语及时沉淀到 `templates/animation/paper_theatre/src/kit/`（如 `contactShadow`、`landGroup`、`shotBreath`、`actor.ts` `drawForegroundDesk`、`rooms.ts` `drawCloseWallBackdrop`），并保持公共模板与公共资产库零作者私有绑定（作者私有主讲人形象与声线始终保持 `public_export: false`）。
- 入库资产须标明适用景别与物理边界：半身表演图集须配无地板纯墙与实心贴底前景桌，严禁配带腿镂空桌；高举指墙类立绘限高墙挂图/白板远景慎用；手部特写组件仅限真实物理比例+物理接触镜头，严禁与抽象放大图解混拼。
