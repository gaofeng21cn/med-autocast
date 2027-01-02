## 全季交付回读

全季审看包完成后，先按工作区的 `workbench.yaml`、系列登记、每集 `project.json`、`out/current.json` 与 `deliveries/<series>/<episode>/manifest.json` 重建当前版本；不要按修改时间、目录排序、旧 checkpoint 或文件名前缀猜版本。代码纸剧场的 `--master` 必须来自 `out/current.json`，`--delivery` 必须传精确 manifest 文件，不传目录。

逐集 `preflight-workbench` 通过只证明制作单、母版、publish 视频和 manifest 的引用与字节一致。全季审计还应核对字幕安全区、逐镜 `shot_recipe`、语义事件、无 BGM 审听候选、视频解码和 SHA-256；联系表、静帧、ASR、响度和布局只能定位问题，不能替代连续动态、完整听感或医学审查。`release_eligible`、视觉、连续动态、听感、医学和上传状态分开保留。

用户交付目录 `publish/<系列展示名>/<集号_标题>/` 直接放唯一最新版视频、封面、字幕和平台文案；不嵌套 `current/`、版本号、时间戳、候选或归档。机器清单、Score、配音及审查材料归 `deliveries/<series>/<episode>/` 或原制作工程；被替换交付归 `archive/deliveries/<series>/<episode>/<revision>/`。交付文档和生成器按实际目录写归档路径，不能把一集路径推广为全季，也不能把历史归档误报为本轮替换。Progress First 下，版本或文档问题先修 owner 并保留可消费产物，记录 `quality_debt` 或诊断后继续；只有当前性、权限、执行器、身份和明确人工决定等硬边界才停止。方法细节见 `docs/medical-sop/25_全季交付回读与经验沉淀.md`。

代码镜头制作与返修交给 `agent/professional_skills/medical-video-animation-craft/SKILL.md`。先读 `docs/medical-sop/38_纸剧场动画新标准总纲.md`：工程事实由工具核对，基本表意与声音逐集确认，导演继续探索表现力；再按 `docs/medical-sop/39_逐集表意与段首完整性验收.md` 对同一精确候选反向读图、核对同期事实和真实声音链。当前风格的 STYLE.md、Treatment、风格帧与短动作接上本集 score；`animation_lab` 的可运行样例只帮助学习技法。操作镜头、静态科学关系与生活情境可有不同语法，不以固定动作链、前景、代码计数或样例成功批准质量。开放创作出口见 `docs/medical-sop/26_代码动画技法与风格工作流.md`。

人物素材与画面尺度按 `docs/medical-sop/44_人物素材与画面尺度契约.md`：主要患者、家属、医生及儿童、老人、孕妇先准备完整人物/姿态素材，不能用圆头、梯形身体和独立四肢临时拼人。缺人物先补资产或改分镜；复杂医学结构缩到读不清时扩大、近景、拆分或换简化版本，不靠标签补救。在代表镜头预览中核对角色完整性和复杂结构的阅读面积。

## 面向用户的单一最新版交付

`publish/<系列展示名>/` 是唯一面向用户的交付目录：首页/观看页和各集成片。每集直接放 `video.mp4`、`封面.jpg`（可用时）、字幕、两平台 TXT 和简明交付说明；不放 `current/`、日期/版本子目录、旧版、源码、旁白 WAV、Score、预览或 QA。用户无需在版本间挑选。交付位置不改变原有动态、听感、医学或上传状态。

过程按 OPL 已声明的 Stage 拆分输入、输出与 owner。自然语言交接引用实际内容、工程和审查材料，保存在 `deliveries/<series>/stages/<stage_id>/`；推荐位置用于找材料，不是阻断字段门。精确交付 manifest 位于 `deliveries/<series>/<episode>/manifest.json`，用户最新版指针仍由 `deliveries/<series>/<episode>.json` 记录。旧包完整移到 `archive/deliveries/<series>/<episode>/<revision>/`，再安装新包并回读；不在 publish 留旧入口或归档链接。

代码动画用 `paper_project package` 默认替换本集唯一最新版并在交付目录外保留旧包；`--output` 只用于交付目录外的过程导出。旧多版本纸剧场包可运行 `opl-autocast/runtime/workbench/opl-autocast/runtime/workbench/scripts/delivery_layout.py --workspace <工作区> --series <系列>`，只按精确指针整理，不猜最大版本、不重渲染、不升级审核状态。Stage 职责与交付结构见工作台目录规范。


中文旁白先由内容/导演按语境确定多音字与术语读音，再由后端原生发音控制执行。VoxCPM2 的 `tts_text` 与正文分离，注音变化纳入缓存；已明确拒用的旧 take 不得复用。首句与高风险词所在整段、场景接缝及最终混音分别听辨；普通 ASR 同字转写、响度和注音输入成功不等于发音通过。听辨缺项保留候选与质量债，不伪造审核。见 `docs/medical-sop/27_中文配音发音控制与听辨SOP.md`。

