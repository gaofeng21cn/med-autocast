## 发布包

打包前必须存在绑定当前成片、制作单和实际检查范围的人物构图复核记录；逐镜检查人物完整头部或明确的纯对象构图。发现半头、无头躯干或推近截头时阻止该版本作为已修复交付。共享合成器默认等比缩小并补边，避免隐式居中裁切；补边不能修复源片已经缺失的头部。显式裁切先在源素材完成并审定，所有被引用集同步更换、重新检查和打包，不能只修首次发现的一集。

交付位置与审核状态分开：用户要求的整篇或整季可审看成片统一进入登记的`publish_root`，在说明和manifest中如实标注待确认项，不另建平行的`deliveries`交付入口。放入publish不授予动画门、医学终审或公开发布通过；旧交付先归档，复制实际已审视频并逐字节回查，不为迁移目录重渲染。

去重复修复必须落到母版与发布包：确认生产单和 manifest 引用的是已审新候选，不能把同源裁切或仅下载新素材当完成。新场景可通过单条 `visual_annotations.offset` 避让主体，具体值以成片复看为准。双平台文案按医学信息是否变化决定修改；纯画面替换不强行改稿，但仍核对文案没有依赖旧画面表达。

发布文字只在系列登记的 `release_catalog` 维护。先按[系列SOP第7.1节](../../../../docs/medical-sop/04_医学科普视频系列SOP.md#71-单集更新与回读)核对打包器与当前source/Schema匹配；审看包沿登记的已验证更新入口，不能用旧脚本回退新版。下列命令仅用于匹配的正式final合同：

发布前先运行 `audit_audio_freshness --workspace W --output work/audio-freshness.json`；若本轮涉及分段配音或历史丢头字疑点，再运行 `audit_narration_samples --workspace W --output work/narration-samples.json`。它们分别检查下游字节是否同版、源 take 是否逐段完整落在原始 PCM 中；均不替代首词听辨、语气稳定性、完整听感、动画表意或医学终审。发现旧 publish 或中间回执过期时，按当前项目真实依赖顺序重新执行 retime、build、mix、render、package，回读后再发布。

```bash
python3 scripts/build_release_packages.py --series <series_id>
python3 scripts/build_release_packages.py --series <series_id> --check
```

上述命令处理整季，没有 `--episode`。只改一集时按SOP第7.1节选匹配入口；符合上述正式合同才复用示例公开函数，限定目标集及系列索引；未完成篇目导致整季 check 失败，不代表本集失败。正式final的SHA256字段按既有接口合同保留；日常审看包不新增哈希。复制字节、元数据、文案全文、字幕和下游记录按SOP第7.1节回读；只改画面时以新旧成片整段解码音轨比较证明声轨未变，不能只看WAV路径。文案语义按 [内容文档第 7.1 节](../../../../docs/medical-sop/01_医学科普内容生产.md#71-小红书与微信视频号文案同步)；只改文案不渲染视频。

已通过动画门的每篇必须在登记的 `<publish_root>/<集号_标题>/` 包含真实文件：

```text
video.mp4
小红书文案.txt
微信视频号文案.txt
发布交付包.md
```

没有合格动画的篇目先交付文案和状态说明，等成片准备好再补视频；不从 animatic 冒充正式成片。每篇目录保留一个真实 `video.mp4`、两个独立 UTF-8 TXT 和一份交付说明，方便用户直接压缩转存。

纸剧场使用 paper_project mix/build/render/package；旧制作单仍用对应原包器。preflight-workbench 同时接受 project.json，回读当前母版与交付字节；审看记录必须绑定当前视频，pending 不变成发布批准。 具体命令见[单集工具与局部返修](../../../../docs/medical-sop/20_纸剧场单集工具与局部返修.md)。
