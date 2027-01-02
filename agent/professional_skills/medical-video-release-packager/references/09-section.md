## 同语种字幕 100% 逐字逐词同源门禁

- 交付与预检强制执行 `audit_timed_cues_and_srt_verbatim`（已内置于 `first_draft_preflight.py`、`audit-episode`、`audit_delivery_compliance` 与 `emit-vault-bundle`）：核验编译态 `score.json#cues` 与 `subtitles.srt` 同 `narration.json` 配音正文 100% 逐字逐词一致（仅粤语 `language: "yue"` 及显式 `allow_non_verbatim_cues: true` 风控合规替换豁免）。
