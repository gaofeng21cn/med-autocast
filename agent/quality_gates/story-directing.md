# 故事与联合时间轴验收

画面能否解释同期旁白；镜头承接是否清楚；跨集是否仅换名裁切；短片段是否造成碎镜。

真实人物同场前必须有可回读的 `scale_contract`：设计身高/身体段、原图 SHA、姿态锚点和共同 `pixels_per_cm`。预检未完成时路由回素材准备或导演重排；示意层按 `scale_mode` 分类，结构示意、放大切片、数据图表和符号隐喻可以按解释任务独立定比例；`document_flat`/`screen_content` 仍要把纸张/屏幕按物理关系排景。规则见 `runtime/workbench/docs/49_示意图分类与跨层排景逻辑.md`，不作为人物标尺。

评审依据实际产物及精确版本，由 AI/领域负责人判断含义与质量。文件存在、命令成功与自动检查通过只证明对应机械条件。证据不足写 pending，拒绝的素材不得用残留区间绕过。

整篇解释路线、相邻承接和基础表达是否成立；完整代表样片的形式审查不能被单镜成功替代。完整职责见 `agent/policies/production-policy.md` 和本阶段专业 Skill。

纸剧场的 `shot_recipe`、关系设计和声音事件是可读的导演交接，不是硬性 Schema；缺项写质量债并继续不依赖该项的工作。先反向推演观众实际会认出哪些对象、关系、变化或稳定状态，再与同期旁白核对条件、否定、先后和结果。操作镜头核对因果；静态科学关系、持续观察、揭示和生活情境可采用不同语法，不强制动作链、前景视差、动作数量或运镜。

新增判断线索：所选风格的材质与动作有实际风格帧或短动作依据；signature shot 帮助患者理解或情绪承接，镜头理由与声音弧线清楚。缺项保留可消费处理稿并记质量债，不作为启动门。

检查初稿的语境读音与配音输入是否已经对应：同字异读按上下文判断，术语来源和停顿与镜头节奏一致。注意首句和已知问题词，不能以某声段含有任意标签认定全部词已覆盖；缺项回内容/导演补写，同时保留可用分镜，不作为脚本启动门。实际听到的发音另由声音 Review 判断。

物件身份、核心关系、变化/结果及认知比例是否清楚，是否依赖标签把错误物件变成另一对象；长旁白是否有持续成立的画面承接。代表镜头的局部技法与整集 animatic 的叙事/邻镜/声音依据分开，代表集不豁免其他各集。旧季事实、代码分数或哈希不能批准本集故事。未覆盖范围保留待审，草稿与独立工作继续，不按表单完整性阻断。方法见 `runtime/workbench/docs/39_逐集表意与段首完整性验收.md`。

- **AutoCast v2 Anti-PPT Hard Gate (`anti_ppt_gate.py`)**: Enforces `preproduction/storyboard.json` (`autocast_storyboard/v2`), `depth: 'theatre'` (`<= 25%` flat), active `cameraDirector.ts` choreography (`>= 70%`), `<= 20%` `ChecklistCard` (0 consecutive, 0 duplicate labels), 10 physical paper apparatuses floor + unbounded `freeform_canvas:*` / `bespokeCanvasScenes.ts` ceiling, v2 Target-IK/walking/layered-viseme puppet acting (`>= 20%` `offstage`), and authentic pixel-measured `opl_visual_review_report/v2` (`>= 43.0/50`, `blank_strip_violations == 0`).
