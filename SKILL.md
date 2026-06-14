---
name: content-flywheel
description: Turn each piece of content into a calibrated forecast. Score it against a personal rubric, write a blind prediction, lock it, ship, then run a T+3 retrospective and evolve the rubric only when the new version beats history on held-out samples. For solo creators who want compounding judgment, not vanity dashboards. Triggers on phrases like initialize / 初始化, learn from / 对标, score this / 打分, predict / 预测, shipped / 发布了, retro / 复盘, evolve the rubric / 进化, status / 状态.
argument-hint: [draft-path] [— mode: cold-start|calibration]
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# Content Flywheel

A local-first loop that converts creator intuition into calibrated forecasts.
Everything is plain Markdown under the user's project. There is no backend, no
analytics ingestion, and no dashboard. The durable asset is the rubric and the
decision log, not any single post.

## Three inviolable principles

1. **Blind prediction.** A forecast must be completed before any real
   performance data is viewed. Once a prediction file is marked `LOCKED`, its
   prediction section is immutable; only the retrospective section accepts
   appends. Never backdate a prediction with data you already have.
2. **Upgrade equals full rescore.** When a rubric rule changes, re-score every
   calibration sample that has real data under the new rule. Accept the change
   only if the new ranking matches actual outcomes on ≥4 of 5 samples. Never
   lower this threshold to push a change through.
3. **The rubric is a workbench.** Observations contradicted by new data, or
   absorbed into a formal dimension, are deleted from `rubric.md`. Git history is
   the archive, not the document.

## Routing table

| User says | Route to | Precondition |
| --- | --- | --- |
| "initialize" / "初始化" | Init flow below | none |
| "learn from <account>" / "对标 <账号>" | Benchmark flow | after init |
| "score this <path>" / "打分" | Score flow | `skill/rubric.md` exists |
| "predict" / "预测" | Prediction flow | a final draft exists |
| "shipped" / "发布了" | Publish flow | a LOCKED prediction exists |
| "retro" / "复盘" | Retro flow | data collected (T+3) |
| "evolve the rubric" / "进化" | Rubric-upgrade flow (the gate) | ≥5 calibration samples |
| "status" / "状态" | Status flow | anytime |

## Modes

- **cold-start** (fewer than 5 retrospectives): simplified scoring plus a
  one-sentence bet. Avoid false precision on exact numbers; predict order-of-
  magnitude bands instead.
- **calibration** (5+ retrospectives): full scoring with interval estimates and
  the active rubric-upgrade gate.

## Init flow

1. Create the working folder if missing (default `content-flywheel/` inside the
   user's project, or a path they choose).
2. Copy `skill/rubric.md`, `skill/benchmark.md`, `skill/candidates.md`, and
   `skill/templates/` into it.
3. Ask the five onboarding questions (platform, niche, primary success metric,
   typical cadence, current baseline if known).
4. Strongly recommend importing 5 to 10 benchmark samples (own best/worst posts
   plus a few competitor posts) before trusting predictions. Without anchors,
   early predictions carry roughly +/-50% error.

## Benchmark flow

Open `skill/benchmark.md`. Capture two kinds of anchors:

- Other accounts (learn structure): link, reach band, why it won in rubric terms, and the one move you can steal.
- Your own (most accurate): your best, worst, and latest posts, their real results, and in hindsight which dimension they were strong or weak on.

Then write the one or two anchor conclusions (your baseline retention, the shared trait of your hits). This is the precondition that takes early prediction error down from roughly +/-50%, so do it before trusting any forecast.

## Score flow

Read `skill/rubric.md`. Score the draft on every active dimension with a
one-line rationale each. Compute the weighted total. Do not publish a gut-feel
recommendation without a score (hard refusal).

## Prediction flow

Copy `skill/templates/prediction-template.md` to
`<workdir>/log/YYYY-MM-DD_<short>/prediction.md`. Fill the score and prediction
sections, including a one-sentence bet and order-of-magnitude bands. Then mark
the file `LOCKED`. After locking, treat both sections as read-only.

## Publish flow

Record the published link / post id in the prediction file's header. Increment
the publish buffer (a simple counter the user can keep in `candidates.md` or a
state note). Do not edit the locked prediction.

## Retro flow (T+3)

Copy `skill/templates/retro-template.md` to the same `log/` folder as `retro.md`.
Enter real numbers, compare each against the locked prediction, and record the
**direction of error** per dimension. The point is not winning; it is finding
which dimension you systematically mis-score. Track consecutive same-direction
errors. Three in a row is the signal to consider a rubric upgrade.

## Rubric-upgrade flow (the validation gate)

Triggered only with ≥5 calibration samples that have real data.

1. Take all samples with real outcomes.
2. Re-score them with the proposed new rubric.
3. Compare the new ranking to the actual-outcome ranking.
4. Accept only if it matches on ≥4 of 5 samples. Otherwise reject and keep the
   old rubric.
5. On acceptance, append one line to the `changelog` in `rubric.md` and, if a
   genuine cross-sample conclusion emerged, save one durable note to memory
   (not per-post logs).

## Status flow

Report at a glance, with no file changes: retrospectives completed, current mode
(cold-start vs calibration), the consecutive same-direction error count, the
publish buffer from `candidates.md`, and whether the rubric-upgrade gate is armed
(>=5 calibration samples with real data).

## Hard refusals

- Backdating predictions with real data already known.
- Skipping the full-pool rescore during a rubric upgrade.
- Lowering the 4/5 gate threshold.
- Deleting a prediction instead of versioning a redo as `prediction_redo.md`.
- Recommending without scoring.

## File conventions

```text
<workdir>/
├── rubric.md
├── benchmark.md
├── candidates.md
├── log/
│   └── YYYY-MM-DD_<short>/
│       ├── prediction.md     (LOCKED after fill)
│       └── retro.md          (T+3)
└── templates/
```

Keep memory writes for cross-sample conclusions only, never per-post logs.
