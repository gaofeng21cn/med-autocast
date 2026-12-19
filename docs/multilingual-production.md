# 多语种配音、选择性双语字幕与零溢出舞台排版规范 (`multilingual-production.md`)

本规范沉淀自 `VoxCPM2 (v2.0.3)` 与 `2.5D 立体剪纸剧场 (papercut_theatre)` 在医学与通用科普纯英文双语版（全英文口播 + 中英双字幕）及中外语混用版（中文主讲 + 外语专业表达代码切换）中的实测声学与视觉工程基线，统一适用于 `med-autocast`、`opl-autocast` 与各科普制作工作台。

## 一、两种标准多语种节目形态与字幕分级铁律

1. **纯外语双语字幕模式（如 `Dr. Mie` 海外医学科普纯英文版 `language: "en"`）**
   - **舞台视觉 100% 纯目标外语（零中英混杂锚点）**：画布舞台区（`y = 0..565`）内的全部元素——包括左上角品牌纸章（`brand.json` 使用 `overlay_text_en`，如 `"Dr. Mie"`）、顶部大标题（`drawFittedStageHeading`）、圆形/胶囊视觉锚点徽标（如 `01`/`02`、`HINTS`、`CT`/`MRI`、`ENT`/`ER`，严禁在纯英文集舞台上混用中文单双字锚点）、临床分诊清单卡与指南角注——必须保持 **100% 纯目标外语**。
   - **底部胡桃木字幕台双层中英字幕**：双语信息仅承载于底部深胡桃木字幕台（`y = 570..720`）及导出的 `subtitles.srt`：上行主字幕（`cue.text`，`28px` 暖象牙白 `#fffdf5`，单行 `<= 36` 宽度单元 / 约 `<= 32` 汉字）呈现准确易懂的患者向中文医学摘要，下行副字幕（`cue.subtext`，`21px` 暖金杏色 `#f5dfa8`，单行 `<= 54` 宽度单元 / 约 `<= 92` 英文字符）呈现地道英文原句。

2. **中文主讲 + 外语混用模式（面向中文受众的第一人称语码切换科普，如 `language: "zh-en"` / `"zh-it"`）**
   - **选择性双语字幕（拒绝全片冗余双语）**：面向母语为中文的患者或公众时，普通中文讲解句段（`lang: "zh"`）**不配置 `subtext`**，保持清爽利落的单行 `38px` 大字号中文字幕（严格 `<= 20` 汉字 / `21.5` 宽度单元）；**仅在主讲人切入外语示范句段**（`lang: "en"` / `"it"` 等）启用上下双层双语字幕（上行中文释义 + 下行外语原文）。
   - **句内分语种独立合成拼接（`segments` + `intra_gap_seconds: 0.14`）**：在 `narration.json` 的同一声段内通过 `segments` 数组拆分中文讲解与外语示范句，分别指定各自语种的 `lang` 与 `direction`，由 `render_narration.py` 独立合成并按逐子段响度均衡与 `140ms` 自然气口无损拼接，输出精确 `segment_timings` 驱动单/双语字幕帧级切换。
   - **第一人称多语主讲人人设铁律（严禁“请听原声 / 先听某语”第三方报幕腔）**：由于 `VoxCPM2` 全程以主讲医生/学者同一声纹跨语种发声，所有外语示范句在听感上均为主讲人本人信手拈来的多语表达。旁白正文（`text` / `tts_text`）、烧录字幕（`cues` / `caption_text` / `bilingual_cues`）及平台发布文案（`06_release_catalog.yaml`）**严禁使用“请听原声 / X语原声 / 母语原声 / 纪录片原声 / 先听X语怎么说”等暗示播放外部无来源录音的播音报幕措辞**（由 `narration_text_guard.py` 静态拦截），统一采用自然第一人称语码切换（文案统一表述为“全英文主讲 + 中英双语字幕”或“中文结合X语多语主讲”）。

## 二、`VoxCPM2` 跨语种声纹克隆与音素控制四条硬规律

