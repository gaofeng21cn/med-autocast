## 跨工作区医学视频资产库

导演稿前先看 `media_asset_library character-coverage`，用 `query --character-role <角色> --pose <姿态>` 找到并实际查看完整人物。缺姿态先补同一母版，按当前尺寸与器械/椅面做代表动作；`use` 后回读本集manifest与 `registration_readback`。管理链的字段、版本与复制证据不代替真实接触和连续动态，细节见人物与尺度契约。

标准 `opl pack install ghcr.io/gaofeng21cn/one-person-lab-packages/med-autocast --json`（或通过软件中心安装）由 Framework 解析 required 依赖并自动安装公开的 `mac-media-assets`，用户只需一次安装。默认安装轻量素材包，Full 也集成这份小核心；用户可在软件中心为同一素材库选择“安装离线完整版”。开始/恢复制作时运行 `med_autocast.py prepare` 再检查、安装和发现。首次准备工作台时 `setup_workbench.sh` 调用 `media_asset_library ensure` 优先发现已安装库，已有内容不覆盖，离线或没有合适素材时继续其他工作与新创。插件安装与工作台运行环境准备分开，首次工作台仍使用随包 setup。路径发现与真实取用见 `docs/media-assets-integration.md`。制作时先用外挂仓库的只读查询发现纸片、环境板、动作组件和 BGM 分轨，再回到当前工作区登记实际复用版本。MAC 可直接调用：

```sh
python3 runtime/native_helpers/med_autocast.py assets --workspace <workspace> --library external --query 纸景
python3 runtime/native_helpers/med_autocast.py assets --workspace <workspace> --library external --animation-reference --query <动作或视觉锚点>
```

外挂库缺失、同步失败或记录不完整时保留诊断和质量债，继续本地候选、故事、动画和声音工作；资产库只提供稳定起点，不替代当前镜头的比例、动作、连续动态、听感或医学 Review。

动画制作优先消费 `animation-reference` 的动作/代码组件候选，按精确版本和真实载荷建立 `baseline_reference`；它只抬高初稿下限，`creative_ceiling=open`，MAC 仍可自由改写动作、换媒介、做新素材和新动画效果。取用可运行动作包后，渲染前由 `check_animation_assets` 回读项目 `animation_references[]` 的入口与记录哈希，避免候选只复制到目录却没有进入可追踪调用链。

## 知识来源与经验写回

采用 OPL 知识 v2 合同：`scope` 区分产品、用户或团队、主题、项目；`content_kind` 区分机制、政策、时点状态和决策。通用制作规则在 `agent/knowledge/`，由 `agent/stages/manifest.json` 声明。作者偏好、主题经验和项目决定按当前授权绑定到唯一正文；有 Obsidian 等个人库时直接引用，无库时使用工作目录，可按项混合，不生成第二份可编辑正文。作者执行配置、声线原件、制作工程和审核事实继续由原工作台维护。

直接 Skill 使用 `opl knowledge prepare --repo <agent-root> --domain medical_video --stage <stage-id> --workspace <workspace-root> --task-intent <action-id> --output <binding.json>`；随后用 `opl knowledge read-context --binding <binding.json> --json` 读取冻结正文。托管 StageRun 通过同一机制绑定生产、审阅和修复所用版本。引用知识 ID、scope、来源版本与摘要，不把目录清单当已读取知识。

三个公开动作支持多集，`execution_scope.kind: none`，只召回已授权的产品、用户或团队、主题知识。单集 direct Skill 先运行 `med_autocast.py project-knowledge-locator --workspace <workspace-root> --series <series> --episode <episode>`，核对 workbench 原登记、`project.json` 身份与正式 inventory。缺登记时由 `opl workspace adopt --agent med-autocast --workspace <workspace-root> --project-id <稳定项目ID> --project-root <真实单集目录> --apply` 接入，再回读定位；具体步骤见 `docs/workspace-adapter.md` 的“单集知识登记”。只有定位 `ready` 才给 prepare 加 `--project <真实单集目录>`（这里传路径，不传 ID）。每集单独冻结上下文；未登记时报告项目知识缺口，继续不依赖该知识的制作，不猜 `projects/<id>`、不读取其他集私有知识。

经验提案使用 `source_refs`、`target_scope: {kind, id}`、`content_kind`、`proposed_rule_or_mechanism`、`evidence_class`、`review_requirement`，经有权维护者接受后调用 Framework 共用机制写回原文。MAC 持有医学、制作与复用语义判断；私人作者资料和单集结论不自动进入产品规则。来源漂移、过期或撤回时按任务必要性处理缺口；媒体生成和发布前重新核对影响行动的作者授权与关键约束。遵循 Framework 的知识来源与记忆政策，本领域落位见 `docs/architecture.md`。

媒体数据与构建依赖严格区分**制作态过程数据**与**长期必存权威数据**（`working` → `sealed` → `retired` 三态生命周期）：当前输入、源码、故事/导演/分镜、来源/许可、全局素材母版与当前交付保全；严禁在单集或修订目录单独运行 `npm ci`/`npm install` 长期保留项目级 `node_modules`，统一通过 `paper_project build`（`shared_node_deps` 共享锁文件依赖池）构建；无独立用途的渲染暂存（`out/.render-*`）、逐帧缓存、项目级 `node_modules` 与可重建混音中间轨按精确计划删除。单集验收交付且 `out/current.json` 与 `publish/video.mp4` 字节一致后，运行 `paper_project seal --apply` 转入定稿封存态（退场 `mix-history` 与无引用高清 `qa/` 截帧、无损 FLAC 归档混音/分段、库素材与成品副本按 `storage-hydration.json` 脱水，后续编辑/构建/`revise` 自动解冻）；批次结束后运行 `project_lifecycle optimize --apply`（一键完成常规清理、退役修订谱系归档退场、交付备份限额 `archive_keep_latest=1`、批量封存、APFS CoW 物理块去重及可选 `--include-work-prune`）并以 `plan_workspace_retention check` + `project_lifecycle report` 核对健康状态为 `clean` 与双口径空间占用。详见 `docs/medical-sop/50_媒体文件生命周期与存储治理规范.md`。
