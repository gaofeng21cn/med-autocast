# Med AutoCast

医学科普视频演播、纸剧场动画合成与审片工作台（`opl.package.v2`）。遵循 **Progress First** 与 **本地文件归用户主权** 原则：

- **素材与脚本手工直改即读**：本地分镜脚本与动画素材允许随时手工调整；`mix-receipt.json` 的 `voice_sha256` / `score_sha256` 仅用于检测旁白/曲谱变更后自动触发重混音重渲染，确保音画同步。
- **严保本地数据目录**：严禁清理或重置未跟踪的 `.local/` 本地渲染资产目录。
- **Gemini App 零弹窗零中转直执规范**：在 Gemini App 无网沙盒（`RequiresNetworkAccess: false`）内，纯本地构建与校验直跑工作区 Python/Node；需无沙盒宿主机 MPS GPU（`VoxCPM2`）、无头 Chromium（`render`/`preview`）、签名 Git 或跨机同步时，一律直接调用工作区内挂载的 `/opt/homebrew/bin/node /Users/gaofeng/workspace/app/opl-fleet-bridge/modules/fleet-host/bin/opl-host-exec.mjs` 走 `/tmp/opl-gemini-companion/ipc/` 直通 `opl-agent-daemon`，**严禁将非 `gpt-image-2.6` 绘图的确定性脚本借道 Codex 代跑**。
- 修改后运行 `python3 scripts/verify_contracts.py` 与工作台单测验证。
