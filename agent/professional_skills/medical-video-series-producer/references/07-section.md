## 主题与集名交付

用户交付采用系列展示名和“集号_标题”目录，英文 series_id/episode_id 留在内容、制作、Stage 交接和内部 manifest。系列规划时登记 delivery.display_name，首次交付登记 delivery.episode_dirs；已交付名称固定，正文或标题修订不自动改路径。总入口为 publish/观看与发布.html，各系列统一观看页与全季文案合集，不以制作批次、日期或版本组织用户目录。

单集包器共享 delivery_layout.locations，更换后保持同一用户目录并刷新导航。publish_catalog 负责实际导航、只读链接检查和显式可恢复迁移；旧版与批次入口归 archive，指针和审看记录归 deliveries。缺少名字或导航仍保留有效候选与诊断，不升级审核状态，也不重编码未变媒体。方法见[用户交付目录与导航](../../../../docs/medical-sop/30_用户交付目录与导航SOP.md)。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../../docs/medical-sop/50_媒体文件生命周期与存储治理规范.md)区分**制作态过程数据**与**必存权威数据**（`working` → `sealed` → `retired`）。严禁在单集目录单独执行 `npm ci`/`npm install` 生成项目级 `node_modules`，统一通过 `paper_project build` 复用工作区共享构建依赖池（`.cache/node-deps/<fingerprint>`）；单集审看收尾运行 `paper_project prune --apply`，正式交付验收后运行 `paper_project seal --apply` 转入封存态（后续返修或构建会自动 `hydrate` 还原）；批次结束后运行 `project_lifecycle optimize --apply`（一键完成常规清理、退役修订谱系归档退场、交付备份限额裁剪、批量封存、APFS CoW 物理块去重与可选 `--include-work-prune`），并以 `plan_workspace_retention check` + `project_lifecycle report` 核对膨胀项归零。源文件、来源/许可、在制返修和问题单引用受保护；不可重建的唯一来源先保全。

初稿逐集消费[重拍经验与初稿进化](../../../../docs/medical-sop/50_纸剧场重拍经验与初稿进化.md)：核对相邻集实际故事、构图与事件、手物接触、现实尺度和图解层；缺失或低质量主体用 ImageGen 补透明原件，并在浅、深、彩底实际合成看边缘；去除“非真实影像”等无医学作用文字。完成后填写单集经验沉淀卡 (`opl-autocast/runtime/workbench/templates/series/09_episode_experience_note.md`)，把真实证据、可复用范围和失败条件带入下一集。
