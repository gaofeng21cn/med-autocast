# 媒体制作与剪辑验收

输入是否为已审首帧和完整提示；任务预算是否累计；拒用源是否排除；旁白未变是否复用；媒体是否实际解码。

进入实现前确认 `scale_contract` 已按当前场景生效。人物、桌椅、脚底、投影和接触物件共同变换；半身人物的裁切边界必须有桌面/椅面承托。示意层按 `scale_mode` 分类，可按解释职责用不同图解比例；纸张/屏幕容器仍按物理关系排景，不能把任何图解层当作人物尺寸依据。规则见 `runtime/workbench/docs/49_示意图分类与跨层排景逻辑.md`。

JS 动画的每个医学主体是否有已查看的素材、医学参考、来源和用途限制；是否通过素材准入入口；是否仍存在错误器官占位。全篇旁白是否共用同一纯净参考声线与参数，无单段突发尖声（`f0_p98_max < 295 Hz`）、无段间音高大幅跳变（`f0_med_span < 35 Hz`）、无响度突变（`rms_span <= 2.2 dB`，per-beat leveling 已启用）；字幕折行是否保持词汇完整（无 `才\n是`、`骨盆\n韧带` 跨词硬断与 `的，` 定语裂口）。听取场景接缝是否出现突然兴奋、音高或距离感变化。响度检查与 F0 守卫只辅助定位声学异常，完整语气与多音字读音审核不可被声学指标替代。

评审依据实际产物及精确版本，由 AI/领域负责人判断含义与质量。文件存在、命令成功与自动检查通过只证明对应机械条件。证据不足写 pending，拒绝的素材不得用残留区间绕过。

实际提交是否保留官方提示、首帧和参数；字幕、品牌、BGM、尺寸与作者档案是否一致；既有素材是否避免重复生成。完整职责见 `agent/policies/production-policy.md` 和本阶段专业 Skill。

同一时间线应能生成带 BGM 和无 BGM（保留必要拟音）两种候选；旁白始终是主声道，音乐来源和侧链参数可追溯。预览与编码使用相同 score/seek，固定 seed 只证明可复现，不证明视觉语义成立。

按本镜意图核对实际对象、关系、变化或稳定状态是否绘制出来，路径、接触、材质与声音是否在该出现的时点发生。动作库调用、固定 seed、前景视差或动作数量不能证明基本表意。可运行研究样例不能自动批准医学镜头，代码复杂度不代表艺术质量。

复核语境注音是否真正转成模型支持的输入、拒用旧 take 是否排除、未变声段是否复用；新时长是否保留字幕断句且同步到镜头和混音。新修订可编辑文件不能与历史工程共享硬链接。逐段沿源 take、拼接轨、归一化轨、mix 和最终 MP4 核对首词、尾词、接缝与实际时码；真实采样率、解码样本和下游引用应一致，不以静音/能量阈值裁掉低能辅音，不为旧时长截声。实际读音、无 BGM 接缝和最终听感仍须听辨；未覆盖范围保持待审，链路与 ASR 通过不替代听辨。

混音前后重新计算当前旁白整轨与 `score.json` 的 SHA-256，并与 `mix-receipt.json` 的 `voice_sha256`/`score_sha256` 比对；任一失配都标为 `mix_lineage_mismatch`，必须重混并按新时长 retime、build、render。源轨边界扫描或 `source_timeline_bound` 通过不能替代最终 MP4 的段首听辨；每段首词、接缝和结尾都要从实际交付 MP4 音轨听辨，无听辨则保持 `final_mp4_headword`/`full_listening=pending`。

