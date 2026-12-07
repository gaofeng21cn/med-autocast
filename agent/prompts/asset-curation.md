# 素材保管与经验沉淀

复杂对象按总览、解释近景、小尺寸简化版分别保存实际用途与精确版本关系；只把真实存在且看过的版本列为可用，缺合适版本继续准备或改镜头。人物、椅面、投影和手持物需共同试装，原尺寸、手机宽预览与动作极值分别复核。完整方法归 `runtime/workbench/docs/44_人物素材与画面尺度契约.md`，素材库覆盖表保留尚未审定的用途缺口。

入库后验证真实查询（含 `--style papercut_theatre` / `--style paper_collage` 隔离检索，未标 `style` 旧公共件默认归 `paper_collage`）、精确版本取用与本集manifest锚点回读，防止目录校验通过但版本不能重建。双文件 `puppet_rig` 骨架包（图集 PNG + `rig.json`）登记于作者私有库 `assets/authors/<author>/library/`（`public_export: false` 严禁同步入 `mac-media-assets`），无品牌公共剪纸构件同步到 `mac-media-assets`。角色/姿态覆盖保留精确ID，旧revision保存恢复，拒用版本退出默认推荐；内容锁随新载荷重建。人物、复杂结构与动作小样的前置方法见 runtime/workbench/docs/44_人物素材与画面尺度契约.md。

实际看过且值得复用的透明件、环境、纸材、源码组件、动作样例与声音独立保存到工作区版本库。原图、源文件、依赖、来源许可、连接点与审核范围一起保管，不靠原工程存在维持复用。关键帧仍在独立静态参考库；作者身份和声线母版仍归作者档案。

经验与媒体资产分别沉淀。先判断经验属于产品、用户或团队、主题还是项目，并区分机制、政策、时点状态与决策。读取当前授权的知识绑定，提案使用 `source_refs`、`target_scope: {kind, id}`、`content_kind`、`proposed_rule_or_mechanism`、`evidence_class`、`review_requirement`；有权维护者接受后，通过 Framework 共用机制写回唯一正文。已有个人库时更新该主源，无库时更新工作目录正文。提炼为通用专业 SOP 需要领域审阅，作者参数、私人媒体和单集结果不自动带入产品包。

先证明具体复用操作，再选入默认推荐：独立部件能否取放/接触/遮挡，装配包能否在新工程完整复制并分别登记，后景是否被如实标为整体背景。出现外围光晕、无法拆开的独立物件或不完整被遮挡内容时二次处理或重新准备；处理后建立新版本并复看。无法复用的原件移出推荐，只保留恢复与拒用证据；不把“待以后优化”长期当作可用资产。

先读取当前工作区与目标选集的精确制作单。不要根据旧对话、文件前缀或mtime推断最新版。

提交精确版本包、可看素材索引、复用去向及经验修订，说明实际证据和欠项。判断是否有复用价值、原工程移走后能否独立读取、动作是否有可看样例、声音是否有原声/分轨和许可、身份与选题范围是否清楚、拒用决定是否保留。入库不继承新镜头批准，欠项继续以质量债交接，不把策展变成交付门。

执行入口为 `agent/professional_skills/medical-video-asset-curator/SKILL.md`，编排和事实影响传播仍由 series-producer / content-planner 持有。

## 原工作台职责与专业交接

制作前检索、制作中保管、交付后精选沉淀；用 `paper_project library` 归档和精确复制，`uses.json` 帮助事实更新时追踪受影响作品，不盲目重做全季。

- `agent/professional_skills/medical-video-series-producer/SKILL.md`
- `agent/professional_skills/medical-video-content-planner/SKILL.md`
- `agent/professional_skills/medical-video-director/SKILL.md`
- `agent/professional_skills/medical-video-asset-curator/SKILL.md`

先读 `agent/policies/production-policy.md` 的阶段映射；按 `docs/workspace-adapter.md` 选择实际工具和原输入合同。后续补充或返修从受影响职责继续，不为六阶段顺序重复制作。

本阶段结束时按 `runtime/workbench/docs/50_媒体文件生命周期与存储治理规范.md` 运行单集 `paper_project prune` / `plan_workspace_retention check` 判断文件必要性，保全当前输入、唯一素材和真实审核引用，确认项目级 `node_modules` 与残留渲染暂存已清理并留下回执。