1. **跨语种自动清空中文 `prompt_text`（纯参考声纹克隆 + 外语 `direction`）**：
   - `dr_mie.yaml` 与 `clinician_pro.yaml` 在中文模式下配置了中文 `prompt_text` 以启用续写克隆；但在 `voxcpm_worker.py` 中，非空 `prompt_text` 会屏蔽括号风格指令 `(direction)` 并强加中文韵律先验。
   - `render_narration.py` 与 `voxcpm_worker.py` 已内置跨语种护栏：当整集 `language` 为非中文（如 `"en"`）或句内 `segments` 子声段 `lang` 为非中文时，自动清空继承自医生档案的中文 `prompt_text`，切换为纯 `<ref_start>..<ref_end>` 参考声纹克隆（`100%` 保留 `Dr.咩` 真实音色与亲和度）并激活英文医学科普 `(direction)`。医生档案同步提供 `style_profiles.papercut_theatre_en` 显式配置。
2. **彻底下线英文 CMU 音素花括号（`{...}` 仅限中文带调拼音）**：
   - 实测听辨证实：`VoxCPM2` 原生 `{...}` 音素标记**仅支持小写带调汉语拼音**（如 `<还|HAI2>` → `{hai2}`、`<重影|CHONG2 YING3>` → `{chong2}{ying3}`、`<5mg|WU3 HAO2 KE4>` → `{wu3}{hao2}{ke4}`），旧文档中“英文 `<hello|HH AH0 L OW1>` → `{HH AH0 L OW1}`”会导致模型乱码吞音，已全栈废止并在 `render_narration.py` 静态拦截。
3. **规避单裸词英语化与句首软辅音截切**：
   - 非英语外语短语须带完整冠词/词法放入独立 `segment` 合成，且避免把孤立双字母缩写留在句尾（例如英文临床口播中可将句尾孤立 `CT` 写作 `CT scan`）。
   - `trim_waveform_breath_edges` 统一保留 `pre_cushion_ms = 105`、`post_cushion_ms = 145` 与 `20ms` 余弦淡出，完整保护医学英文清擦音与塞音起首；外语 `narration.json` 在 `normalize=false` 下须将阿拉伯数字展开为英文词形（如 `sixty seconds`、`fifteen-second video`，舞台卡片与双语字幕仍保留清晰阿拉伯数字 `60s`、`15s`）。
4. **男女声自适应基频护栏（`resolve_f0_guard_limits`）**：
   - 依据参考音频实测基频中位数 `anchor` 动态设定上下限（如 `Dr.咩` `anchor ≈ 181.8 Hz` 自动收敛于 `141.8–232.0 Hz`、`p98 <= 294.5 Hz`；男中音 `anchor ≈ 120.6 Hz` 自动收敛于 `94.1–232.0 Hz`），跨语种长句合成全程稳态不飘音。

## 三、舞台卡片、拉丁徽标与双层字幕零溢出几何防线

1. **拉丁品牌角标自适应拓宽（`overlays.ts` `brandMark`）**：左上品牌纸章按 `measureText` 自适应宽度（上限 `212px`），完整容纳 `"Dr. Mie"` 等英文品牌名且不遮挡居中标题。
2. **清单卡与胶囊签双行词界折行 + 画框内侧硬夹紧（`papercutStage.ts`）**：
   - `drawFittedChecklistCard` 与 `drawFittedPillTag` 在单行 `17px` 仍放不下临床阈值长句时，自动调用 `_splitBalancedCardLines` 按英文空格词界拆分为均衡双行（卡高自适应增至 `78–80px`），彻底消除文字穿出卡纸边缘问题。
   - 所有卡片与胶囊水平外缘严格夹紧在舞台内衬框以内（`edgeMargin = 82`，左缘 `>= 82px`、右缘 `<= 1198px`）；三栏并排右侧栏（`x >= 970`）自动限宽 `maxCardW = 396`，杜绝压入中央医学解剖剪纸或溢出右框。
3. **双模式零断词门禁（`zero_split_guard.py`）**：
   - 单行中文模式维持 `<= 21.5` 宽度单元（`<= 20` 汉字）与医学专名/数量词零断词门禁；
   - 双层双语 SRT 块由 `is_bilingual_two_tier_block()` 自动识别，分别校验上行中文（`<= 36.0` 单元）与下行英文（`<= 54.0` 单元）及医学术语完整性，`paper_project.py package` 自动将 `score.json` 中的 `cue.subtext` 同步导出至 `subtitles.srt` 第二行。
