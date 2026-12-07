# 2.5 头身立体剪纸剧场（papercut_theatre）

面向中文医学科普的升级默认视觉与演播风格。与旧版手绘水彩拼贴（`paper_collage`）的核心差异在于：用**干净立体硬卡纸层次 + 2.5 头身 Q 版分层关节偶 + V4 卡通配音**取代碎裂水彩晕染与整张静态人物图。存量 `paper_collage` 作品保持兼容不动，新建剧集与 Med Auto Cast 默认采用本风格。

## 1. 材质、色彩与舞台物理层级

- **卡纸三叠层（`drawStackedCard`）**：底层赭石/灰棕垫纸 → 中层柔灰绿夹层 → 表层高不透明暖米/奶白硬卡纸，叠边微倾（`-0.02 rad`）配软投影、虚线手缝内框、微粒纸纤维（`fillPaperGrain`）及斜贴锯齿和纸胶带（`drawWashiTape`）。
- **语义配色克制统一**：薄荷浅绿诊室墙板 + 奶白/米白卡片 + 松绿主题/护航（`#185549`）+ 珊瑚砖红风险/炎症/应急（`#a93624` / `#c8513c`）+ 深胡桃木桌台与地板暗带（承载底部 `38px` 白字黑边字幕高对比基底）。
- **景别与桌具物理真实性（严防透视错位）**：
  - **人物近景镜**：使用 `drawPapercutCloseClinicRoom`（无地板纯浅绿墙板 + 护墙线 + 立体植物挂画）配 `drawPapercutDesk`（贴底全宽实心木质前景桌 `clipBottomY`），半身 `Dr.咩`（`dr_mie_papercut_desk_v1`）稳落桌后，严禁配带腿镂空桌。
  - **人物全身镜**：使用 `drawPapercutClinicFullRoom`（木地板 + 踢脚线 + 采光窗）配 `drawPapercutStandingDesk`（四腿实落木地板带接地投影），2.5 头身站立 `Dr.咩`（`dr_mie_papercut_fullbody_v1`，头高占总站高约 `41.8%`，稳踩 `FLOOR` 并带椭圆形接地影与墙面软影）；桌面实体道具必须完全位于高悬卡片下缘之下并各自带接触阴影，字幕区不得遮挡鞋底与桌腿底影。

## 2. 2.5 头身分层纸偶与 12fps 拍二停格表演

- **核心特征锁定**：`Dr.咩` 保留圆润黑框眼镜、齐下巴内扣黑短发+刘海、白大褂+青绿内搭、左手腕方形紫表（面向左时居近侧腕，面向右时居远侧腕并随 `armFarUpper.restRot` 自然露出）。
- **关节驱动与 `sourceFacesRight` 适配**：统一通过 `src/kit/puppetRig.ts`（`solvePuppetPose` + `drawPuppetRig`，`quantizeFps: 12` 拍二定格）驱动。`rig.json` 面向右时标 `"sourceFacesRight": true`，由 `resolveTargets` 自动翻转局部转角符号；全身站立采用静态 `lowerBody` 接地并与 `torso` 腹腰下摆重叠防止弯腰开裂。
- **反穿帮铁律**：近景胸前讲解**严禁竖拳**，单镜最多 `2–3` 个清晰切换态并保留 `>=1.8s` 稳态；全身 `rest` 待机态近侧臂须垂放体侧与远侧紫表手彻底分离，`point_card` 指卡须由肩下斜至肘再折肘向上抬腕，确保手指明确探出白大褂外缘指向目标卡片主体区。

## 3. 360px 移动端排版与 V4 同声线规范

- **顶栏与字号**：屏幕左上角固定 `Dr.咩` 徽章，顶栏胶囊标题（`drawPapercutHeading`）严格从 `x = 158 >= 146` 起排；卡片正文用粗体无衬线（`PingFang SC` / `Hiragino Sans GB`）配高不透明柔白卡片，否定语义明确写作「不等于」而不用 `≠`。
- **配音基线**：默认绑定作者档案 `voice.style_profiles.papercut_theatre`（VoxCPM2 V2 英文动画导演指令 + `cfg_value: 2.4` + `pitch_shift_ratio: 1.06` 轻亮化 + 句间 `gap_seconds: 0.30` + `-16 LUFS` 归一化，混音叠加轻柔科普配乐）。
- **参考模块与审看边界**：舞台与角色驱动原语沉淀在 `templates/animation/paper_theatre/src/kit/{papercutStage.ts, puppetRig.ts}`；通用组件通过测试和构图验收，每集具体医疗语义与人工终审（`full_listening`、`pronunciation_review`、`clinical_review`）仍独立按集把关。
