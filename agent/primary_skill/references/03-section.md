## 面向用户的单一最新版交付

`publish/<系列展示名>/` 是唯一面向用户的交付目录：首页/观看页和各集成片。每集直接放 `video.mp4`、`封面.jpg`（可用时）、字幕、两平台 TXT 和简明交付说明；不放 `current/`、日期/版本子目录、旧版、源码、旁白 WAV、Score、预览或 QA。用户无需在版本间挑选。交付位置不改变原有动态、听感、医学或上传状态。

过程按 OPL 已声明的 Stage 拆分输入、输出与 owner。自然语言交接引用实际内容、工程和审查材料，保存在 `deliveries/<series>/stages/<stage_id>/`；推荐位置用于找材料，不是阻断字段门。精确交付 manifest 位于 `deliveries/<series>/<episode>/manifest.json`，用户最新版指针仍由 `deliveries/<series>/<episode>.json` 记录。旧包完整移到 `archive/deliveries/<series>/<episode>/<revision>/`，再安装新包并回读；不在 publish 留旧入口或归档链接。

代码动画用 `paper_project package` 默认替换本集唯一最新版并在交付目录外保留旧包；`--output` 只用于交付目录外的过程导出。旧多版本纸剧场包可运行 `opl-autocast/runtime/workbench/scripts/organize_delivery.py --workspace <工作区> --series <系列>`，只按精确指针整理，不猜最大版本、不重渲染、不升级审核状态。Stage 职责与交付结构见工作台目录规范。


中文旁白先由内容/导演按语境确定多音字与术语读音，再由后端原生发音控制执行。VoxCPM2 的 `tts_text` 与正文分离，注音变化纳入缓存；已明确拒用的旧 take 不得复用。首句与高风险词所在整段、场景接缝及最终混音分别听辨；普通 ASR 同字转写、响度和注音输入成功不等于发音通过。听辨缺项保留候选与质量债，不伪造审核。见 `docs/medical-sop/27_中文配音发音控制与听辨SOP.md`。

提高初版质量优先在 story-directing 交接按语境注音的配音稿（正文与 tts_text 分离），用首句/术语整段和代表镜头小样尽早发现问题。后端按真实模型词表转换 model_text；返修用 paper_project revise 保存独立文件，retime 保留语义断句。audit_pronunciation 已登记为随包工具，按系列当前项目逐词定位覆盖，不能批准发音。具体方法见 `docs/medical-sop/28_初版质量与高效返修流程.md`。

逐集首稿须消费 `docs/medical-sop/45_初稿质量经验与前置检查.md` 的“本轮重拍的前置判断”：核对相邻集的实际构图与事件、真实手物接触、人物物理尺度和图解层；缺失或低质量主体用 ImageGen 补充透明原件并在浅/深/彩底真实合成检查；删除“非真实影像”等无医学作用的画面标签。长任务确认实际随包入口支持后按需用紧凑预览保存证据并控制缓存；每集回写已验证经验，不能以标签、字段或技术完成代替语义审看。

先把反向坐椅、滑步、假交接、遮字和不自然裁切等历史问题落实到初稿试装。按 `first_draft_preflight.py` 和构建报告中的 `interaction_source` 找具体镜头，再检查时间窗口内的实际空间关系、动作和阅读顺序。通用修正回到专业入口，细节见 `docs/medical-sop/45_初稿质量经验与前置检查.md`。

初稿质量的默认做法见 `docs/medical-sop/28_初版质量与高效返修流程.md` 和 `docs/medical-sop/45_初稿质量经验与前置检查.md`：患者任务与可见事件先行，先运行 `opl-autocast/runtime/workbench/scripts/first_draft_preflight.py --project <单集工程> --pretty` 定位人物完整性、姿态标尺、复杂对象阅读面积和动画参考接线，再验证代表镜头及完整代表集，最后扩展同类制作；复用技法而非统一构图。实际检查单件 alpha、多底色边缘、内容比例和按语境注音的首句/术语整段小样。源码或素材改变后统一 paper_project build/preview/render 并回读真实帧及当前母版，成功退出可能只保存诊断。初始化/增量升级会补 `work/first-draft-review.md`，已有记录不覆盖；它是工作记录而非状态权威或启动门。经验回到最早 Stage 提示、专业 Skill 与复用库，病例、品牌和声线参数留目标工作区。尚未完成的连续动态、实际听感和医学复核不因批量编码升级。
