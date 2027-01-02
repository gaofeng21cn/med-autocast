# 独立 MAC 媒体库接入

`mac-media-assets` 独立保管媒体、独立原记录、来源/审核边界与入口 Skill；MAC 持有工作流、作者档案和当前镜头审核。复用提高初稿下限，导演可适配、替换、网上找合法素材或 ImageGen 新创；不设复用率，不固定疾病故事、镜头数、构图或风格。

## 安装与发现

标准安装 `opl pack install ghcr.io/gaofeng21cn/one-person-lab-packages/med-autocast --json` 由 OPL Framework 解析 required 依赖，先自动安装公开的 `mac-media-assets` 轻量目录包，再安装 MAC；更新同样使用 Framework 的 `opl pack update` / `ensure` 入口。用户只执行一次 MAC 安装，不必单独安装素材 Skill 或手动克隆。资产库作为独立 headless 能力包，媒体与入口可由 MAC 调用，不占用普通对话的 Skill 入口。分发通过各自的 OCI 软件包，来源及版权证据随素材保存。

首次准备工作台使用 `bash opl-autocast/runtime/workbench/scripts/setup_workbench.sh --workspace <目录>`。它调用 `media_asset_library ensure`，优先发现已安装的资产库；已有配置或兄弟目录仍可复用。缺失才从公开 GitHub 仓库获取并校验。已有库不隐式 fetch、reset 或覆盖；部分目录有内容时保留并诊断。直接使用原生 Codex 插件安装入口不会运行工作台 shell，也不会替代 Framework 的依赖安装入口。

安装依赖保证库自动到位；创作阶段仍 Progress First：离线、没有合适元素或素材欠项时可继续其他工作、找合法来源或 ImageGen 新创，不用素材匹配结果阻断故事与制作。已安装的媒体可离线查询和复制。

`workbench.yaml.asset_library.root` 是已有工作区的路径权威。没有可用默认路径时查找 `MAC_MEDIA_ASSETS_ROOT`、共享 companion 目录、OPL headless 原生载体及已安装 Skill/插件；`CODEX_HOME`、`OPL_COMPANION_SOURCES_ROOT` 可指定宿主位置。自动创建的相对默认值不覆盖用户配置。`asset_library.enabled: false` 停用发现，`auto_install: false` 停用自动下载；手工已有库仍可只读使用。

## 制作的真实工具

新版库默认保留轻量索引与原记录，媒体在选中后获取。`status/query` 不下载；`use` 在缺少原件时调用库内 `media_store fetch`，核对长度和SHA-256后复制到独立项目。共享缓存可用 `asset_library.cache_root` 和 `cache_limit_bytes` 配置；`offline: true` 或 `auto_fetch: false` 仅使用已获取字节。离线制作前可在库内按主题、分类或精确版本预取并 `--pin`；项目副本不受缓存清理影响。已有完整库、作者档案和自定义路径保持原样。

`query --system 呼吸 --patient-task 理解身体功能` 可按医学任务发现素材。查询的 `storage.fetch_required` 明确原件是否缺失；登记存在和下载完成均不替代当前镜头的实看、连续动作及医学审核。

```sh
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py status --workspace .
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py ensure --workspace .
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py query --workspace . --query 纸景
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py character-coverage --workspace .
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py query --workspace . --character-role 老年男性 --pose walk
.venv/bin/python opl-autocast/runtime/workbench/scripts/media_asset_library.py use --workspace . --project productions/<系列>/<单集>/<版本> --id 'paper:<ID>@<REV>'
```

`status/query` 只读，不隐式下载或更新。查询返回真实原件绝对路径、动作样例和本库 Skill 入口；导演需看原件，判断其动作职责、比例、媒介与医学含义。查询为空也可继续导演工作和新创。

默认检索每个资产身份返回一个当前版本，覆盖表保存精确 ID；`query --id <完整ID>` 回读指定版本，`--all-versions` 供追溯。`human_scale` 将设计身高与具体图像的尺寸、哈希和身体段标定绑定，形成原图像素/厘米；同场使用共同场景像素/厘米。`registration_readback` 核对锚点，`human_scale_readback` 核对项目注解完整复制，二者不批准真实比例或接触。按角色批填的身高仅为候选，标定 pending 不能当作已可自动排景；使用时不改不可变原包，精确版本注解随项目快照保留。详见[人物与尺度契约](44_人物素材与画面尺度契约.md)。

`use` 校验精确 ID、原记录、每个载荷哈希及作者范围；再接到已有 `animation_library.archive/reuse`，独立保管本地版本包、复制到项目并记录 uses 和 external-source。当前视觉/医学审核重新 pending，静态 `reference_only` 不导入运动素材清单。品牌、人物和声线不写死进通用 Skill。遇到不合适或缺证据的条目换材，不把拒用变成整个 Stage 的停止。

精选新创由策展阶段同步进独立库，保留源文件、许可/生成回执、内容边界、接触点、可看动作、适用与失败条件。新增图登记、同步时自动预备无损使用版，`use` 和完整打包共用同一来源SHA/策略缓存。图片核对完整RGBA及ICC，PCM音频核对解码采样、声道和采样率；不更小或不能完整保留时使用原格式。原记录继续描述母版，项目快照记录派生版本及原件来源，锚点和人物标尺随精确哈希迁移。库更新不自动替换旧片，文件校验不批准医学、艺术、动态或听感。

公开资产库只接收通用、无作者署名的媒体与组件。医生形象、授权声线、品牌参数、签名音乐和带品牌样片保管在私有作者工作区，不通过公共同步发布；发布前实际查看全部附带媒体。

分类、中文发现、可重组装配与事件取用已接入，参见 [资产发现与可重组事件 SOP](32_资产发现与可重组事件SOP.md)。新故事按对象、动作和叙事用途查库，先看实际小样；部件几何随版本独立记录，集合成员欠项不阻断其他工作。

完整离线安装可保存直接使用的WebP/AAC/FLAC与去重媒体。`status/query/use` 发现与当前核心索引、内容锁匹配的离线安装后使用其压缩版本；旧ID按来源映射到新revision，保留独立扩展名、哈希、坐标和当前镜头待审状态。项目复制仍独立，缓存清理不删除项目文件。

源头写入与每日补漏由素材库统一保管。库根AGENTS.md规定压缩格式、原件保全和事实登记；底层archive完成一般/选题范围素材登记后自动通知素材库owner，私有作者材料继续留在作者库。日常prepare由repository_media全仓扫描直接写入的记录与媒体，自动整理为无损使用版、去重并更新引用；缺少用途或审查信息保留待补，其他处理继续。无需每个创作脚本重复实现压缩。

## 多风格检索隔离与 2.5 头身 `puppet_rig` 骨架包（2026-12-07 增补）

- **`--style` 检索隔离**：`media_asset_library.py query` 与 `mac-media-assets/tools/query_assets.py` 均支持 `--style <style_id>`（如 `--style papercut_theatre` 或 `--style paper_collage`）。历史未标 `style` 的 `paper-theatre` 存量条目在筛选时默认归为 `paper_collage`，避免多种风格在同一镜内误混。
- **分层骨架双文件包（`puppet_rig`）**：2.5 头身分层人物以 `asset_bundle` + `discovery.medium: ["puppet_rig"]` 组合登记图集 PNG 与 `rig.json`；公共医学解剖/道具剪纸进入 `mac-media-assets`（标 `style: ["papercut_theatre"]`），作者专属角色骨架仍严格保留在 `assets/authors/<author_id>/library/`（`public_export: false`）。
