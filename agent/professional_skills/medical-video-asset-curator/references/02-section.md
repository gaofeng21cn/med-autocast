## 按故事发现、装配与声音选择

先用 `media_asset_library query --query <中文对象/情绪> --category <分类> --motion-action <动作> --story-role <叙事用途>` 查看候选；分类可用中文名或技术 ID。缺少标签仍看原件，不要求补齐字段才能继续。名称、同义词、动作和用途优先匹配，来源记录只辅助追溯。

`media_asset_library collections` 给出可重组装配、事件组合及独立配乐/拟音描述；`query --collection <ID>` 查组合内原件。装配集合不是固定场景，事件套件不是固定故事：导演可删改成员、调整视角和接触点、改节奏或新创。实际看随库 `tools/preview-engine/index.html` 的动作小样与 `audio.html` 的分轨/变体，网页用库根本地HTTP服务打开。

确定用途后 `use-collection --project <单集路径> --id <组合ID>` 按原精确版本分别导入部件，记录组合来源与本镜头待审范围；个别成员缺失只记录债务，已成功导入的不丢失。用可见内容 bounds、原图坐标接触点和实际装配调整比例，不能把透明外框相同当尺寸相同。

成熟度分别读原件、静态换底、组合试装、连续动作、医学和听感证据；一组小样的通过不批准另一组或整个原件的所有动作。配乐按情绪、速度、分轨密度、尾音和旁白空间选择，拟音只挂实际接触事件。登记的时长和格式不是听感批准。

新素材登记可附 `discovery` 标签：category、aliases、story_roles、actions等；外库同步保留人工策展发现层。几何绑定原件revision，换图不沿用旧bounds。缺少分类不阻断按标题、用途发现和新创。完整方法见随包 docs/32_资产发现与可重组事件SOP.md。

制作、修订收尾和清理前按[媒体文件生命周期规范](../../../../docs/medical-sop/50_媒体文件生命周期与存储治理规范.md)先判定保留必要性，再清理派生物或无损保留必要证据。严禁在单集目录长期留存项目级 `node_modules`（构建统一使用共享依赖池 `shared_node_deps`），收尾运行 `paper_project prune --apply` 或 `plan_workspace_retention check` 复核。源文件、来源/许可、当前输入、在制返修和问题单引用受保护；不可重建的唯一来源先保全。默认不跨集复制缓存、历史混音和整套审看片。
