## 外挂库接入

跨工作区资产通过工作台 `workbench.yaml.asset_library.root` 指向外挂仓库。准备新集时先查询并实际查看载荷，交付后同步有复用价值的纸件、动作源码、BGM 分轨和失败原因；精确版本写入本集 manifest/uses。查询或同步不是启动门，外部库不可用时继续 Progress First。初稿前置动作见 `docs/medical-sop/29_医学视频资产库与初稿前置质量SOP.md`。


独立 `mac-media-assets` 是默认发现入口。动画制作先用 native `assets --library external --animation-reference --query <动作或视觉锚点>` 得到按可运行动作、代码组件、分层部件和环境排序的候选，再实际查看 `resolved_payloads` 的原图/动作与本库 Skill。它只提供可复用下限，`creative_ceiling=open`；按本集故事决定复用、适配、另找合法素材或 ImageGen 新创，不设复用率，也不让已有素材决定故事、构图、风格、镜头数或新效果。库缺失、无匹配或旧素材不合适时继续新创与其他工作，质量债随交接保留。实际取用用 `media_asset_library use --project <单集路径> --id <精确外库ID>`；取用动作/代码包后检查项目 `animation_references[]`，再沿用工作台版本包与 uses，复制后当前镜头重新审查；作者范围仍按作者档案约束。安装/发现方法见 `docs/media-assets-integration.md`。

公共同步只接收通用或选题范围的无品牌素材。作者专属形象、授权声线、品牌参数、签名音乐及带品牌的样片保管在私有作者工作区；公开前查看全部附带媒体，不以“不默认推荐”代替公开授权。外挂库发现优先使用当前受管理载体，避免回到已淘汰的旧缓存。

## 按故事发现、装配与声音选择

先用 `media_asset_library query --query <中文对象/情绪> --category <分类> --motion-action <动作> --story-role <叙事用途>` 查看候选；分类可用中文名或技术 ID。缺少标签仍看原件，不要求补齐字段才能继续。名称、同义词、动作和用途优先匹配，来源记录只辅助追溯。

`media_asset_library collections` 给出可重组装配、事件组合及独立配乐/拟音描述；`query --collection <ID>` 查组合内原件。装配集合不是固定场景，事件套件不是固定故事：导演可删改成员、调整视角和接触点、改节奏或新创。实际看随库 `tools/preview-engine/index.html` 的动作小样与 `audio.html` 的分轨/变体，网页用库根本地HTTP服务打开。

确定用途后 `use-collection --project <单集路径> --id <组合ID>` 按原精确版本分别导入部件，记录组合来源与本镜头待审范围；个别成员缺失只记录债务，已成功导入的不丢失。用可见内容 bounds、原图坐标接触点和实际装配调整比例，不能把透明外框相同当尺寸相同。

成熟度分别读原件、静态换底、组合试装、连续动作、医学和听感证据；一组小样的通过不批准另一组或整个原件的所有动作。配乐按情绪、速度、分轨密度、尾音和旁白空间选择，拟音只挂实际接触事件。登记的时长和格式不是听感批准。

新素材登记可附 `discovery` 标签：category、aliases、story_roles、actions等；外库同步保留人工策展发现层。几何绑定原件revision，换图不沿用旧bounds。缺少分类不阻断按标题、用途发现和新创。完整方法见随包 docs/32_资产发现与可重组事件SOP.md。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../../docs/medical-sop/50_媒体文件生命周期与存储治理规范.md)先判定保留必要性，再清理派生物或无损保留必要证据。严禁在单集目录长期留存项目级 `node_modules`（构建统一使用共享依赖池 `shared_node_deps`），收尾运行 `paper_project prune --apply` 或 `plan_workspace_retention check` 复核。源文件、来源/许可、当前输入、在制返修和问题单引用受保护；不可重建的唯一来源先保全。默认不跨集复制缓存、历史混音和整套审看片。

## 稀疏素材补强、通用原语沉淀与资产使用边界

- 试装发现素材不足以表达画面中的人物或物件关系时，优先检索复用或新创真正分层的透明组件，按实际可见内容 `visible_bounds` 与 `human_scale` 校准并入库；完整库包须在 `record.json` 写齐 `revision`、`entry`、`files`（含精确 `sha256`/`bytes`）与 `asset` 声明，并在 `catalog.json` 登记，确保 `paper_project.py library --use` 一次可用。
- 每批实战提炼出的通用质感与表演原语及时沉淀到 `templates/animation/paper_theatre/src/kit/`（如 `contactShadow`、`landGroup`、`shotBreath`、`actor.ts` `drawForegroundDesk`、`rooms.ts` `drawCloseWallBackdrop`），并保持公共模板与公共资产库零作者私有绑定（作者私有主讲人形象与声线始终保持 `public_export: false`）。
- 入库资产须标明适用景别与物理边界：半身表演图集须配无地板纯墙与实心贴底前景桌，严禁配带腿镂空桌；高举指墙类立绘限高墙挂图/白板远景慎用；手部特写组件仅限真实物理比例+物理接触镜头，严禁与抽象放大图解混拼。

## 多风格检索隔离与 2.5 头身剪纸资产策展（2026-12-07）

- **按 `--style` 检索不混用画风**：调用 `media_asset_library.py query` 时显式传 `--style papercut_theatre` 或 `--style paper_collage`；公共库未标 `style` 的历史水彩拼贴资产默认归入 `paper_collage`。涉及音效或配乐时（`--kind audio` / `--category sfx|bgm`），即使叠加了视觉 `--style papercut_theatre`，包装器也会自动放行 `shared_audio` 共享音频库而保持视觉件严格画风隔离。
- **108 槽位剪纸百科检索与分包摘要**：`media_asset_library collections` 同时返回 `packs` 分包清单与 `papercut_coverage`（风格契约与 108 槽位覆盖统计）；检索支持直接透传 `--pack papercut-core|papercut-studio`、`--pair-group <组ID>`（按正常/缓解/病理自动成对排序）、`--state-role`、`--topic`、`--system`、`--patient-task`、`--layering`、`--usable-for`，并支持向 `animation-reference` 透传 `--style`。
- **新风格与双文件 `puppet_rig` 登记/口型驱动及 1:1 病理对配准边界（2026-12-09 强化）**：双文件 `puppet_rig` 骨架包（`1225×1313` 图集 + `rig.json`）按 `asset_bundle` 登记在私有作者库 `assets/authors/<author>/library/`（`public_export: false`），公共通用剪纸纸偶（`puppet_*_papercut_v1`，含 `mouthVisemes: { closed, softOpen, midOpen }` 说话口型）通过 `media_asset_library use --project <单集路径> --id <精确ID>` 按 `asset_bundle`（`atlas.webp` + `rig.json`）一次导入并在 `src/kit/puppetRig.ts` 的 `cues` 说话窗口自动驱动口型（眨眼优先级高于口型，无 `mouthVisemes` 纸偶保持兼容）；新增 2.5D 卡纸剪纸构件统一采用纯 `#FF00FF` 洋红底、零文字、四周 `>=75px` 安全留白（禁向生图 JSON 传 `background="transparent"`）并经消溢色与 `alpha <= 10 -> 0` 清噪；同器官正常/病变对（`paired_organ_pathology`）必须采用「基准生成 → 锁外轮廓像素级 EDIT」双步法并实测 **Alpha IoU `>= 0.998`** 后入库，单集引用须写齐 `status: "approved_direct_use"` 与 `qa/asset_reviews/<id>.json`（`medical: true` 附 `medical_reference` + `medical_review`）。
