## 外挂库接入

跨工作区资产通过工作台 `workbench.yaml.asset_library.root` 指向外挂仓库。准备新集时先查询并实际查看载荷，交付后同步有复用价值的纸件、动作源码、BGM 分轨和失败原因；精确版本写入本集 manifest/uses。查询或同步不是启动门，外部库不可用时继续 Progress First。初稿前置动作见 `docs/medical-sop/29_医学视频资产库与初稿前置质量SOP.md`。


独立 `mac-media-assets` 是默认发现入口。动画制作先用 native `assets --library external --animation-reference --query <动作或视觉锚点>` 得到按可运行动作、代码组件、分层部件和环境排序的候选，再实际查看 `resolved_payloads` 的原图/动作与本库 Skill。它只提供可复用下限，`creative_ceiling=open`；按本集故事决定复用、适配、另找合法素材或 ImageGen 新创，不设复用率，也不让已有素材决定故事、构图、风格、镜头数或新效果。库缺失、无匹配或旧素材不合适时继续新创与其他工作，质量债随交接保留。实际取用用 `media_asset_library use --project <单集路径> --id <精确外库ID>`；取用动作/代码包后检查项目 `animation_references[]`，再沿用工作台版本包与 uses，复制后当前镜头重新审查；作者范围仍按作者档案约束。安装/发现方法见 `docs/media-assets-integration.md`。

公共同步只接收通用或选题范围的无品牌素材。作者专属形象、授权声线、品牌参数、签名音乐及带品牌的样片保管在私有作者工作区；公开前查看全部附带媒体，不以“不默认推荐”代替公开授权。外挂库发现优先使用当前受管理载体，避免回到已淘汰的旧缓存。
