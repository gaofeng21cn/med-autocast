## 全季交付回读

全季审看包完成后，先按工作区的 `workbench.yaml`、系列登记、每集 `project.json`、`out/current.json` 与 `deliveries/<series>/<episode>/manifest.json` 重建当前版本；不要按修改时间、目录排序、旧 checkpoint 或文件名前缀猜版本。代码纸剧场的 `--master` 必须来自 `out/current.json`，`--delivery` 必须传精确 manifest 文件，不传目录。

逐集 `preflight-workbench` 通过只证明制作单、母版、publish 视频和 manifest 的引用与字节一致。全季审计还应核对字幕安全区、逐镜 `shot_recipe`、语义事件、无 BGM 审听候选、视频解码和 SHA-256；联系表、静帧、ASR、响度和布局只能定位问题，不能替代连续动态、完整听感或医学审查。`release_eligible`、视觉、连续动态、听感、医学和上传状态分开保留。

用户交付目录 `publish/<系列展示名>/<集号_标题>/` 直接放唯一最新版视频、封面、字幕和平台文案；不嵌套 `current/`、版本号、时间戳、候选或归档。机器清单、Score、配音及审查材料归 `deliveries/<series>/<episode>/` 或原制作工程；被替换交付归 `archive/deliveries/<series>/<episode>/<revision>/`。交付文档和生成器按实际目录写归档路径，不能把一集路径推广为全季，也不能把历史归档误报为本轮替换。Progress First 下，版本或文档问题先修 owner 并保留可消费产物，记录 `quality_debt` 或诊断后继续；只有当前性、权限、执行器、身份和明确人工决定等硬边界才停止。方法细节见 `docs/medical-sop/25_全季交付回读与经验沉淀.md`。

代码镜头制作与返修交给 `agent/professional_skills/medical-video-animation-craft/SKILL.md`。先读 `docs/medical-sop/38_纸剧场动画新标准总纲.md`：工程事实由工具核对，基本表意与声音逐集确认，导演继续探索表现力；再按 `docs/medical-sop/39_逐集表意与段首完整性验收.md` 对同一精确候选反向读图、核对同期事实和真实声音链。当前风格的 STYLE.md、Treatment、风格帧与短动作接上本集 score；`animation_lab` 的可运行样例只帮助学习技法。操作镜头、静态科学关系与生活情境可有不同语法，不以固定动作链、前景、代码计数或样例成功批准质量。开放创作出口见 `docs/medical-sop/26_代码动画技法与风格工作流.md`。

人物素材与画面尺度按 `docs/medical-sop/44_人物素材与画面尺度契约.md`：主要患者、家属、医生及儿童、老人、孕妇先准备完整人物/姿态素材，不能用圆头、梯形身体和独立四肢临时拼人。缺人物先补资产或改分镜；复杂医学结构缩到读不清时扩大、近景、拆分或换简化版本，不靠标签补救。在代表镜头预览中核对角色完整性和复杂结构的阅读面积。
