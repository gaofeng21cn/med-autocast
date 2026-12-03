# Med AutoCast

医学科普视频演播、纸剧场动画合成与审片工作台（`opl.package.v2`）。遵循 **Progress First** 与 **本地文件归用户主权** 原则：

- **素材与脚本手工直改即读**：本地分镜脚本与动画素材允许随时手工调整；`mix-receipt.json` 的 `voice_sha256` / `score_sha256` 仅用于检测旁白/曲谱变更后自动触发重混音重渲染，确保音画同步。
- **严保本地数据目录**：严禁清理或重置未跟踪的 `.local/` 本地渲染资产目录。
- 修改后运行 `python3 scripts/verify_contracts.py` 与工作台单测验证。
