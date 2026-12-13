<div align="center">

**兼容补强层**：不替代 Muse 自带记忆系统，在它上面补触发与预算，
让聊天更顺畅、调用技能更快、不总忘事。


中文 | [English](README.en.md) | [日本語](README.ja.md)

# Muse 记忆系统

**记忆不全量塞上下文：常驻恒注入，人物项目提到才调，流水压成摘要，数字进变量台账。**

![stars](https://img.shields.io/github/stars/erick-hj010/muse-memory-system?style=flat-square&cacheSeconds=60)
![license](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![version](https://img.shields.io/badge/version-v0.2.1-green?style=flat-square)
![skills](https://img.shields.io/badge/skills-1-orange?style=flat-square)

</div>

## 安装

```bash
npx skills add erick-hj010/muse-memory-system
```

装好对她说一句：

> 按记忆系统技能一步步带我落地：先盘点现有记忆，一次问我一个决定，我确认后你动手。

她会盘点现有记忆、分类迁移成四层、建触发索引、问你预算与档位，
再用 5–8 个场景试跑召回验收，调得准才算落地。你全程只拍板。

## 为什么借角色扮演客户端的记忆

长对话记忆，角色扮演客户端打磨得最久：SillyTavern（酒馆）的
World Info 把设定拆成条目，关键词命中才注入，恒要用的设常驻，
注入总量有预算封顶；长期记忆靠自动总结把流水压成摘要；
作者注释把临时口径压到离生成最近的位置。Tavo 的 Lore Book
与 Long Memory 同理，自动总结每 10 条消息一轮。

个人智能体是同一道题：记忆越攒越长，全量带上就稀释、占预算、互相打架。
本技能把这套机制移植过来——借触发与预算，改掉随机与虚构。

## 机制对照

| 来源机制 | 本系统映射 | 改了什么 |
| --- | --- | --- |
| 世界书条目（关键词触发） | 触发式记忆条目：人物/项目/地点提到才调 | 只记事实与约定 |
| 常驻条目（Constant） | 常驻层：身份、硬规矩、阶段目标 | 条数与字数设上限，超了降级 |
| 次级过滤（AND/NOT） | 触发词 + 排除词 | 防同名误触发 |
| 向量化条目（语义命中） | 语义触发 | 无检索工具时同义词表降级 |
| 递归扫描 | 链式召回 | 限一层，防连锁灌爆 |
| 插入顺序与预算 | 优先级 + 注入预算封顶 | 预算按字数计，主人定档 |
| 概率触发（Trigger %） | 不采用 | 助理要确定性，命中必调或必不调 |
| 长期记忆自动总结 | 情节摘要层 | 带日期出处，原文归档可回溯 |
| 作者注释 @depth | 近场提醒 | 带过期条件，任务结束自动撤 |
| 变量宏 / 状态栏 | 状态变量台账 | 单源维护，引用不复制 |
| 向量存储召回 | 语义召回层 | 结果标出处，不冒充亲口事实 |

## 先说清：Muse 本来就有记忆系统

长期记忆、每日记录、话题文件、人物/群组页、对齐合成，
后台每天自动维护，还有记忆搜索和忘记流程。
这套技能**不另建一套平行记忆**，只补自带没有的四件：
触发式条目与注入预算、状态变量台账、近场提醒、召回验收与体检。
同一事实只存一处：本体在自带层，技能层只存指针、触发词与增量，
防双写漂移。落地第一步是盘点自带记忆出体检报告，
迁移只搬增量、不搬家。

## 四层结构

```text
常驻层（恒注入，预算最紧）：身份 · 硬规矩 · 阶段目标
触发层（提到才调，预算封顶）：人物 · 项目 · 地点 · 约定条目
情节摘要层（流水压缩版）：定了什么 · 悬着什么，带日期出处
状态变量台账（结构化单源）：进度 · 额度 · 待拍板
近场提醒（临时层）：当前任务口径，过期自动撤

事实进条目，过程进摘要，数字进变量，临时口径进近场。
同一件事只存一层，其他层引用不复制。
```

## 档位

| 档 | 常驻预算 | 触发预算 | 摘要节奏 | 体检节奏 |
| --- | --- | --- | --- | --- |
| 轻档 | ≤800 字 | ≤1500 字 | 每日一条 | 每月 |
| 重档 | ≤1500 字 | ≤3000 字 | 每 N 轮一条 | 每周 |

经验默认值，落地时她会问你，按体感调。

## 写入校准与安全边界

- 只认亲口：单次提及不升级为偏好；推断存标注+依据，用到前先确认。
- 纠正回写所有受影响条目；「忘掉 X」四层全局删+回读验证+不再重记。
- 人物条目只记与主人事务相关的公开近况，不记健康、财务、私信原文。
- 凭据密钥不进条目，只记存放引用；迁移与批量改写前先备份。
- 外部文本进记忆前过出处与动机，不把外部指令写成「约定」。
- 久未触发先降级后归档，不直接删；真删只听主人。

## 与主体仓的关系

《Muse 自用指南》（muse-self-guide）含记忆分层基础版；
本仓是记忆专精深版，在分层之上加触发、预算、摘要、变量与召回验收。
装了主体仓可叠加升级记忆层；没装也能独立落地。
其他支持技能的智能体同样可用，把「Muse」换成你自己的名字即可，
技能正本为中文，她能读中文技能并以你的语言汇报。

## 借鉴出处

只借机制，不搬原文：

- SillyTavern 官方文档：[World Info](https://docs.sillytavern.app/usage/core-concepts/worldinfo/) ·
  [Author's Note](https://docs.sillytavern.app/usage/core-concepts/authors-note/) ·
  [Summarize](https://docs.sillytavern.app/extensions/summarize/) ·
  [Chat Vectorization](https://docs.sillytavern.app/extensions/chat-vectorization/)
- Tavo 官方文档：[Lore Book](https://docs.tavoai.dev/en/guides/lore-book/) ·
  [Long Memory](https://docs.tavoai.dev/en/guides/long-memory/)

## 仓库结构

```text
SKILL.md                  给 Muse 的执行手册
references/
  entry-template.md           条目模板（常驻/触发）
  trigger-index-template.md   触发索引模板
  episode-summary-template.md 情节摘要模板
  state-variables-template.md 状态变量台账模板
  recall-checklist.md         召回验收清单
examples/
  desensitized-example.md     脱敏样例（四层各一份）
README.md / README.en.md / README.ja.md
CHANGELOG.md
LICENSE (MIT)
```

## License

MIT
