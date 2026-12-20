# 视听与医学复核验收

评审方法见 `runtime/workbench/docs/38_纸剧场动画新标准总纲.md` 与 `runtime/workbench/docs/39_逐集表意与段首完整性验收.md`。工程事实、基本表意与声音、表现力分开判断；本门用于依据当前实际候选作语义判断，不用形式数量或分数替代质量。

人物头部与手部、医学细节、运动连续性、字幕和旁白是否一致；静态筛选是否被误记成动态或医学通过。

逐镜复核真实人物的共同标尺、头肩/躯干体量、桌椅承托、脚底和邻镜连续性；比例失衡必须返修。示意层按 `scale_mode` 分类并检查边界、来源与回接关系；纸张/屏幕容器仍按物理关系排景。任何图解层都不能掩盖真实人物之间的比例失衡，详见 `runtime/workbench/docs/49_示意图分类与跨层排景逻辑.md`。

评审依据实际产物及精确版本，由 AI/领域负责人判断含义与质量。文件存在、命令成功与自动检查通过只证明对应机械条件。证据不足写 pending，拒绝的素材不得用残留区间绕过。

方法、范围、审核角色及版本是否有据；静态图、源片和成片的通过不能相互替代。完整职责见 `agent/policies/production-policy.md` 和本阶段专业 Skill。

## 纸剧场动画门

逐集先隐藏字幕、标题和解释标签，不读导演注释，反向描述实际对象、关系、变化或稳定状态；恢复同期旁白后检查事实、条件、否定、先后和结果是否同向。必要名称、数值和限制可以由标签/旁白补足，但不能用文字改变错误物件身份。表意含糊或误导时回最早导演、素材或实现环节，不以增加标签补救。

根据本镜解释任务判断注意力是否清楚、标签是否必要、关系是否可读，不固定动作或标签数量。线段应有指向、边界、固定件或所选风格的明确职责；大色块有可辨身份、层次或叙事用途，不为了装饰填空。静态科学关系和生活场景可以成立，不要求所有物件都进入、折叠或操作；无法说明用途、抢走焦点或造成误读的元素返修。

资产复核与动画复核分开：需要分别运动的部件应可独立控制，透明边缘在多底色下不能带图集残片、假棋盘或相邻物件侵入；整体使用的环境与复合纸件按实际用途判断，不冒充拆层。需要操作的手、人物和主体核对锚点及真实接触。技术检查通过、联系表好看或静帧无报错，都不能替代连续运动、声音稳定和医学复核。

检查精确第 0 帧、切入切出、核心事实区间、邻镜与结尾；有动作时查看实际极值、接触和结果，strip 的采样密度按疑点选择，不用固定姿态数量替代完整动态。同时查看预览生成的 `cut-pairs.jpg`（每处内切点 `N-1 / N` 精确配对帧）、`mobile-360.jpg`（真实 360px 手机阅读宽）与 `preview.json` 的 `poster_frame` / `motion_profiles` / `font_observations` 以及 `audit_motion.py` 的镜尾保护带与节奏定位：同时防范第 0 帧空屏、空转死区与落位即切，按“字体资源 -> 360px 视觉层级 -> 内容适配”排查排版，核对跨镜复现物件在修改定格帧与后镜重现帧之间无状态回滚，并回答“冷眼审片三问”排查合规但平淡/翻 PPT 段落；一旦局部返修改动了动作相位或音频偏移，受影响区间的旧音画同步与切点结论即刻失效并须复看（方法见 `runtime/workbench/docs/51_初稿动态表现与跨镜状态规范.md`）。首帧不得出现占位或未加载素材；字幕背景按必要可读性和场景职责决定。返修回最早缺口，先纠正表意与声音，再打磨构图、字幕和材质，正常速度动态未覆盖的范围保持待审。

独立文字可以直接存在。纸卡或条带上的文字用正式预览核对归属、裁切、遮挡以及运动中是否随承载物对齐。依据当前画面和表意需要返修。

按本镜 `shot_recipe` 判断表意和因果。操作/接触镜头可检查 `prepare -> action -> reaction -> settle -> hold/rest`；静态关系、揭示、持续观察和生活情境不强套该链，也不强制前景视差。逐集核对所有语段首词、尾词与切换，声音来源到最终 MP4 的实际链路和实际听辨分别留证。代表集、分数、哈希、联系表或代码模式不能外推为其他集通过；已知表意或声音缺陷不得标 passed/ready 或混入用户最新版，候选与独立进度可继续。

每集必须保存自己的去文字视觉表意记录，至少包含实际对象、关系、动作或稳定状态、同期旁白、误读风险、修复改变和当前 MP4 复核范围；代表集、联系表、代码统计或系列摘要不能外推其他集。若 `mix-receipt` 输入哈希失配，先回媒体制作重混；最终 MP4 首词与接缝听辨另列，不能由源轨扫描、ASR 或波形指纹代替。

全季或批量复核先用 `scripts/build_episode_review_queue.py` 从当前工程与媒体指针生成逐集任务；随后逐集消费实际候选并记录覆盖范围。增量重渲前须清理旧 `qa/preview-*` 时间戳目录，送审视觉 QA 的最新 `qa/preview-<timestamp>/preview.json` 必须核验 `primary_view === "final"`（严禁 `--clean` 导出）、`first_draft_preflight.py` 零 `puppet_rig_atlas_bounds_mismatch` 与零 `visual_guardrail_lint_hits`（含 `G10/G12/G23`），且所引用素材均具备 `status: "approved_direct_use"` 与 `qa/asset_reviews/<id>.json`（`medical: true` 附 `medical_reference` + `medical_review`），按 50 分制（`total >= 40` 且单项 `>= 7`、零硬伤、零安全失误）由多模态审片模型逐帧审查；对 `papercut_theatre` 核查 `1225×1313` 图集无躯干/四肢 UV 裁切、单件道具必为单一完整主体（严禁将 4×2 等多格姿态精灵图直接作为道具贴图，替换返修须换入本集未用独立资产以保持 `asset_count >= 6`）、顶栏主标题语法完整且经 Canvas `measureText <= 940px` 自动缩字（无 `[:22]` 半词截断、无压盖左上角徽标区 `x >= 146`）、22–32 字临床阈值胶囊与清单卡严格内收于纸面边界内无溢边、深色底板底部 `note` 使用 `#fff3d8` 高对比暖奶油亮墨而近景浅墙区（`y <= 480`）使用深松墨色 `#163f3a`（禁 `cream` 浅字）、同比例异分辨率 1:1 病理剪纸对平滑叠化无拉伸报错、近景远拳隐藏与 `open_palm`、全身 `armFarUpperRot` 垂放与 `-26°..-28°` 指卡手臂分离、实体桌面立置及立牌梯形底座与接触影、360px 窄屏字号及首帧密度。队列的缺项是导航任务，不是质量分或硬阻断，一集材料缺失时其余可独立审片继续。

- **AutoCast v2 Anti-PPT Hard Gate (`anti_ppt_gate.py`)**: Enforces `preproduction/storyboard.json` (`autocast_storyboard/v2`), `depth: 'theatre'` (`<= 25%` flat), active `cameraDirector.ts` choreography (`>= 70%`), `<= 20%` `ChecklistCard` (0 consecutive, 0 duplicate labels), 10 physical paper apparatuses floor + unbounded `freeform_canvas:*` / `bespokeCanvasScenes.ts` ceiling, v2 Target-IK/walking/layered-viseme puppet acting (`>= 20%` `offstage`), and authentic pixel-measured `opl_visual_review_report/v2` (`>= 43.0/50`, `blank_strip_violations == 0`).
