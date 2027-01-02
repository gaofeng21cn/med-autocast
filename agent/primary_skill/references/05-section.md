## 按主题和集名找交付

用户从 publish/观看与发布.html 查找所有当前主题，系列与分集使用用户语言展示名；英文技术 ID 继续用于制作与内部交接。名称映射由 workbench.yaml.series.<series_id>.delivery 持有，所有包器共享 delivery_layout.locations。publish_catalog 提供离线观看页、实际 TXT 文案合集、链接回查和显式可恢复迁移；不把制作批次、历史、候选和机器清单留在用户入口。初始化默认此布局，旧工作区不静默搬迁；名称或导航欠项保留候选与质量债。见 docs/medical-sop/30_用户交付目录与导航SOP.md。

当前配音统一通过随包 `render_narration` 与 `render_series_tts`，合成前必须先执行 `chinese_prosody_lexicon.py --narration preproduction/narration.json --in-place`（或 CLI `polish-narration --in-place`）+ `narration_text_guard.py --strict-warnings`（0 errors, 0 warnings）：自动基于 `jieba`（`HMM=False`）修复词中错逗点（如 `自，己`、`的，` 裂口）与双语字幕超长行，并在 `tts_text` 自动注入/纠偏 220+ 临床与通识高危多音字（如 `<粘连|ZHAN1 LIAN2>`、`<咯血|KA3 XUE4>`、`<屏气|BING3 QI4>`、`<作坊|ZUO1 FANG5>`）；`VoxCPM2` 原生 `{...}` 仅支持小写带调汉语拼音（已彻底废止并静态拦截英文 CMU 花括号音素）；纯英文/外语轨（`papercut_theatre_en`）必须绑定目标语同声纹锚点 `voice_anchor_en_v1.wav` + 尾部带空格的英文 `prompt_text`（多语混用外语子段自动启用 `auto_lang_continuation`），配合 4D 跨句声纹连续性护栏（相邻句 `df0 <= 1.9st`、`dtilt <= 3.8 dB`、`timbre_dist <= 0.32`）、`< 4.2s` 短句有效语音段 RMS `-19.5 dBFS` 均衡与整集连续 GPU 分片，彻底消除跨句变声与吞词。每批复用参考编码，缓存绑定模型、运行包与 worker 身份，停顿与时码按真实采样写回。

配音修复后先用 `audit_narration_samples` 核对每个源 take 是否完整保留在原始拼接 PCM，再用 `audit_audio_freshness` 核对 source/timing/mix/render/publish 的当前绑定。两者只定位物理截字、旧轨和交接失配，不批准读音、语气或完整听感。发现失配时保留可消费候选并继续独立 Stage，已知旧 MP4 不得当作用户最新版。

`audit_paper_captions` 只读核对完整批准正文与当前字幕并输出独立提案；字幕缺句与声音缺字分开处理。`retime` 按正文和 `beat_id` 保全字幕，不再按旧 cue 中点归镜头后裁切；缺少整段配音时列出缺项并回配音，不臆造时码。数值、范围和词间空格不能在比对中丢失；时间提案与 ASR 均不批准实际同期或听感。
