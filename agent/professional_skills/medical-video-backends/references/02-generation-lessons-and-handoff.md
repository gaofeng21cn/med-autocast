## 生成视频经验

按[连续性SOP第0节](../../../../docs/medical-sop/11_解释对应与叙事连续性SOP.md#0-视觉视频的首要原则)保持观看任务：首帧只提供起点依据，不能保证设备、姿势或读数在后续帧正确。精确区域使用已审素材；未知生成只作有具体替代的增强。不能把失败自动转成文字图卡，单个成功也不能标记整类能力稳定。

新H3路线按`调研策略第4-6节`执行：参考职责、节点与权重一致；完整官方提示使用 `official_prompt` 直通，不能再次被旧包装器追加冲突锁定。Turbo/LoRA/步数配套；只有当前任务需要提升清晰度才继续画布比较。当前高血压按用户要求保持608×352、Turbo8，已主动中止的高清试验不重提、不计作模型失败。读取实际帧数与输出尺寸，回执保留完整图、发送提示、后端实际参考资产引用与接口已有校验标识、模型/代码标识及耗时，断流先查原任务。官方支持与社区自述不是本机能力通过；尚未实测的Ref2VA、引导和高质量档不得写ready。

生成分工按 [解释对应与叙事连续性 SOP](../../../../docs/medical-sop/11_解释对应与叙事连续性SOP.md)：H3负责已验证的自然动作，精确关系由审定图示与后期负责。开工前确认整篇故事板已审；同场景派生关键帧仍须实际查看。单clip的continuous提示不保证跨镜连续，后端不能靠延长提示或随机换seed替代导演承接设计。

图片关键帧失败先按 [后端 SOP 4.1](../../../../docs/medical-sop/06_媒体后端运行SOP.md#41-场景关键帧与图片-api-故障) 定位实际路由；Responses 可用不代表 Images 可用。已有授权的上游图片 API 可以恢复生产，不能静默跳过参考图。图片编辑先判断非空 base64 或精确结果 URL，客户端解码失败不等于未生成，避免重复计费。工具文本只返回必要状态与精确路径，不打印base64、image_url或完整生成响应，图像按需通过图片工具查看。机器端口与凭据字段只查本机记录，不写入本 Skill。

对当前生成模型，用“开场构图 -> 一次变化 -> 可用落点”描述动作。实测边界见调研策略第3.1节，失败预算以连续性SOP第0.4节为准；换图片、提示、seed或模式不重置同一观看任务的预算。目标区间过长交回导演接相关对象，不循环或大段尾帧填充。代码支持、服务接受任务和推理日志均不能替代输出验证。

## 交接

输出候选视频、生成回执和运行记录，交给 `medical-video-visual-qa`。后端不自行批准替换；导演可选择已审旧候选或少量稳定插图，由 QA 核对语义与真实类别。复用不伪造本次生成回执，失败候选计入实际尝试，不用筛选后的合格素材推算一次成功率。

配音默认使用 paper_project narrate；--beat 精确返修，固定参考声音与表达方向，独立环境自动解析。align 通过显式模型环境输出 ASR 差异及时间提案，不替换审定正文。不得因模型异常静默换声线。 具体命令见[单集工具与局部返修](../../../../docs/medical-sop/20_纸剧场单集工具与局部返修.md)。


中文发音先按完整语境确定，Breeze TTS 2 通过 `breeze_homophone_compiler.py` 将高危多音字与手工 `<词|PINYIN>` 标注确定性编译为精确同调同音字（`text` 与 `subtitles.srt` 始终保持逐字原文，严禁将 `{...}` 花括号或英文 CMU 音素送入 Breeze）。改发音控制即重新合成目标段，明确拒用的旧音不得作为缓存复用。先审听首句/高风险术语所在整段，再听最终混音，未听保持 pending。 方法见[中文配音发音控制与听辨](../../../../docs/medical-sop/27_中文配音发音控制与听辨SOP.md)。


全季可运行 `opl-autocast/runtime/workbench/scripts/audit_pronunciation.py` 生成高风险语境索引；它是 Review 定位材料，不是自动错读判定或阻断门。

优先消费上游已标注读音的配音稿，将中文编辑注音转为原生带调拼音 model_text 并保留请求输入（禁止英文 CMU 花括号音素）；旧 jqx-v 拼写转换为标准 u，normalize=false。只重配受影响声段，拒用音不复用，未变轨继续使用。 方法见[初版质量与高效返修](../../../../docs/medical-sop/28_初版质量与高效返修流程.md)。

批量合成前先用当前真实模型前端/词表执行首句及高风险词所在整段小样，保存 tts_text、model_text 和声线/情绪参数；同字异读按语境处理。实际听辨欠项保持 pending，不能拿注音标签或ASR同字批准发音。专用声线故障不静默改 Edge。明确拒用 take 不复用；只重配受影响段并检查接缝。方法与实际回读见[初版质量流程](../../../../docs/medical-sop/28_初版质量与高效返修流程.md)。

新旁白用随包统一入口，合成前必跑 `chinese_prosody_lexicon.py --narration preproduction/narration.json --in-place`（`polish-narration`）与 `narration_text_guard.py --strict-warnings`（0 errors, 0 warnings），自动修复 `jieba`（`HMM=False`）词中错逗点与跨卡破词、自动规整双语字幕行宽（`normalize_timed_cues_within_limits`：单语 `<= 21.5` 单元，双语 `<= 36.0 / 54.0` 单元）。默认使用 **Breeze TTS 2 (`voice_engine = 3.0.0`, `bfloat16 + sdpa`, `PRESET_TIGHT / PRESET_MID`, `resample_poly` 48 kHz 输出)**：中文 `Dr.咩` 走 `split_clause_before_brand` + 2-turn 品牌锚点对 + Whisper/YIN 双门禁；粤语走 `two_turn` `cfg=1.0`（硬禁 `cfg>1.0` 指令）；英语走 `cross_lingual_edit` `cfg=4.0`；整集按 fill-to-batch（`--workers 1 --max-batch-size 24`）派发并执行 4D/6D F0/音色/语速/底噪门禁与同批 Best-of-2 + Rescue；详见 [多语种配音与排版规范](../../../../docs/multilingual-production.md)。同批参考音频只编码一次，保持 normalize=false；医学词、数字单位和缩写先按上下文定好整词读法，禁止全局按字替换或标错 `<血|XUE3>`。合成前由 `narration_text_guard.py` 自动阻断 `cues_not_verbatim_with_text`、`subtext_not_verbatim_with_text`（强制同语种字幕 100% 逐字逐词等于配音 `text`，长句跨多条切分，绝不缩写改写）、`bad_modifier_comma`、`mid_word_comma_split`、`unannotated_polyphone`、`wrong_pinyin_tone`、`extreme_overlong_clause`、`external_recording_framing`、双标点、段尾悬空序号、半句强拆及裸数字/英文；拼接通过 `narration_splice.py` 双边静音对称补偿（零样本裁剪）收敛段间可闻停顿；对齐后用 `narration_text_guard.py --audit-project` 强制核验 **`f0_p98_max < 295 Hz`、`f0_med_span < 35 Hz`、`rms_span <= 2.2 dB`** 及尾音幻觉/跨段离群并拒用重配；大批量合成可按整集连续分桶卸载至多节点 CUDA GPU 池（无损回传），落盘后执行并行对齐、双模式零断词校验与 `-15.0 / -16.0 LUFS` 混音；未听的原段与混音保持 pending。
