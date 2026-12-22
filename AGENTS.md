# Med AutoCast

医学科普视频演播、纸剧场动画合成与审片工作台（`opl.package.v2`）。遵循 **Progress First** 与 **本地文件归用户主权** 原则：

- **素材与脚本手工直改即读**：本地分镜脚本与动画素材允许随时手工调整；`mix-receipt.json` 的 `voice_sha256` / `score_sha256` 仅用于检测旁白/曲谱变更后自动触发重混音重渲染，确保音画同步。
- **严保本地数据目录**：严禁清理或重置未跟踪的 `.local/` 本地渲染资产目录。
- **Gemini App 零弹窗零中转直执规范**：在 Gemini App 无网沙盒（`RequiresNetworkAccess: false`）内，纯本地构建与校验直跑工作区 Python/Node；需无沙盒宿主机 MPS GPU（`VoxCPM2`）、无头 Chromium（`render`/`preview`）、签名 Git 或跨机同步时，一律直接调用工作区内挂载的 `/opt/homebrew/bin/node <workspace-root>/app/opl-fleet-bridge/modules/fleet-host/bin/opl-host-exec.mjs` 走 `/tmp/opl-gemini-companion/ipc/` 直通 `opl-agent-daemon`，**严禁将非 `gpt-image-2.6` 绘图的确定性脚本借道 Codex 代跑**；长耗时宿主机或跨机批处理必须后台脱离运行，IPC 仅做短超时状态抽查，且非交互/守护进程路径显式兜底 `/opt/homebrew/bin`。
- **锁屏免解锁浏览器发布与跨日配额幂等续跑**：通过浏览器 CDP 适配器执行受控发布、原帖替换或封面修复时，保持免解锁防遮挡引擎与 `foreground` 前台活动页签、外层绑定防休眠、锁屏期严禁重启浏览器主进程或调用 `Finder` AppleEvent；闲置断连通过重启 Bridge 守护进程 + 重载活动页签无锁自愈，触发平台日配额限制时于次日重置后恢复队列并幂等跳过已入账条目续跑。
- 修改后运行 `python3 scripts/verify_contracts.py` 与工作台单测验证。
- **同语种配音字幕 100% 逐字逐词同源红线（Fail-Closed）**：普通话配音段的 `cues`/`caption_text` 必须与 `strip_annotations(text)` 100% 逐字相等，英文及外语配音段的下行 `subtext` 必须与外语配音 `text` 100% 逐词相等（严禁摘要改写、省略修饰语或 `...` 截词；超长句一律跨多条顺序字幕切分；仅粤语 `language: "yue"` 口语配音+书面语字幕及显式 `allow_non_verbatim_cues: true` 平台风控词合规替换豁免），由 `polish-narration`、`narration_text_guard.py`、`first_draft_preflight.py`、`audit-episode` 与 `emit-vault-bundle` 闭环锁死。
- **多语种配音、选择性双语字幕与零溢出排版基线**：纯外语集自动清空中文 `prompt_text` 走纯参考声纹克隆 + 外语 `direction`（禁用英文 CMU `{...}` 音素），舞台区保持 100% 纯目标外语且底部呈现双层双语字幕；面向中文受众的中外语混用集仅在外语段呈现双语字幕；卡片与胶囊强制 `edgeMargin=82`（`x<=1198`）与超长词界双行均衡折行，详见 `docs/multilingual-production.md`。