透明请求不能代替实际alpha和多底色复核；环境与运动层分别判断。新工程 `init` 后、进入配音与 `retime` 前须前置同步 `preproduction/narration.json`、`project.json`（`title` 与 `beat_shots: B01..B0N -> S01..S0N`）及 `score.json`（`shots: S01..S0N` 覆盖模板占位），防止 `retime` 失配；大波次远端 GPU 批量合成配音与本地对齐混音须按逐句回执缓存两段解耦以支持超时断点续跑，且严禁静默降级至非目标 TTS 引擎。源码/素材/Score变更后的build统一经 `paper_project build` 复用工作区共享依赖池（`build.mjs` 自动跳过缺失的 `examples/action_gallery`，`Stage.load` 自动跳过 `.json` 骨架条目），不得在单集目录留存项目级 `node_modules`；沙盒试验传 `--no-register` 免改 `workbench.yaml`。当前preview实际帧（终审必为非 `--clean` 且 `primary_view === "final"`）、精确current母版及编码回执是否一致；退出码不能批准缺失输出或旧bundle。发现工程漂移修最小原因并继续独立工作，不补填动态或听辨通过。代码统计和哈希仅定位，不按分数决定合格；代表集和批量重渲染不能替代逐集复核。每集已知表意/声音缺陷不得标 passed/ready 或混入用户最新版。收尾前运行单集 `paper_project prune --apply` 清理可重建缓存并留存回执。方法见 `runtime/workbench/docs/39_逐集表意与段首完整性验收.md` 与 `runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md`。

初稿语音与词法硬门禁（TTS 合成前必跑）：所有 `preproduction/narration.json` 初稿须先执行 `chinese_prosody_lexicon.py --in-place`（`polish-narration`）自动修复 `jieba`（`HMM=False`）词中错逗点（`自，己`、`的，` 定语裂口）、跨卡破词、超长双语字幕行（`normalize_timed_cues_within_limits`）并自动注入 220+ 临床/通识高危多音字与轻声标签（如 `<粘连|ZHAN1 LIAN2>`、`<咯血|KA3 XUE4>`、`<屏气|BING3 QI4>`、`<作坊|ZUO1 FANG5>`），随后必须通过 `narration_text_guard.py --strict-warnings`（`errors == 0` 且 `warnings == 0`，严禁英文 CMU `{...}` 花括号与第三方“请听原声”报幕腔）。纯外语/英文轨（`papercut_theatre_en`）须绑定同声纹外语锚点 `voice_anchor_en_v1.wav` + 尾部带空格的同语种 `prompt_text`（多语混用外语段启用 `auto_lang_continuation`），多卡并发须按整集连续分片派发，相邻句须通过 4D 连续性护栏（`df0 <= 1.9st`、`dtilt <= 3.8 dB`、`timbre_dist <= 0.32`）及 `< 4.2s` 短句有效语音段 RMS `-19.5 dBFS` 均衡；导出的 `subtitles.srt` 须通过 `zero_split_guard.py` 四层词法防断词与双模式行宽门禁（单语 `<= 21.5` 单元 / 双语 `<= 36.0 + 54.0` 单元）。

多表面平台风控与画面 OCR 合规门禁（`narration_text_guard.py --audit-compliance`）：平台审核同时扫描图文正文（`笔记-正文`）与视频抽帧文字/字幕（`笔记-OCR`）。交付封存前须对发布文案、SRT 字幕与 `src/*.ts` 舞台卡片源码执行全表面扫描：严禁出现管制吸入剂俗称（`笑气`，须改用严谨学术词如“氧化亚氮”或“医用挥发气体”），严禁将管制麻醉/精神活性物质与娱乐派对语境并列，严禁在无明确辟谣否定前缀（`别信/并非/所谓`）时使用医疗功效绝对化夸大词（`救命神药`、`包治百病`、`祖传秘方`、`永不复发`），严禁使用高刺激血腥外科措辞（`清醒锯腿`、`嘴咬血刀`、`血流如注`）。

- **AutoCast v2 Anti-PPT Hard Gate (`anti_ppt_gate.py`)**: Enforces `preproduction/storyboard.json` (`autocast_storyboard/v2`), `depth: 'theatre'` (`<= 25%` flat), active `cameraDirector.ts` choreography (`>= 70%`), `<= 20%` `ChecklistCard` (0 consecutive, 0 duplicate labels), 10 physical paper apparatuses floor + unbounded `freeform_canvas:*` / `bespokeCanvasScenes.ts` ceiling, v2 Target-IK/walking/layered-viseme puppet acting (`>= 20%` `offstage`), and authentic pixel-measured `opl_visual_review_report/v2` (`>= 43.0/50`, `blank_strip_violations == 0`).
