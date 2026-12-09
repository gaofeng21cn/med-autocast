---
name: medical-video-asset-curator
description: 保管、检索和策展医学代码动画的可复用纸件、环境、组件、动作与声音，保存版本、来源和审看边界。用于素材准备、跨集复用、交付后沉淀及清理前保全。
---

# 医学动画素材策展

人物登记同时保存设计身高与具体姿态的原图尺寸/哈希、身体段像素及对应长度，形成像素/厘米标尺。同一身份沿同一母版，不把同年龄/性别当同一人；未标定仅为候选。query→use→manifest 回读精确版本的 human_scale；旧版原件不覆盖，标定变化另建修订或绑定精确版本的注解。床椅外框不作为人体标尺，方法见人物与尺度契约。

同场人物先按身体体量配对，再排姿态和景别：相近地面/景深的成人核对头肩、躯干、四肢、椅面与脚底，不能按 PNG 外框等高或各自填满占位框。坐姿头顶应明显低于同体量站姿；带椅整件宽度不是身高。体型、身高与透视差异须在场景中可信，原件头身比失真就换/补素材。单件完整后还须做多人及坐站组合试装，并复核邻镜；详见人物与画面尺度契约的“同场人物”。

复杂对象按总览、解释近景和小尺寸简化版分别策展，沿用精确版本记录实际内容 bounds、用途、关系与不能读取的细节；只登记真实存在且看过的版本，近景图不能缩成简化版充数。试装检查人物、椅面、投影与手持物的共同关系，以及手机宽预览和动作极值；判断方法见[尺寸、复杂度与占比](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md#尺寸复杂度与占比的统一原则)。

人物准备先运行 `media_asset_library character-coverage`，再用 `query --character-role <角色> --pose <姿态>` 定位精确版本并看原件。覆盖表只说明登记候选，发型/服装不同的姿态不能冒充同一角色。新版本先真实 `use` 到小样项目，回读 `registration_readback` 和 manifest 的 bounds/anchors，再交导演试装；版本号遵循含载荷描述的原记录合同。锚点只登记真实部位和可见手，坐面在臀部承托边缘。进入初稿前运行 `scripts/first_draft_preflight.py --project <单集工程> --pretty`，把缺标定、程序拼片和小尺寸复杂对象保留为待审定位。完整方法见人物与尺度契约。

作者档案启用 `default_for_clinician` 时，所有医生身份、`generic` 查询、精确外库医生 ID 与自定义医生别名均解析到作者私有身份，缺姿态沿作者母版补齐，不退回公共医生。历史工程修订时建立独立版本，查询并真实取用作者精确姿态，更新源码和逐镜清单，再回读实际图像、锚点和身份；作者人物不进入公共 MAC 资产库。

先以明确的 `workspace_root` 和当前单集登记定位材料。方法见[素材保管与策展](../../../runtime/workbench/docs/23_可复用素材保管与策展.md)，实际调用见[工作台工具接入](../../../docs/workspace-adapter.md)。素材文件属于制作工作区，不复制进智能体源码或随包示例。

人物素材按[人物素材与画面尺度契约](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md)在剧本和分镜前准备。主要患者、家属、医生及儿童、老人、孕妇必须有完整、连贯的全身素材和当前动作姿态；圆头、梯形身体和独立四肢不是缺材时的默认退路。先建角色覆盖矩阵，再按身份、年龄、姿态、朝向和接触点入库；允许完整人物上的局部手部或附件层，不允许用几何色块临时拼出主要人物。

准备新故事时先查 `paper_project library --query`，再实际看候选图像和动作。区分环境板、透明主体、纸材固定件、静态参考与可运行组件；查到原工程材料不等于独立保管，也不等于适合当前故事。库只提供稳定起点，导演仍可以新创和替换，不因已有素材锁住故事。

选取值得再次使用的材料，登记能承担的动作、适用情境、来源/许可、限制、连接点、审看范围和质量债。按通用、选题、系列、作者标范围。具体品牌、个人形象和参考声线从作者/系列档案读取，不写死进通用 Skill，也不把原样例中的身份带给新作者。

入库前先判断它能怎样复用，不能把“已有PNG、有alpha、曾经上过片”当入选理由。需要独立运动的部件从生成前就分别准备：例如血糖仪与试纸、药瓶与瓶盖、袖带与主机。每件保留真实内容边界、接触点与朝向；分层包保存 `asset_bundle` 和装配说明，`media_asset_library use` 一次复制并登记全部部件。先在浅/深/彩底及实际装配关系中看过，才进入可复用候选；小样未覆盖的动态与医学范围仍待审。

完整纸景可作为后景，完整解剖图可作为结构总览，必须准确标明整体用途；它们没有分层时不能声称门窗、仪器或内部结构能独立运动。多物件合图如果承担的是多个独立动作，先拆出干净部件；缺少被遮挡内容、外围光晕严重或医学生成关系不可靠时重新生成/换源，不靠颜色阈值抹边或底板遮盖。无法提供明确复用操作的原件退出默认推荐；参考和被替代版本只留恢复来源，缺材时继续新创，不阻断 Stage。

图像用 `library --ingest-project --notes JSON` 独立保存原图及已有来源证据。组件、动作与声音用 `library --register JSON` 保存实际文件包：组件带冻结源码和依赖；动作带简短使用条件及可看样例；音乐保留原声/分轨/可编辑工程和许可，不把含旁白混音当 BGM。大音源或授权参考声线可保留唯一稳定位置，包里明确外部依赖。

归档复制后回读实际文件和来源，确认不依赖将被清理的原工程。`catalog.json` 及版本包是持久库；`index.json`、`index.html` 是重建投影。普通查询只读，用 `--refresh` 刷新完整看图库。保留旧 revision，新字节不能覆盖旧包；样例和文件存在不能补填艺术、听感或医学通过。

新集用 `library --use ID --revision REVISION` 显式复制，图像可给 `--asset-id` 指定本集 ID。保留来源审核，重置当前镜头审核；查看实际内容和透明边界后按画面平衡、认知关系、动作及邻镜调整尺寸，不统一图片外框。代码复制后由开发者显式接入，依赖缺项记清并继续其他可消费工作。

`uses.json` 和项目内素材引用帮助追踪复用影响；库升级不自动改旧片。拒用素材保留拒用理由，不推荐回用；一般材料欠项保留成功包并记录债务，不增加 Stage 启动门。交付后 `asset-curation` 汇总精选与经验，制作中也随时使用本能力。

交接给出实际库条目及精确版本、可看入口、已复制范围和未完成审查。经验抽取可迁移的方法，疾病细节和品牌参数留对应档案；清理前保全唯一素材与证据，避免把整片、依赖目录和帧缓存复制成素材库。

风格方法与具体故事分开保管。代码动作保存源码、kit 版本、依赖、命名事件、可看动作窗口及适用/失败条件；材质音保存原音或可编辑合成参数，不把含旁白成片当素材。`animation_lab` 的原创样例可学习技法，不能把通用植物符号、示例时码或技术通过当医学准入。具体方法见 [代码动画工作流](../../../runtime/workbench/docs/26_代码动画技法与风格工作流.md)。

透明图先检查实际RGBA和舞台合成，再判断外围光晕；原件保留，内容裁切可在代码里显式登记。保存内容bounds、动作样例和拒用修订原因，源图审核与当前镜头审核分别保管。被替换的几何占位件不再推荐为默认人物或医学结构。

“请求透明”与“真实透明”分别记录：查原件 alpha 分布与浅/深/彩底合成，区分不透明背景、假棋盘、内部破洞及外围光晕。登记实际内容 bounds、接触点、遮挡职责、医学用途/边界、来源/许可或生成回执与拒用原因；bounds 不自动决定认知比例。环境板可以不透明，运动层要可操作。问题单件重新生成或换合法来源，不用底板遮盖。方法见[初版质量流程](../../../runtime/workbench/docs/28_初版质量与高效返修流程.md)。

## 外挂库接入

跨工作区资产通过工作台 `workbench.yaml.asset_library.root` 指向外挂仓库。准备新集时先查询并实际查看载荷，交付后同步有复用价值的纸件、动作源码、BGM 分轨和失败原因；精确版本写入本集 manifest/uses。查询或同步不是启动门，外部库不可用时继续 Progress First。初稿前置动作见 `runtime/workbench/docs/29_医学视频资产库与初稿前置质量SOP.md`。


独立 `mac-media-assets` 是默认发现入口。动画制作先用 native `assets --library external --animation-reference --query <动作或视觉锚点>` 得到按可运行动作、代码组件、分层部件和环境排序的候选，再实际查看 `resolved_payloads` 的原图/动作与本库 Skill。它只提供可复用下限，`creative_ceiling=open`；按本集故事决定复用、适配、另找合法素材或 ImageGen 新创，不设复用率，也不让已有素材决定故事、构图、风格、镜头数或新效果。库缺失、无匹配或旧素材不合适时继续新创与其他工作，质量债随交接保留。实际取用用 `media_asset_library use --project <单集路径> --id <精确外库ID>`；取用动作/代码包后检查项目 `animation_references[]`，再沿用工作台版本包与 uses，复制后当前镜头重新审查；作者范围仍按作者档案约束。安装/发现方法见 `docs/media-assets-integration.md`。

公共同步只接收通用或选题范围的无品牌素材。作者专属形象、授权声线、品牌参数、签名音乐及带品牌的样片保管在私有作者工作区；公开前查看全部附带媒体，不以“不默认推荐”代替公开授权。外挂库发现优先使用当前受管理载体，避免回到已淘汰的旧缓存。

## 按故事发现、装配与声音选择

先用 `media_asset_library query --query <中文对象/情绪> --category <分类> --motion-action <动作> --story-role <叙事用途>` 查看候选；分类可用中文名或技术 ID。缺少标签仍看原件，不要求补齐字段才能继续。名称、同义词、动作和用途优先匹配，来源记录只辅助追溯。

`media_asset_library collections` 给出可重组装配、事件组合及独立配乐/拟音描述；`query --collection <ID>` 查组合内原件。装配集合不是固定场景，事件套件不是固定故事：导演可删改成员、调整视角和接触点、改节奏或新创。实际看随库 `tools/preview-engine/index.html` 的动作小样与 `audio.html` 的分轨/变体，网页用库根本地HTTP服务打开。

确定用途后 `use-collection --project <单集路径> --id <组合ID>` 按原精确版本分别导入部件，记录组合来源与本镜头待审范围；个别成员缺失只记录债务，已成功导入的不丢失。用可见内容 bounds、原图坐标接触点和实际装配调整比例，不能把透明外框相同当尺寸相同。

成熟度分别读原件、静态换底、组合试装、连续动作、医学和听感证据；一组小样的通过不批准另一组或整个原件的所有动作。配乐按情绪、速度、分轨密度、尾音和旁白空间选择，拟音只挂实际接触事件。登记的时长和格式不是听感批准。

新素材登记可附 `discovery` 标签：category、aliases、story_roles、actions等；外库同步保留人工策展发现层。几何绑定原件revision，换图不沿用旧bounds。缺少分类不阻断按标题、用途发现和新创。完整方法见随包 docs/32_资产发现与可重组事件SOP.md。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md)先判定保留必要性，再清理派生物或无损保留必要证据。严禁在单集目录长期留存项目级 `node_modules`（构建统一使用共享依赖池 `shared_node_deps`），收尾运行 `paper_project prune --apply` 或 `plan_workspace_retention check` 复核。源文件、来源/许可、当前输入、在制返修和问题单引用受保护；不可重建的唯一来源先保全。默认不跨集复制缓存、历史混音和整套审看片。

