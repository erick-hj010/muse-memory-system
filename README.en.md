<div align="center">

**A compatibility layer, not a replacement**: it sits on top of Muse's
built-in memory, adding triggers and budgets — smoother chats, faster
skill invocation, fewer forgotten things.


[中文](README.md) | English | [日本語](README.ja.md)

# Muse Memory System

**Memory without stuffing the whole context: constants always on, people and projects recalled on mention, history compressed into episode summaries, numbers kept in a state ledger.**

![stars](https://img.shields.io/github/stars/erick-hj010/muse-memory-system?style=flat-square&cacheSeconds=60)
![license](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
![version](https://img.shields.io/badge/version-v0.2.1-green?style=flat-square)
![skills](https://img.shields.io/badge/skills-1-orange?style=flat-square)

</div>

> This page is AI-translated and author-reviewed. The skill itself (SKILL.md) is in Chinese; your Muse can read it and report back in your language.

## Install

```bash
npx skills add erick-hj010/muse-memory-system
```

Then say one sentence:

> Set up the memory system step by step: inventory my current memory first, ask me one decision at a time, and act after I confirm.

She inventories existing memory, migrates it into four layers, builds a trigger index, asks your budget and tier, then runs 5–8 recall test scenes. It only counts as landed when recall is accurate. You only make decisions.

## First: Muse already has a memory system

Long-term memory, daily records, topic files, people/group pages and
alignment synthesis are maintained daily in the background, with memory
search and a forget flow. This skill does **not** build a parallel memory;
it only adds four things the built-in system lacks: triggered entries with
an injection budget, a state-variable ledger, near-field reminders, and
recall acceptance plus audits. One fact lives in one place: the body stays
in the built-in layer, the skill layer keeps pointers, triggers and deltas
only — no double-writing, no drift. Setup starts with an audit report of
the built-in memory; migration moves deltas, not the furniture.

## Why borrow from roleplay clients

Roleplay clients have refined long-chat memory the longest. SillyTavern's World Info splits lore into entries injected only on keyword hits, with constant entries always on and a token budget capping the total. Long memory compresses history into rolling summaries. Author's Note pins temporary instructions near generation. Tavo's Lore Book and Long Memory do the same, auto-summarizing every 10 messages.

A personal agent faces the same problem: memory grows, and carrying all of it every turn dilutes relevance, burns budget, and creates contradictions. This skill ports the mechanism — borrowing triggers and budgets, dropping randomness and fiction.

## Mechanism mapping

| Source mechanism | This system | What changed |
| --- | --- | --- |
| Lorebook entries (keyword-triggered) | Triggered memory entries: people/projects/places on mention | Facts and agreements only |
| Constant entries | Constant layer: identity, hard rules, current goals | Count and length capped; overflow demotes |
| Secondary filters (AND/NOT) | Trigger words + exclusion words | Prevents same-name false hits |
| Vectorized entries (semantic) | Semantic triggering | Synonym table fallback without retrieval tools |
| Recursive scanning | Chained recall | One level only, no cascade flooding |
| Insertion order & budget | Priority + injection budget cap | Budget in characters, owner sets tier |
| Probability trigger (Trigger %) | Not adopted | An assistant needs determinism |
| Auto long-memory summary | Episode summary layer | Dated, sourced, originals archived |
| Author's Note @depth | Near-field reminders | Expiry conditions; auto-retract after task |
| Variable macros / status bars | State variable ledger | Single source; reference, don't copy |
| Vector storage recall | Semantic recall layer | Results carry provenance |

## Four layers

```text
Constant (always on, tightest budget): identity · hard rules · goals
Triggered (on mention, budget-capped): people · projects · places · agreements
Episode summaries (compressed history): decided · pending, dated & sourced
State variables (structured single source): progress · quotas · decisions pending
Near-field reminders (temporary): current-task rules, auto-expire

Facts go to entries, process to summaries, numbers to variables,
temporary rules to near-field. One fact lives in one layer only.
```

## Tiers

| Tier | Constant budget | Triggered budget | Summary cadence | Audit cadence |
| --- | --- | --- | --- | --- |
| Light | ≤800 chars | ≤1500 chars | Daily | Monthly |
| Heavy | ≤1500 chars | ≤3000 chars | Every N turns | Weekly |

Experience-based defaults; she asks at setup, tune by feel.

## Write calibration & safety

- Owner's own words only count as fact; single mentions never become preferences. Inferences are labeled with basis and confirmed before use.
- Corrections rewrite every affected entry. "Forget X" deletes across all layers, verifies by read-back, and is never re-recorded.
- People entries hold only public, owner-relevant context — no health, finances, or private message text.
- Credentials never enter entries, only storage references. Back up before migration or bulk edits.
- External text passes provenance and motive checks before entering memory.
- Long-untriggered entries demote, then archive — never silently deleted.

## Relation to the main guide

[Muse Self-Guide](https://github.com/erick-hj010/muse-self-guide) includes basic layered memory. This repo is the memory specialist edition: triggers, budgets, summaries, variables, and recall acceptance on top. It stacks onto the guide or stands alone. Other skill-capable agents can use it too — swap the name.

## Sources borrowed from

Mechanisms only, no copied text:

- SillyTavern docs: [World Info](https://docs.sillytavern.app/usage/core-concepts/worldinfo/) ·
  [Author's Note](https://docs.sillytavern.app/usage/core-concepts/authors-note/) ·
  [Summarize](https://docs.sillytavern.app/extensions/summarize/) ·
  [Chat Vectorization](https://docs.sillytavern.app/extensions/chat-vectorization/)
- Tavo docs: [Lore Book](https://docs.tavoai.dev/en/guides/lore-book/) ·
  [Long Memory](https://docs.tavoai.dev/en/guides/long-memory/)

## Repository structure

```text
SKILL.md                  Execution manual for Muse (Chinese)
references/               Entry / trigger index / summary / variables / recall templates
examples/                 Desensitized example, one per layer
README.md / README.en.md / README.ja.md
CHANGELOG.md
LICENSE (MIT)
```

## License

MIT