提高初版质量优先在 story-directing 交接按语境注音的配音稿（正文与 tts_text 分离），用首句/术语整段和代表镜头小样尽早发现问题。后端按真实模型词表转换 model_text；返修用 paper_project revise 保存独立文件，retime 保留语义断句。audit_pronunciation 已登记为随包工具，按系列当前项目逐词定位覆盖，不能批准发音。具体方法见 `docs/medical-sop/28_初版质量与高效返修流程.md`。

逐集首稿须消费 `docs/medical-sop/45_初稿质量经验与前置检查.md` 的“本轮重拍的前置判断”：核对相邻集的实际构图与事件、真实手物接触、人物物理尺度和图解层；缺失或低质量主体用 ImageGen 补充透明原件并在浅/深/彩底真实合成检查；删除“非真实影像”等无医学作用的画面标签。长任务确认实际随包入口支持后按需用紧凑预览保存证据并控制缓存；每集回写已验证经验，不能以标签、字段或技术完成代替语义审看。

先把反向坐椅、滑步、假交接、遮字和不自然裁切等历史问题落实到初稿试装。按 `first_draft_preflight.py` 和构建报告中的 `interaction_source` 找具体镜头，再检查时间窗口内的实际空间关系、动作和阅读顺序。通用修正回到专业入口，细节见 `docs/medical-sop/45_初稿质量经验与前置检查.md`。

初稿质量的默认做法见 `docs/medical-sop/28_初版质量与高效返修流程.md` 和 `docs/medical-sop/45_初稿质量经验与前置检查.md`：患者任务与可见事件先行，先运行 `opl-autocast/runtime/workbench/scripts/first_draft_preflight.py --project <单集工程> --pretty` 定位人物完整性、姿态标尺、复杂对象阅读面积和动画参考接线，再验证代表镜头及完整代表集，最后扩展同类制作；复用技法而非统一构图。实际检查单件 alpha、多底色边缘、内容比例和按语境注音的首句/术语整段小样。源码或素材改变后统一 paper_project build/preview/render 并回读真实帧及当前母版，成功退出可能只保存诊断。初始化/增量升级会补 `work/first-draft-review.md`，已有记录不覆盖；它是工作记录而非状态权威或启动门。经验回到最早 Stage 提示、专业 Skill 与复用库，病例、品牌和声线参数留目标工作区。尚未完成的连续动态、实际听感和医学复核不因批量编码升级。

## 按主题和集名找交付

用户从 publish/观看与发布.html 查找所有当前主题，系列与分集使用用户语言展示名；英文技术 ID 继续用于制作与内部交接。名称映射由 workbench.yaml.series.<series_id>.delivery 持有，所有包器共享 delivery_layout.locations。publish_catalog 提供离线观看页、实际 TXT 文案合集、链接回查和显式可恢复迁移；不把制作批次、历史、候选和机器清单留在用户入口。初始化默认此布局，旧工作区不静默搬迁；名称或导航欠项保留候选与质量债。见 docs/medical-sop/30_用户交付目录与导航SOP.md。

当前配音统一通过随包 `render_narration` 与 `render_series_tts`，合成前必须先执行 `chinese_prosody_lexicon.py --narration preproduction/narration.json --in-place`（或 CLI `polish-narration --in-place`）+ `narration_text_guard.py --strict-warnings`（0 errors, 0 warnings）：自动基于 `jieba`（`HMM=False`）修复词中错逗点（如 `自，己`、`的，` 裂口）与双语字幕超长行，并在 `tts_text` 自动注入/纠偏 220+ 临床与通识高危多音字（如 `<粘连|ZHAN1 LIAN2>`、`<咯血|KA3 XUE4>`、`<屏气|BING3 QI4>`、`<作坊|ZUO1 FANG5>`）；`VoxCPM2` 原生 `{...}` 仅支持小写带调汉语拼音（已彻底废止并静态拦截英文 CMU 花括号音素）；纯英文/外语轨（`papercut_theatre_en`）必须绑定目标语同声纹锚点 `voice_anchor_en_v1.wav` + 尾部带空格的英文 `prompt_text`（多语混用外语子段自动启用 `auto_lang_continuation`），配合 4D 跨句声纹连续性护栏（相邻句 `df0 <= 1.9st`、`dtilt <= 3.8 dB`、`timbre_dist <= 0.32`）、`< 4.2s` 短句有效语音段 RMS `-19.5 dBFS` 均衡与整集连续 GPU 分片，彻底消除跨句变声与吞词。每批复用参考编码，缓存绑定模型、运行包与 worker 身份，停顿与时码按真实采样写回。

配音修复后先用 `audit_narration_samples` 核对每个源 take 是否完整保留在原始拼接 PCM，再用 `audit_audio_freshness` 核对 source/timing/mix/render/publish 的当前绑定。两者只定位物理截字、旧轨和交接失配，不批准读音、语气或完整听感。发现失配时保留可消费候选并继续独立 Stage，已知旧 MP4 不得当作用户最新版。

`audit_paper_captions` 只读核对完整批准正文与当前字幕并输出独立提案；字幕缺句与声音缺字分开处理。`retime` 按正文和 `beat_id` 保全字幕，不再按旧 cue 中点归镜头后裁切；缺少整段配音时列出缺项并回配音，不臆造时码。数值、范围和词间空格不能在比对中丢失；时间提案与 ASR 均不批准实际同期或听感。