## 稀疏素材补强、通用原语沉淀与资产使用边界

- 试装发现素材不足以表达画面中的人物或物件关系时，优先检索复用或新创真正分层的透明组件，按实际可见内容 `visible_bounds` 与 `human_scale` 校准并入库；完整库包须在 `record.json` 写齐 `revision`、`entry`、`files`（含精确 `sha256`/`bytes`）与 `asset` 声明，并在 `catalog.json` 登记，确保 `paper_project.py library --use` 一次可用。
- 每批实战提炼出的通用质感与表演原语及时沉淀到 `templates/animation/paper_theatre/src/kit/`（如 `contactShadow`、`landGroup`、`shotBreath`、`actor.ts` `drawForegroundDesk`、`rooms.ts` `drawCloseWallBackdrop`），并保持公共模板与公共资产库零作者私有绑定（作者私有主讲人形象与声线始终保持 `public_export: false`）。
- 入库资产须标明适用景别与物理边界：半身表演图集须配无地板纯墙与实心贴底前景桌，严禁配带腿镂空桌；高举指墙类立绘限高墙挂图/白板远景慎用；手部特写组件仅限真实物理比例+物理接触镜头，严禁与抽象放大图解混拼。

## 多风格检索隔离与 2.5 头身剪纸资产策展（2026-12-07）

