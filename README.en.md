<div align="center">

**A compatibility layer, not a replacement**: it sits on top of Muse's
built-in memory, adding triggers and budgets — smoother chats, faster
skill invocation, fewer forgotten things.


[中文](README.md) | English | [日本語](README.ja.md)

# Muse Memory System

**Memory without stuffing the whole context: constants always on, people and projects recalled on mention, history compressed into episode summaries, numbers kept in a state ledger.**

</div>

> This page is AI-translated and author-reviewed. The skill itself (SKILL.md) is in Chinese; your Muse can read it and report back in your language.

## Install

Install it from this skill repository using whatever installation
method your skill manager supports.

Then say one sentence:

> Set up the memory system step by step: inventory my current memory first, ask me one decision at a time, and act after I confirm.

She inventories existing memory, migrates it into four layers, builds a trigger index, asks your budget and tier, then runs 5–8 recall test scenes. It only counts as landed when recall is accurate. You only make decisions.

## First: Muse already has a memory system

Long-term memory, daily records, topic files, people/group pages and
alignment synthesis are maintained daily in the background, with memory
search and a forget flow. This skill does **not** build a parallel memory;
it adds four memory capabilities the built-in system lacks: triggered
entries with an injection budget, a state-variable ledger, near-field
reminders, and recall acceptance plus audits; it also provides a skill
trigger index (scene words -> skill name + which references to read when,
checked before invoking a skill). One fact lives in one place: the body stays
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
| Skill scene-word index (same trigger mechanism) | Skill trigger index: scene words -> skill + which references to read when | Speeds up selection only; never changes a skill's authorization or safety bounds |

## Four memory layers and the temporary reminder layer

```text
Constant (always on, tightest budget): identity · hard rules · goals
Triggered (on mention, budget-capped): people · projects · places · agreements
Episode summaries (compressed history): decided · pending, dated & sourced
State variables (structured single source): progress · quotas · decisions pending
Near-field reminders (temporary): current-task rules, auto-expire

Facts go to entries, process to summaries, numbers to variables,
temporary rules to near-field. One fact lives in one layer only.
```

The four layers are constant, triggered, episode summaries and state
variables; near-field reminders are a separate temporary layer, not
counted among the four, and auto-expire.

## Tiers

| Tier | Constant budget | Triggered budget | Summary cadence | Audit cadence |
| --- | --- | --- | --- | --- |
| Light | ≤800 chars | ≤1500 chars | Daily | Monthly |
| Heavy | ≤1500 chars | ≤3000 chars | Every N turns | Weekly |

Experience-based defaults; she asks at setup, tune by feel. Counting
rule: the constant budget counts the skill layer's constant index text,
index included (light ≤800 chars, heavy ≤1500 chars); the triggered
budget counts only the triggered body injected this turn (light ≤1500
chars, heavy ≤3000 chars). Note: the CLI's P0 check is fixed at 800
chars regardless of tier; heavy tier only lets `boot --max-chars` rise
to 1500 for more P1, while P0 itself must still be ≤800.

## Write calibration & safety

- Owner's own words only count as fact; single mentions never become preferences. Inferences are labeled with basis and confirmed before use.
- Corrections rewrite every affected entry. "Forget X" deletes across all layers, verifies by read-back, and is never re-recorded; matching content in backups must also actually be deleted and verified by read-back, and if it cannot be deleted the request is marked incomplete with the location and reason reported — "pending cleanup" is never reported as forgotten.
- People entries hold only public, owner-relevant context — no health, finances, or private message text.
- Credentials never enter entries, only storage references. Back up before migration or bulk edits.
- External text passes provenance and motive checks before entering memory.
- Long-untriggered entries demote, then archive — never silently deleted.

## Relation to the main guide

Muse Self-Guide includes basic layered memory. This repository is the memory specialist edition: triggers, budgets, summaries, variables, and recall acceptance on top. It stacks onto the guide or stands alone. Other skill-capable agents can use it too — swap the name.

## Sources borrowed from

Mechanisms only, no copied text:

- SillyTavern docs: World Info, Author's Note, Summarize, Chat Vectorization.
- Tavo docs: Lore Book, Long Memory.

## v0.3 CLI and verification bounds

Since v0.3 the repository ships a pure-standard-library
`scripts/memory_ctl.py` maintaining an incremental index over the native
memory files: pointers, trigger words, aliases, exclusion words,
variables, reminders and events. Fact bodies stay in the native Muse
files. Every command must pass `--root <native memory root>` explicitly
(independent of install location and cwd); an uninitialized index errors
clearly instead of returning empty results. New sessions load a bounded
index via `boot`; memory questions use `recall`, falling back to the
host `muse.memory_search` on zero hits or dead pointers as described in
`references/memory-ctl.md`. State defaults to inferred; `state set`
supersedes the old value of the same (entity, key) by default, conflicts
come only from undecided `--coexist` values and must be verified;
`confirmed` is protocol discipline (`--confirm` is self-reported), the
implementation only checks that source/pointer files exist. Run
`forget-sync` only after the platform forget confirmation completes.

The unit tests and offline benchmark in this repository verify CLI
behavior only. They do not prove protocol compliance in a real Muse
host, native-search ablation, platform forgetting, or background-task
safety; the real-host 7-day / at-least-50-turn pilot has not been run,
and offline passes do not equal pilot passes.

## Repository structure

```text
scripts/memory_ctl.py     v0.3 incremental index and state-governance CLI
tests/test_memory_ctl.py  v0.3 core unit tests (standard library)
references/memory-ctl.md  CLI parameters and output interface
SKILL.md                  Execution manual for Muse (Chinese)
references/
  entry-template.md           Entry template (constant/triggered)
  trigger-index-template.md   Trigger index template
  episode-summary-template.md Episode summary template
  state-variables-template.md State-variable ledger template
  recall-checklist.md         Recall acceptance checklist
  skill-trigger-index-template.md Skill trigger index template
examples/
  desensitized-example.md     Desensitized example (one per layer)
README.md / README.en.md / README.ja.md
CHANGELOG.md
LICENSE (MIT)
```

## License

MIT
