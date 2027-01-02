# 制作与交付运维 SOP

本文归口媒体后端调度、视听复核、中断恢复以及成片打包与双平台交付的长期运维边界。专业实现见[成片与发布 Skill](../agent/professional_skills/medical-video-release-packager/SKILL.md)及[系列 SOP 第 7 节](medical-sop/04_医学科普视频系列SOP.md#7-发布交付)。

## 媒体后端运行

能力协议由后端目录持有，实例、模型、默认选择和密钥来源由制作工作区的部署 profile 持有；Agent 不硬编码某台 GPU 或云服务。现有工作区的生产默认值不因安装 Agent 而改写。

在 `workspace_root` 下检查 `opl-autocast/runtime/workbench/scripts/media_backend.py` 的帮助和 `resolve` 入口，再读登记 SOP；只有需要当前服务诊断时才执行 `doctor`。对未知入口先读实现及副作用，不能从配置任意执行命令。真实生成前核对已审首帧、完整提示、参考资产在服务端的真实引用、帧数、分辨率和模型限制。

按同一观看任务累计生成预算，默认一次；明确输入或调用缺陷最多一次定向修正。更换 seed、提示或首帧不重置累计预算。未知能力实验单独立项，不挤占整季交付；模型漂移交导演更换已审方案，不随机重抽。

异步提交保存原任务 ID 和精确产物引用，断流先查 queue/history。错误返回先分清已生成但解码失败、未生成、服务不可达，避免重复计费。不将完整 base64、image_url、凭据或生成响应写入对话/回执。媒体实际下载后用 `ffprobe` 验证解码、时长、尺寸和流，再审实际内容；视频自带音轨被后期丢弃不等于已禁用模型音频采样。

## 视听复核

先核对当前制作单、源片审查决定和整段旁白。机器守路径、区间与状态，AI 判断解释对应和连续性。

- 源片 `accepted=false` 绝对优先于 `usable_range`；残留范围不能重新启用被拒视频。
- 审完整采用区间，并查入出点和相邻镜头。人物头顶、面部、手部、医疗设备、表盘或数字等关键细节看实际尺寸；联系表只定位，不能替代批准。
- 只剩短区间时重编整个叙事段，检查碎镜、跳切、主体变化与观看任务；不循环或长冻结凑时长。
- 对跨集多样性看真实源、场景和讲述作用，不能用裁切、改名或开头几秒变化冒充不同。
- 静态关键帧、源视频区间、`continuous_motion`、成片 `technical`、`visual`、完整 `listening`、`medical` 分别记录。缺证据写 `pending`；不把抽帧检查称作完整动态审看，不把音频文件存在称作完整听审。

默认后台检查，不自动打开播放器或发声。需要完整听审而当前不允许发声时，保留 `pending` 并交付明确待听项。发现构图或医学源问题，查询所有使用处，逐项修订并重查切点，不能只改首处。

媒体审看 MiniApp 是审看入口和意见采集面。它可以定位当前 Score 的镜头、打开精确 artifact 区间并回读已有意见，但不在页面内认定“通过”、改变质量债务或授权发布。页面关闭、刷新或切换不会取消当前制作；意见写入后仍由 Visual Review、Meta Review 和既有阶段控制器决定后续路线。

## 中断恢复

卡顿或 413 时只恢复精简 checkpoint、当前任务/队列 ID、实际产物路径和剩余目标，不导入整段旧对话、base64 或批量图片。

先核对原 runner 是否仍在执行、原 queue/history 和精确输出；存在 writer 就沿用，不重起第二个。以本次期望处理清单判断结束，旧 `ready` 汇总不代表新增任务已完成。已有有效产物不重跑 smoke 或重新生成。

恢复记录包括当前选集与修订、唯一执行者/任务 ID、每集已完成和剩余项、下一条可执行动作、证据路径。令牌或会话恢复不能改变审查状态、重置生成预算或默认授权发布。OMA 工程请求同样保存 `request_id` 及真实 `FoundryRun`（如果有）；启动前失败只记录失败，不编造 run 或蓝图，修复入口身份后复用同一 `request_id` 查询持久状态避免重复执行。

## 成片与双平台交付

先确定当前制作单和母版，确认包器匹配当前修订，不能默认根制作单或 `final` 比 `review` 更新。S08 使用原通用合成器落实画布、字幕、固定品牌、头像策略与 BGM 混音；S09 分别回读技术、构图、语义、连续动态、完整听感和医学审核，当前母版不直接继承被替换版本的构图复核。

S10 文案只在登记 `release_catalog` 维护，含义变化交内容策划回溯事实和故事包；包器只物化。每集至少交付 `video.mp4`、`小红书文案.txt`、`微信视频号文案.txt`、`发布交付包.md`；根据原合同附字幕、审看/技术记录及系列 manifest。复制后回读视频字节、字幕、文案全文和版本，不重渲染已审母版；只改画面时比较整段解码音轨，不以 WAV 路径未变代替。

默认用 [preflight-workbench](workspace-adapter.md#直接读取原制作单和交付包) 读取原合同；检查通过只证明对应引用和字节一致。审看包保留欠项，可按授权进入登记的 `publish_root`；不能另建平行交付入口。旧交付保留恢复路径，单集更新不覆盖其他集；公开上传需当前授权和平台回执，技术通过或进入 `publish` 不等于医学、听感或上传完成。

全季交付时按每集的当前制作单、`out/current.json`、内部交付 manifest 和 publish 视频逐一回读。历史交付归档到工作台 `archive/deliveries/<series>/<episode>/<revision>/`，位于用户交付目录之外。Progress First 下，文档或单个回读失败时保留已有审看包并记录质量债务，修复 owner 后继续。

### 面向用户的单一最新版交付

`publish/<系列展示名>/` 是唯一面向用户的交付目录：首页/观看页和各集成片。每集直接放 `video.mp4`、`封面.jpg`（可用时）、字幕、两平台 TXT 和简明交付说明；不放 `current/`、日期/版本子目录、旧版、源码、旁白 WAV、Score、预览或 QA。用户无需在版本间挑选；交付位置不改变原有动态、听感、医学或上传状态。

过程材料保存在 `deliveries/<series>/stages/<stage_id>/`，精确交付 manifest 位于 `deliveries/<series>/<episode>/manifest.json`，用户最新版指针由 `deliveries/<series>/<episode>.json` 记录。旧包完整移到 `archive/deliveries/<series>/<episode>/<revision>/` 后再安装新包并回读。

代码动画用 `paper_project package` 默认替换本集唯一最新版并在交付目录外保留旧包；`--output` 只用于交付目录外的过程导出。旧多版本纸剧场包可运行 `opl-autocast/runtime/workbench/scripts/delivery_layout.py --workspace <工作区> --series <系列>`，只按精确指针整理。

用户入口按主题和集名组织：`publish/观看与发布.html` 覆盖全部当前系列；展示名映射见 `workbench.yaml.series.<series_id>.delivery`，内部 `series_id`/`episode_id` 保持不变。新建独立版（如 `papercut_theatre` 立体剪纸新版）登记 `workbench.yaml` 时须严格使用 `publish_root`（禁写 `publish_dir`）、独立 `topic_id` 与专属 `delivery.{active, display_name, episode_dirs}`（严禁沿用克隆来源系列的 `delivery` 映射），且 `06_release_catalog.yaml` 须补齐 `schema: medical_video_release_catalog/v1` 及每集完整双平台与审签字段（`xiaohongshu_title <= 20`）后再执行 `publish_catalog`。`publish_catalog` 更新观看页与全季 TXT 文案合集（`--check` 只读检查实际链接，`--migrate` 配合显式选集迁移）；单集更换从 `delivery_layout.locations` 定位。若交付目录位于 iCloud 等同步盘，生成或刷新待更新清单前须先排查并归档同步冲突副本（如 `video 2.mp4` 等 `* 2.*` 文件）并复验 `video.mp4`、`封面.jpg` 与文案哈希，避免单集被静默漏更。标准方法见[用户交付目录与导航 SOP](medical-sop/30_用户交付目录与导航SOP.md)。

### 浏览器 CDP 无人值守上架与存量原帖替换纪律

当工作区通过浏览器 CDP 扩展适配器向图文/短视频平台执行受控发布或存量原帖替换时，统一遵循以下通用运维边界（账号身份、主机与路径配置保留在私有工作区部署档案，不写入公开包）：

- **防休眠与锁屏遮挡防冻结（`MacWebContentsOcclusion` 根治）**：批处理外层绑定系统防休眠进程（如 macOS `caffeinate -dimsu`）。macOS 锁屏或空白遮挡窗口会触发 `MacWebContentsOcclusion` 挂起原生 `requestAnimationFrame` 与模态框 CSS 过渡动画；CDP 发布适配器必须启用锁屏防遮挡自愈机制（归正可见性、24ms 自愈 `rAF` 看门狗、遮挡态 `0.001s` 瞬时关窗 CSS、`32×32` `Page.captureScreenshot` 驱动底层 `BeginMainFrame` 合成帧提交），并在批次前清理多余空白遮挡窗口、将业务窗口摆正至可视边界内。**严禁凭锁屏预检 0 次尝试停机或要求人工解锁，锁屏期严禁重启浏览器主进程，严禁调用 `Finder` AppleEvent**。
- **强制前台活动标签页与闲置断连无锁自愈**：发布、编辑、单独封面修复（`repair-cover`）与创作者后台回读全程强制使用 `foreground` 前台活动标签页（规避 `document.visibilityState === "hidden"` 节流与弹窗冻结）。若长待机后浏览器扩展 Bridge 断连，先唤醒防休眠、重启本地 Bridge 守护进程并重载当前活动业务标签页触发扩展重连，无需解锁屏幕或重启浏览器即可保留登录态恢复。
- **单写者排序、链式无抢锁排队与状态采集消歧**：混合队列严格按单写者（Single-Writer）顺序执行——**先完成存量笔记原帖替换（新增笔记必须为 `0`），再在用户显式授权下执行新系列首次发布与台账扩行**；小红书平台短标题强制校验 `<= 20` 字符并在入队前与全量历史台账及在途清单做 0 撞名核验。优先后台脱离运行确定性批处理脚本（写状态日志与验收 JSON），宿主桥/IPC 仅发短超时抽查而不做长 `sleep` 阻塞；若上游批次仍在运行或处于平台自然日配额等待期（如 `-14000`），后续获批批次通过只读轮询上游验收回执（`publish-acceptance.json`）与目标台账行数的轻量链式守卫排队衔接，严禁抢锁中断上游；运维状态采集器枚举进程时优先绑定活跃 `publish_*.py` 执行器（回退待命 `run_queue_*.py` 守卫）并按执行器作用域目录解析批次号，将跨日配额等待准确标记为 `paused` 而非 `stalled`。
