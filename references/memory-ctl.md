# memory_ctl v0.3 接口速查

通用参数：`--root <原生记忆根>`（**必填、显式指定**，与技能安装位置和 cwd 无关）、`--data-dir <相对 root 的目录>`（默认 `.muse-memory-v03`）。脚本路径按技能实际安装位置写；cwd 不决定读哪份索引，只认 `--root`。索引文件 `<root>/<data-dir>/index.json` 只含增量与事件，不含事实正文。所有预算均计 Unicode 字符并包含 JSON 封套及末尾换行。`--root` 目录不存在、或索引未初始化（除 `state set` 外）时明确报错 exit 2 并给出路径，不返回空结果。

```sh
python3 scripts/memory_ctl.py --root <原生记忆根> boot --max-chars 800
python3 scripts/memory_ctl.py --root <原生记忆根> recall "阿哲那边播客怎么样" --max-chars 1500
python3 scripts/memory_ctl.py --root <原生记忆根> state set --entity 阿哲 --key relation.level --value 熟悉 --pointer memory/people/阿哲.md#关系 --source memory/people/阿哲.md#关系 --trigger 阿哲 --alias 哲哥 --delta "状态增量"
python3 scripts/memory_ctl.py --root <原生记忆根> state confirm --id <ID> --source memory/people/阿哲.md#关系 --confirm
python3 scripts/memory_ctl.py --root <原生记忆根> state resolve --entity 阿哲 --key relation.level --keep <ID> --source memory/people/阿哲.md#关系 --confirm
python3 scripts/memory_ctl.py --root <原生记忆根> state retire --id <ID> --source memory/people/阿哲.md#关系
python3 scripts/memory_ctl.py --root <原生记忆根> state delete --id <ID> --source memory/people/阿哲.md#关系 --confirm
python3 scripts/memory_ctl.py --root <原生记忆根> forget-sync --entity 阿哲
python3 scripts/memory_ctl.py --root <原生记忆根> audit-reconcile
```

语义（round6 写死）：

- 分组键是 `(entity, key)`：通用 key 跨人不串组，输出组带 `entity`；`resolve` 必须带 `--entity`，只裁决该实体该 key 的冲突组。
- `state set` 缺省 confidence 为 `inferred`，且**默认 supersede 同 (entity, key) 的旧 active 记录**，常规更新不造冲突；加 `--coexist` 才保留并存值，冲突只留真正未裁决的并存。已裁决淘汰的值重写须新用户依据和 `--confirm`。
- `state retire` 把单条 active 记录置 `retired`（待办完成/变量失效，boot 不再出现）；`state delete --confirm` 物理删除单条及其事件引用。两者都记事件。
- 设置 confirmed 必须同时给 `--confirm` 与 `--source`。`--confirm` 是模型自报标志：**confirmed 是协议自律，不是实现保证**；实现只校验 `--source` 与 `--pointer` 指向的文件在 root 内真实存在（不存在报错、不落盘），标题存在性由 audit 查。
- resolve 仅将同组不同值的其余记录标记为 superseded，不替用户选值、不自动晋升置信度，须先向用户呈现冲突。用户明确纠正时不走 resolve，当场 `state set` 新值（默认 supersede）并回写原生层；普通陈述与既有记录冲突才先询问、裁定后 resolve。
- boot/recall 输出 JSON：顶层 `notice` 仅一份、`truncated` 为未装入组数、`groups` 为完整冲突组。P0 仅接收用户已确认且不过期的身份/硬约束，**P0 总量校验固定 800 字不随档位变**；重档常驻 ≤1500 指技能层常驻索引总量，可把 `boot --max-chars` 调高到 1500，但 P0 本身仍 ≤800。P0 超过启动预算时返回清晰错误，不会静默输出空库。
- recall 无命中时由技能协议回退到宿主 `muse.memory_search`，回收内容仍为 inferred 待核实。排除词先做 NFKC、大小写、不可见格式字符和标点归一化；别名需完整出现，英文别名需词边界。
- `forget-sync` 应在宿主忘记流程确认后执行；与 recall 共用归一化（NFKC/大小写/标点抹平，全角与连字符变体都命中），删除实体及别名相关记录，清理他人记录中含别名的 trigger/delta/value、别名、排除项和入向链接，并删除带相关内容的事件快照。`residual` 是结构化字段级回读检查（不查 status 等 schema 词，实体名 `active` 不误报），并非平台全局副本证明。
- `audit-reconcile` 只读；检查 pointer 文件/标题、变量复核周期与长期冲突，增加 `pointer_unreadable`；**不查 value/delta 与原生正文的语义漂移**（标题未变的漂移识别未实现，需体检抽查回原文）。
- 索引格式是单个 JSON 文档，不能向 `index.json` 追加 JSONL；禁止并发手工编辑。