- **按 `--style` 检索不混用画风**：调用 `media_asset_library.py query` 时显式传 `--style papercut_theatre` 或 `--style paper_collage`；公共库未标 `style` 的历史水彩拼贴资产默认归入 `paper_collage`。涉及音效或配乐时（`--kind audio` / `--category sfx|bgm`），即使叠加了视觉 `--style papercut_theatre`，包装器也会自动放行 `shared_audio` 共享音频库而保持视觉件严格画风隔离。
- **108 槽位剪纸百科检索与分包摘要**：`media_asset_library collections` 同时返回 `packs` 分包清单与 `papercut_coverage`（风格契约与 108 槽位覆盖统计）；检索支持直接透传 `--pack papercut-core|papercut-studio`、`--pair-group <组ID>`（按正常/缓解/病理自动成对排序）、`--state-role`、`--topic`、`--system`、`--patient-task`、`--layering`、`--usable-for`，并支持向 `animation-reference` 透传 `--style`。
- **新风格与双文件 `puppet_rig` 登记/口型驱动及 1:1 病理对配准边界（2026-12-09 强化）**：双文件 `puppet_rig` 骨架包（`1225×1313` 图集 + `rig.json`）按 `asset_bundle` 登记在私有作者库 `assets/authors/<author>/library/`（`public_export: false`），公共通用剪纸纸偶（`puppet_*_papercut_v1`，含 `mouthVisemes: { closed, softOpen, midOpen }` 说话口型）通过 `media_asset_library use --project <单集路径> --id <精确ID>` 按 `asset_bundle`（`atlas.webp` + `rig.json`）一次导入并在 `src/kit/puppetRig.ts` 的 `cues` 说话窗口自动驱动口型（眨眼优先级高于口型，无 `mouthVisemes` 纸偶保持兼容）；新增 2.5D 卡纸剪纸构件统一采用纯 `#FF00FF` 洋红底、零文字、四周 `>=75px` 安全留白（禁向生图 JSON 传 `background="transparent"`）并经消溢色与 `alpha <= 10 -> 0` 清噪；同器官正常/病变对（`paired_organ_pathology`）必须采用「基准生成 → 锁外轮廓像素级 EDIT」双步法并实测 **Alpha IoU `>= 0.998`** 后入库，单集引用须写齐 `status: "approved_direct_use"` 与 `qa/asset_reviews/<id>.json`（`medical: true` 附 `medical_reference` + `medical_review`）。
