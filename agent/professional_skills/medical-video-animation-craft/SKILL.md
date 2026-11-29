---
name: medical-video-animation-craft
description: 把医学视频导演稿落实为可控的本地代码动画，选择媒介技法，打磨路径、镜头、材质、事件声音和可复用动作。用于 JavaScript/TypeScript 镜头实现与局部返修。
---

# 医学代码动画制作

真实短预览前读取 `first_draft_preflight.py` 或构建输出的 `interaction_source`，按镜号复核位移与支撑。纸与字共用变换，笔尖和笔迹共用路径，纸页、整支笔及前景的运动范围给正文留出空间。 [初稿前置检查](../../../runtime/workbench/docs/45_初稿质量经验与前置检查.md#历史返修回流到新集初稿)。

同步落实[初稿动态表现与跨镜状态规范](../../../runtime/workbench/docs/51_初稿动态表现与跨镜状态规范.md)：跨镜复现的核心道具/报告使用单一状态真源派生可见状态；带质量感的位移与多目标跟随优先用 `kit/motion.ts` 的闭式确定性弹簧 `springMove`/`springTrack`（或 `tracks.ts` 的 `ease: "spring"`），降权让位用 `demotePose`（牢记 `occupiesSlot: true` 不与新主体抢槽），特写推近用 `focusOn` 避开底部字幕带，静图微动用 `gentleDrift` 避免镜尾刹停，锚点前用 `revealWindow` 严格不显形；细密纸纹放屏幕静态层，整组缩放须验算实际字号，计数不闪出未核实中间医学数值；视觉打击点与拟音共用 `score.shots[].events` 且关键揭示落句间气口；局部返修先声明“改/保契约”，改动动作相位或音频偏移即失效受影响窗口旧同步结论。

代码表演提示放在本镜 `score.shots[].performance[]`，每项含 `actor_id`、`asset_id`、真实 `start`/`events` 锚点、可选偏移和作者素材支持的 `pose`。`kit/acting.ts` 解析当前时间，人物 helper 将实际姿态与画格追加到 `ShotContext.performanceStates`，播放器导出 `window.__state.performance`，预览的 `state_trace` 保存真实调用。缺事件、素材或映射就回到导演/实现修复；不要在源码硬编码第二套时码。

新动画把主角表演接到真实代码：按导演的情境选择同身份表情、视线、朝向与姿态，落实转头、读资料、抬手或递接的中间状态、接触和停顿。取用已有动作后核对本集实际入口、素材载荷和命名事件，避免只登记或复制。整体平移、缩放、倾斜只完成调度，不冒充人物自身表演；微动按语境使用。先看代表短动作和邻镜，保持脸、身体体量、脚底/椅面及手持物连续；方法见[角色表演与灵动性](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md#角色表演与灵动性)。

人物尺度同时绑定设计身高、具体原图尺寸/哈希和姿态身体段标定。`Stage.humanImage` 用“场景像素/厘米 ÷ 原图身体段像素/厘米”等比缩放；同场相近景深共享尺度。坐姿可见高度、床椅外框都不是站立身高。缺标定记 pending，继续补素材或独立工作；不凭身高字段批准比例。详见人物与尺度契约。

同场人物先按身体体量配对，再排姿态和景别：相近地面/景深的成人核对头肩、躯干、四肢、椅面与脚底，不能按 PNG 外框等高或各自填满占位框。坐姿头顶应明显低于同体量站姿；带椅整件宽度不是身高。体型、身高与透视差异须在场景中可信，原件头身比失真就换/补素材。单件完整后还须做多人及坐站组合试装，并复核邻镜；详见人物与画面尺度契约的“同场人物”。

人物替换同时迁移动作接口：逐项追踪旧 `q.right`、`q.left`、`awake` 等动作参数是否被新 helper 实际读取，并改变了可见姿态/动作。未支持的参数删改接口和调用；需要的动作补真实同身份姿态、状态切换或真实接触层，再核对动作前中后及邻镜，并同步 Score/导演稿。参数被接受、编译通过或固定 PNG 进入画面都不能证明举手、换手或睁眼已经发生；详见人物契约的“替换人物时同时迁移动作接口”。

缩放或换完整人物后，把人物、椅面、投影和接触层作为关系组重排；裁切、缩放与相机改变时共同更新锚点，不沿用旧纸偶原点或残留手片。复杂核心用足阅读面积，支持组和背景保持层级，小图改用简单轮廓或已解释归档图。按[尺寸、复杂度与占比](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md#尺寸复杂度与占比的统一原则)看原尺寸、手机宽预览、动作极值与邻镜，不统一各集构图。

首次短预览用本镜实际载荷与层序试装，查看人物接近、承重、落定和遮挡最大处。修改姿态、家具、翻转、机位或前景后，复看对应动作与邻镜。见[朝向、承托与遮挡的首次试装](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md#朝向承托与遮挡的首次试装)。

人物取用后先看回执 `registration_readback` 与本集 manifest 的 bounds/anchors；复制完整仍须试装人物、椅面、手与器械，检查动作前中后。缺姿态先补同一母版的完整替代姿态，不用拉伸肢体或几何拼人补缺。左右手按原件定义，裁切/缩放/旋转共同变换锚点；复杂小图换近景、拆分或简化素材。

拼贴表演按[纸剧场制作方法适配](../../../runtime/workbench/docs/42_paper-collage-mv制作方法适配.md)制作：先检查核心道具各状态与中间姿态，再实现重心/视线先行、手到后物件随动、局部反应和结果停顿。用不同动作时长与保持关键帧避免全程慢慢变形；无人物的科学关系可以稳定呈现。镜头/转场接真实事件，不用随机微动刷动作量。可运行原创小戏：animation_lab create --study followup_bag --project <新目录> --complete；不是跨集导演模板。

人物实现先读[人物素材与画面尺度契约](../../../runtime/workbench/docs/44_人物素材与画面尺度契约.md)。主要人物必须使用完整人物素材或预先制作的完整姿态，通过 `Stage.image`/本集 `img` 接入；不得用 `oval`、`tornEllipse`、`poly`、`cutout` 临时拼圆头、梯形身体和四肢代替患者、家属、医生、儿童、老人或孕妇。代码可以补袖口、真实接触的手部、道具和附件，但主体身份、轮廓和连接必须保持完整。

当目标系列作者档案启用 `default_for_clinician` 时，所有医生身份、性别别名、generic、旧公共医生 ID 与自定义医生别名均使用当前作者私有姿态，具体人物读取目标作者档案。缺姿态沿同一母版补齐，不替换成公共医生，也不复制作者冒充多人。构建前回读源码实际素材 ID，预览后核对载荷、身份和身体尺度。

人物中景需能读清脸、手和必要身体关系；复杂医学结构必须按叙事重量占足画面，缩得过小就换近景、拆成连续动作或使用更简洁结构，不靠标签说明。`scripts/audit_character_and_scale_contract.py` 只给待审定位，最终按职责、复杂度、接触和画面重量判断。

新增纸上标题、标签和正文用 `Stage.label` 或 `textBox` 绑定真实局部安全区；`Stage.text` 是底层绘字，不承担自动排版。`audit_label_contract` 定位旧项目仍绕过区域的调用，实际越框、笔杆/夹子遮字及字幕冲突仍在正式预览中确认；不凭统计批量改位置。

动画新标准的单一入口是 [纸剧场动画新标准总纲](../../../runtime/workbench/docs/38_纸剧场动画新标准总纲.md)：工程事实（资源、构建、版本和引用）由工具核对；基本表意、连续动态、声音和医学含义必须由逐集 Review 确认；故事、分镜、构图、纵深和情绪仍由本集独立导演决定。总纲管统一口径与流程骨架，本 Skill 管实现技法。机器结果不能代替语义或听感批准。

先消费当前导演稿、可用素材、实际声段与本集 score；故事、医学事实与作者基线由原职责持有。实现支持导演意图，不让模块库存决定故事。默认是 Canvas 手绘拼贴纸剧场，renderer 与风格分别选择；视频模型仍只在用户显式选择时使用。

读 [代码动画技法与风格工作流](../../../runtime/workbench/docs/26_代码动画技法与风格工作流.md)，按本次选定风格加载 [风格目录](../../../runtime/workbench/templates/animation/styles/index.json) 中的 STYLE.md。它说明材质、动作、镜头、声音与失败模式；样例故事只用于看技法。新风格允许自由设计，现有七种研究不代表穷尽风格或医学生产资格。

先把一个最有解释力的镜头做成真实风格帧与短动作，现场看原尺寸，再逐镜扩展。路径绘制用 `kit/paths.ts` 的 measurePath/trace/pointAt，镜头/物件轨道用 `kit/tracks.ts`；接触后的 settle 衰减到静止。纸材、透明叠色、网点和固定件用 `kit/materials.ts`，或直接自定义 Canvas。对象可以 on-twos，镜头和声音保留主时钟；不为风格感持续抖动所有层。

每集扩展完整镜头前，先运行 `scripts/first_draft_preflight.py --project <单集工程> --pretty`，确认人物完整性、姿态标尺、复杂对象阅读面积和动画参考接线已经进入可读质量债；再确认 Score 登记了 `signature_shot` 或 `representative_shot`，并先看该镜头的真实风格帧与短动作。制作或预览时调用 `scripts/audit_motion.py`；它只报告动作阶段缺口、事件死区、配方/事件重复、方向多样性和跨镜承接质量债，所有发现均保持 `blocks_stage_progress=false`。正式预览和渲染还应回读 `medical_animation_runtime_receipt/v1`，确认本次实际读取的 Score、bundle、素材、声音和工具版本。

构图由实际物件内容、认知主次与空间关系控制。PNG 透明外框和 bounds 帮助排除留白，不能自动决定物件大小。图层遮挡由容器/舞台局部层控制，接触点由素材登记或审定路径给出；医学生物结构不可由通用植物样例或自动生成路径代替。

症状标记、探头与器官焦点绑定原件实际结构的局部锚点，再随原件裁切、缩放和旋转共同变换。高幅全身图的颈部不能按显示宽度估算；同一标记 helper 用于咽喉、皮肤、手脚时分别核对真实部位。修了实现后同步本集导演稿与 Score 的旧动作描述，避免下一轮重新引入已否决的动作。检查该标记的出现、中间移动与最后落点，不靠文字声明纠正落错的图形。

文字先区分纸上排版与独立题注。纸件、标题条与文字共享局部变换；`kit/labels.ts` 的 `textBox` 明确宽高，`cardTitle` 只使用以当前原点为中心的真实纸件尺寸。按实际字形量宽高、在可读下限内缩字/换行，仍放不下则保留完整字与 `fits:false` 交导演重排，不截字、不许诺“永不溢出”。纸夹留边、铅笔按笔尖定位、封面与插页保持正确层级；检查整个进入路径是否扫过旧标题。先看原尺寸帧确认归属再改具体 helper，源码相邻与包围盒不猜 owner，不批量居中。全季定位用 `audit_text_layout`，疑点是可消费质量债。见[纸片文字与遮挡SOP](../../../runtime/workbench/docs/37_纸片文字对齐SOP.md)。

画面与声音共用 `score.json`：重要接触、揭示和落点用命名事件驱动。声音调色板供导演选材，注册声音资产优先于程序合成音；合成音只是可运行的试作下限。允许静默与有目的的 J/L cut，不要求所有动作响。旁白沿用授权本地声线，动画工具不改 VoxCPM2/Edge 策略。

通过 [工作台入口](../../../runtime/workbench/docs/20_纸剧场单集工具与局部返修.md) 的 `animation_lab list` 查风格；`animation_lab create --project <新目录> --complete` 生成独立原创样片、源码、无旁白音效轨、帧、strip 和 MP4。用于学习与验证，不能覆盖真实单集或作者配置。实际单集沿用 `paper_project` 做局部预览/正式渲染，随机 seek、预览和编码必须同源。

审片顺序按问题选择：首帧与关键接触、完整动作、邻镜、正常速度整片与去文字。preview 的 text_observations 和 layout_findings 是定位线索；字体、背景对比、画面含义、阅读节奏与完整听感仍由 Review 判断。字段缺失或风格不理想记质量债并继续可消费工作，不让脚本替艺术审判。

有价值的模块连同冻结源码、依赖版本、score 事件、可看样例、适用与失败条件交素材策展保存；样例通过不能自动批准另一集。实际素材、个人声线和成片保留在工作区。外部方法 provenance 在风格目录 SOURCE.md；复制第三方代码/素材时另保留逐件许可。

纸件容器用 paperFolder 等模块控制自身遮挡，尺寸依实际内容设计；完整打开后检查是否仍遮住资料。翻页与收纳动作结束必须留下正确状态。医学路径从真实来源与当前解剖关系审定，不能用自动曲线补缺；可先通过同源纸件分层揭示继续制作。短闪点、按压和记录共用 score 命名事件，不维护第二份时码。具体返修边界见代码动画工作流。

源码、素材、Score 或品牌变化后，通过 `paper_project build`（自动使用工作区共享依赖池 `.cache/node-deps/<fingerprint>`，禁止在单集目录单独跑 `npm ci`/`npm install` 生成项目级 `node_modules`）重新构建，再 preview 当前受影响窗口/邻镜，最后 render；不绕过已存在的构建输入绑定。退出码为0可能只有诊断，回读本次 preview.json、实际帧与 out/current.json 指向的 MP4，不沿用旧帧或旧审核。单集返修收尾运行 `paper_project prune --apply` 清理冗余缓存并留回执。可运动素材先查真实 alpha 和多底色合成；静态环境可不透明。具体前置交接与返修见[初版质量流程](../../../runtime/workbench/docs/28_初版质量与高效返修流程.md)与[媒体文件生命周期规范](../../../runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md)。

完整纸景不能掩盖空洞事件；真实构图先排查桌边色带、抽象占位物、无来源遮挡与资料相互覆盖。重复排时保留相同音轨已采用的字幕时码；既有漂移用明确编辑参考修复，不重配未变声轨。具体方法见初版质量流程。

真实纸景中的字幕按实际背景对比与纹理检查，默认优先字色/细描边，不用大色带补救。道具按实物身份设计，不能把烟草、补充食品、药物和不同样本都画成同一瓶形再换标签。有限抽帧发现问题时局部返修；新母版须重新构建、预览、编码并回读当前登记，范围与待审见初版质量流程。

每一集必须拥有自己的故事、导演稿、分镜和镜头实现；跨集只共享动画原语（kit）和纸件资产，不允许共享导演。系列级镜头工厂（six_shots/hypertension_shots/story_shots 之类）不是可选项，而是架构错误：它让同一系列每集用同样的空间与节奏，把 89 集压成 11 集。写新集时新建本集 `episodeshots.ts` 与 `scene_directions.json`，可以 import 词汇层（organ/page/paperFolder/nightSpace）与 kit 原语（arc/place/contactShadow），禁止 import 其他集的镜头文件。`scripts/check_episode_independence.py` 只定位逐字复制与共享镜头实现，再核对真实 import 和职责；哈希不同不证明故事独立，通用原语相同也不构成导演不合格。跨集共享整篇导演实现仍须拆回本集。详见 [逐集独立导演与系列资产分层SOP](../../../runtime/workbench/docs/34_逐集独立导演与系列资产分层SOP.md)。

相机运动不能代替物件关系和真实变化。`Stage.camera()` 对整幅画面施加同一变换，不能据此宣称存在景深；前景视差、纸纹罩染和持续运动都是按本镜语义选择的技法，不是每镜必有的门。`kit/staging.ts` 的 `foreground()`、`paperWorld()` 及 `Shot.depth` 只在确实帮助空间、媒介或注意力时启用。操作、交接、翻页等有物理接触的镜头检查准备、接触、反应与落定；静态科学关系、持续观察、生活情境或局部变化选择适合本集的动作和停留，不硬套同一弧线。动作时点读 `beat.events` 而非猜 `t`。详见[纵深与媒介统一](../../../runtime/workbench/docs/35_纸剧场纵深与媒介统一SOP.md)与[逐集表意与段首完整性验收](../../../runtime/workbench/docs/39_逐集表意与段首完整性验收.md)。

逐集返修先读本集导演稿、实际候选和上一轮 Review，明确“观众应看懂什么、当前画面实际表达了什么、最早缺口在哪里”，再决定局部修复、重写镜头或保留候选。`scripts/evaluate_episodes.py` 只用于导航源码、汇总诊断和发现可疑集，不能用分数阈值决定“需重写/合格”，也不能代替逐集观看。批次只用于排期与验收，不用于共享导演实现：每集独立读 beats 与 directing、写镜头并查看当前渲染的精确首帧、动作关键姿态、结果、邻镜及正常速度。发现表意含糊时优先回到导演稿和素材身份，不能靠再加标签、线段或色带补救。源码统计与观感冲突时保留诊断，以逐集语义审片决定返修。详见[逐集评估与独立改写](../../../runtime/workbench/docs/36_逐集评估与独立改写SOP.md)与[逐集表意与段首完整性验收](../../../runtime/workbench/docs/39_逐集表意与段首完整性验收.md)。


独立 MAC 资产库默认先查原件：`python3 scripts/media_asset_library.py query --query <视觉锚点>` 返回真实原件、动作和独立 Skill 路径；查看后决定复用、适配、另找合法素材或新创。人物查询先用角色、年龄和动作同义词，例如“孕妇/老人/儿童/医生/坐姿/步行/接取”，再实际看原件。不设复用率，也不让库里的构图和故事锁住新片。`ensure` 在安装时自动获取或复用，访问失败继续新创；`use --project <单集路径> --id <精确外库ID>` 接到本地版本包与 uses，当前镜头重新审核。方法见工作台 docs/31_MAC独立资产库接入.md。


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

## 一等触感与自然表演原语及初稿防线

- **模板一等原语优先**：修订旧工程优先用 `paper_project.py revise --from-project <old> --refresh-kit` 同步最新 `src/kit/{motion,labels,tracks,staging,rooms,actor,types,player}.ts`；桌面落地优先调用 `kit/staging.ts` 的 `contactShadow()` 与 `landGroup()`，温和呼吸用 `kit/motion.ts` 的 `shotBreath()` 保证镜尾 `pose11` 归零停稳；人物动作统一走 `kit/actor.ts`（`drawActorAtlas` / `drawActorPose` / `drawActorWalk`），局部微动模块 `kit/microActor.ts` 仅作重点特写按需增强，不强制全集语音口型。
- **半身像实心桌与推镜标题红线**：齐腰半身图集（`drawActorAtlas`）必须配 `kit/rooms.ts` `drawCloseWallBackdrop()`（无地板纯墙裁切）与 `kit/actor.ts` `drawForegroundDesk()`（贴画布底边实心前景桌）配 `clipBottomY`，**严禁与带腿镂空 `desk()` 同镜混用**；`heading()` 必须绘制在 `stage.camera()` 作用域之外，避免推镜缩放将标题顶出画布上沿（`y < 0`）。
- **克制节律、360px 清晰度与同步显隐**：3–5s 短镜最多 1 次转折（2 态，单姿停留 `>= 1.8s`），`drawActorPose` 默认 `blendWindow: 0` 消双影，`drawActorAtlas` 默认 `allowBlink: false` 避跨手势闪烁；单关键帧走姿收束至单步 `<= 70px`；360px 手机实宽下关键卡标题与正文建议 `42–48px` 深墨色且距卡边/桌沿 `>= 12–16px`；清单圆点与文字放同 `opacity` 组同步显现（禁空纸孤点）；双切段与文字显影早于 `0.5 * span - 0.5s` 适配 `mobile-360.jpg`；改 `score.json` 必重跑 `mix --reuse-from-project`（已自动唤醒脱水源工程）。
- **高对比均衡字幕与场景跟踪防线**：`kit/overlays.ts` 采用 `700 38px "PingFang SC"` + `lineHeight=52` + `targetW=min(s.width-120, 820)` + `luminance<152` + `lineWidth=5.8`（Chromium Canvas2D 将 `700` 归一化为 `bold`）配晕影包络 `blurPad=4`；`puppets.ts` `scene()` 须以 `prevTracking = c.stage.tracking; c.stage.tracking = false; try ... finally` 隔离纯背景板防伪 `subtitle_subject_intersection`；`Stage.camera()` 锚定 `height * 0.42`（`302.4`），常态 `focusOn` 起止中心取 `y=304..308`；楷体单行 `text()` 保证 `w >= char_count * size + 24` 且卡片比字框宽 `>=48px`；全景共享 `PX_PER_CM=2.35` 踩实 `FLOOR=562` 配椭圆投影，桌面道具加接触阴影；非静态镜保证 `span - settle >= 1.25s` 且每镜保留唯一中段动作键；资产拉取 `--asset-id` 传短名且镜头声明键为 `asset_ids`，全工区空闲后再执行 `seal --apply`。
- **强对比 38px 字幕拆句、全场景暗晕与诚实证据防线**：`audit_fullstack_opportunity.py` 将 `dense_cue_shots` 收敛为 `span / len(sc) < 2.2`，支持 9–11s 长镜无损拆为 `<=19ch` 单行短句；桌面近景/实景房等浅底 `scene()`（`tracking=false` 隔离）底部 `y=572..720` 加 `rgba(16,26,23,0)->0.56..0.80` 渐变暗晕保采样亮度 `<152`；卡面正文 `weight=800`、`#0a1917` 配内部半透白底 `0.56..0.74`，关键揭示早于 `0.5 * span` 完成，序号 `1./2./3.` 严格匹配条数并避免孤立单字触发 `possible_small_text`；继承旧抓帧已剪枝触发 `missing_nested_evidence` 时如实将 `asset_manifest.json` 条目置回 `status:"pending_review"` / `visual_review.status:"pending"`；`drawActorPose` `beat.pose` 传精确 `asset_id` 并同步列入 `scale_contract.human_asset_ids`。
- **360px 浅底纸卡高对比、宽桌实宽落位与顶栏避让防线**：`cut()` 内部护字白膜优先取 `rgba(255,252,244,0.74..0.84)` 消除纸纹或背景斜线透字；严禁在浅米卡片上用淡棕黄（`ochre`）写正文/标题，统一深墨 `#0a1917` / 深青 `#194d45` / 深赤 `#841d10`（`weight=800`, `>=38–42px`）且确保卡片 `centerY - lift - h/2 >= 105` 不擦碰顶栏 `heading()`（`y~87`）；按真实透明包络宽高比绘制的 `desk(c, centerX, ...)` 实绘台面仅 `centerX ± 140..186`，桌面道具须居中落桌配 `contactShadow` 防悬浮；背景顶部有窗框/绿植/折影时给 `heading()` 配紧凑浅色护字条或缩宽居中，360px 画面中将 `≠` 优先直写中文「不等于」/「不代表」。
- **复合道具跟踪隔离、`reuse_mix` 浮点保真与同生态闭环防回归**：复合道具（手机/瓶罐外框 `cutout`）及承字几何底框须设 `tracking=false` 防止 `text_subject_intersection` 误爆，继承模版 `scene()` 必核 `tracking=false` 隔离背景板；改写 `score.json` 时保留原 `start`/`end` IEEE-754 浮点字面量以保证 `mix --reuse-from-project` 零漂移，`motion_arc`/`visual_anchor` 挂载于 `shot` 顶层；缺失实图的旧人物占位诚实转为纯道具表达。同蓝图双盲对照进一步证实：首轮盲写差异并不稳定，真正拉开终片差距的是**纸艺原语表现上限 + 接收一轮视觉反馈后零新增回归的坐标收敛力**；在单模型批量执行环境中，须先把多折面翻页、格栅台历、实体弹簧印章等高级原语沉淀入模板，配合「`enterAt <= -0.18` 零空镜起势 / 右置演员 `x <= 1000` 防纵向裁脸 / 桌面文件夹配 `top=414` 实心前景桌 / 粗矢量引导」四项硬防线，并每次改坐标后走独立看图复查消除回归。
- **前景木桌四段几何边界、中点实色印章与物理承托防线**：`drawForegroundDesk()` 已直接返回 `{ topY, clipBottomY, surfaceSafeBottomY, frontLipTopY, frontPanelTopY, frontPanelCardTopY, wallSafeBottomY }`——桌面 `folder`/药盒/纸件底边须严守 `<= surfaceSafeBottomY` 并配台面接触影，结论标牌纯墙落位 `bottomY <= wallSafeBottomY` 或前立面落位 `topY >= frontPanelCardTopY`（`frontPanelTopY + 34`，且底边距 38px 字幕 `>= 24px`，禁骑桌后沿/前棱厚度条/下暗线）；实景房矮桌道具落入水平台面带且全景桌件按同场人物缩至 `0.55–0.60x` 远离上方主卡 `>= 18px`；坐姿人物臀下必配 `tracking=false` 实木方凳与凳脚影（禁空气坐姿与无实物空递）；印章早于 `0.40 * span` 落定、`<= 0.15s` 快拍、初态 `opacity >= 0.85` / `scale <= 1.12 -> 1.0` 防中点淡虚或压标题；勾选行去零长起笔点 `<= 0.12s` 同组实显；退场缩放 `u >= 1` 显式 `return` 停绘防空白残条。
- **否定词字幕安全、360px 无衬线默认、透视一致与防双重否定防线**：① 拆 `<=19ch` 短字幕严禁将否定词（「不能」「不等于」「并非」「不要」「勿」）与被否定医学结论拆入不同 `cue` 导致单屏反转医意，宁可完整同屏走权威 `kit/overlays.ts` 均衡双行折行（严禁擅改 `src/kit/overlays.ts` 或删去 `wrapCaptionLine`，须与模板基线 SHA-256 保持一致），修订字幕前必核对原声真实措辞；② 卡片正文、标签与顶栏 `heading()` 优先统一采用 `"PingFang SC", "Hiragino Sans GB", sans-serif`（`weight=700..800`）配高不透明柔白圆角护底（`rgba(250,246,234,0.92..0.94)`，`tracking=false`），消除 360px 细笔画粘连与跨窗框穿字；③ 同镜清单勾选框与卡片饰线须 100% 风格统一，清除两端悬空折线（`>`）与桌面无语义微型杂块；④ **平视人物背景禁俯拍平铺图与动作连贯**：凡平视人物镜严禁直接铺设含俯拍巨笔/回形针的旧 `bg_home`/`bg_desk` 位图，统一使用 Canvas 自绘平视暖米墙 + 踢脚线 + `FLOOR=562` 木地板（书架纯墙前禁贴假白窗），双卡移至桌上方纯墙面（`y=24%–48%`）不硬压进狭小桌面，同角色跨姿态共用常量服装色板，变轨滑块严格分段贴轨不直线飞离；⑤ **红旗警示与反例卡二分防双重否定**：危险预警/红旗症状清单严禁配深绿完成态对勾（`✓`），统一改用深红圆形警示叹号标（`!`）；反例卡片配红叉 `×` 时只写错误做法本身（如 `× 自行停药`），写否定劝诫句（如 `不能照搬`）改配深红 `!` 并彻底删去红叉；⑥ **前挡板静态分层、自带家具防双凳与并发输出路径安全**：近景诊桌固定 `deskTopY=485..505`，结论卡高 `48–54px` 静态锁于 `frontPanelCardTopY`（`y=518..572`，底缘 `<=574` 避开 `y=585` 双行字幕顶缘、`>=26px` 粗体、左右严控桌棱内），严禁有字幕弹飞顶栏跳闪、缩死左下暗区或额外加微缩白签；自带椅子/矮凳坐姿人物素材禁再叠画实木方凳（仅补脚影），平视餐桌禁贴 90° 俯拍大圆盘（须压扁 `scaleY≈0.4` 稳落桌面），禁空白纯白手机屏/空白棕色文件夹/空墙裸浮道具；`paper_project.py` 已内建 `resolve_project_output()` 将工程相对简写（如 `--output qa/preview-final`）锚定至单集目录，防止多通道并发覆写工作区根目录。
