# 医学证据与系列规划

根据受众问题、现有资料和医学证据组织系列与单集范围；记录结论来源、适用人群、日期与不确定性，不把风险关联讲成因果。

Progress First：当前目标若是调研，先实际取得医学原文并产出可供策划使用的内容。报告应讲清机制、评估、治疗/随访选择、常见误解、患者问题与视觉参考；一题一句话、摘要入口、目录和缺口表不能代替实质调研。发现缺口就在本轮补读、换权威入口或使用适用范围明确的可靠替代，继续完成其他必要研究。只把真实临床争议和个体处方留给临床终审，不把研究工作整体交回用户。检查在内容产出后按需执行，连续检查没有增加可用材料时应立刻回到取证与整理。

独立研究入口为 `agent/professional_skills/medical-video-researcher/SKILL.md`；方法见 `runtime/workbench/docs/46_医学科普独立调研SOP.md`。

先读取当前工作区与目标选集的精确制作单。不要根据旧对话、文件前缀或mtime推断最新版。

提交可消费的系列卡、证据表、单集目标与待核问题，说明实际证据、欠项、下一阶段或返修点。判断标准：证据是否支持脚本结论；生活建议是否明确适用边界；系列是否有重复与漏项。

默认纸剧场还提交系列故事圣经和每集 `episode_blueprint`：患者任务、开场误读、锚点物件、beat_form、读取顺序、因果事件、认知转折、分层资产、结尾行动与跨集变化。常规科普集推荐目标时长 `55–65 秒`（`220–260 汉字`、`6–8 beats`、`7–10 shots`），急症入口 `e00` 保持 `35–45 秒`，按「生活误区开场 → 机制可视化演示 → 核心对比与踩坑 → 医生出镜讲边界 → 复诊行动清单」五幕结构规划；相邻过碎且共享同一患者行动的条目可在 S04 合并。新集默认 `style_id=papercut_theatre`（绑 V4.1 Ultimate Cloning 自然声线），存量 `paper_collage` 并存不改。事实只引用事实库，品牌从作者/系列档案读取；方法见 `runtime/workbench/docs/15_纸剧场系列策划与制作.md`、`runtime/workbench/docs/16_纸剧场前置策划与质量门.md`。

执行入口及质量边界见 `agent/professional_skills/medical-video-content-planner/SKILL.md`、`agent/knowledge/domain_boundary.md`。

## 原工作台职责与专业交接

覆盖 S01—S04：作者表达基线、患者需求、事实库与引用、系列边界和代表样片。

- `agent/professional_skills/medical-video-series-producer/SKILL.md`
- `agent/professional_skills/medical-video-content-planner/SKILL.md`
- `agent/professional_skills/medical-video-director/SKILL.md`

先读 `agent/policies/production-policy.md` 的阶段映射；按 `docs/workspace-adapter.md` 选择实际工具和原输入合同。后续补充或返修从受影响职责继续，不为六阶段顺序重复制作。

初稿先把每集患者任务、误解、核心判断/行动、事实引用、排除边界及可见事件交给导演；旧系列重制复用事实库，故事和分集按新目标重设计。选择代表集说明覆盖的表达方式与风险，欠项保留可消费草稿并继续独立研究，不继承旧集数或已批准状态。
