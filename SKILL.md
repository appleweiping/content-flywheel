---
name: content-flywheel
description: Help a creator predict each post before publishing, record the real numbers a few days later, and change their scoring rubric only when the change ranks past posts better. Uses the `flywheel` command-line tool for the log and the numbers. Triggers on "score this", "predict", "shipped", "retro", "evolve the rubric", "status", 打分, 预测, 发布了, 复盘, 进化, 状态.
argument-hint: [draft-path]
allowed-tools: Read, Write, Edit, Grep, Glob, Bash
---

# Content Flywheel

The creator keeps three things in their project folder:

- `posts.csv`: the prediction log, managed with the `flywheel` CLI
  (`pip install git+https://github.com/appleweiping/content-flywheel`).
- `rubric.md`: their scoring rubric (start from `skill/rubric.md`).
- `log/<date>_<short>/`: optional notes per post (`skill/templates/`).

Your job is to keep the loop honest. The CLI does the arithmetic; do not compute
calibration numbers yourself.

## Rules

1. **Predict before data exists.** Record the prediction with `flywheel predict`
   before the post goes live. Never enter a prediction for a post whose numbers
   are already known. The CLI refuses to overwrite a prediction; do not edit
   `posts.csv` by hand to get around that. A genuine second prediction gets a new
   id such as `ep12-redo`.
2. **Change the rubric only through the gate.** Re-score the past posts with the
   proposed rubric into a new column (e.g. `score_v2`) and run
   `flywheel gate posts.csv --new score_v2`. Adopt the change only if the gate says
   so. Never lower the bar to push a change through.
3. **Keep the rubric short.** Delete observations that the data contradicted.
   Git history is the archive.

## What to do when the creator says...

| Says | Do |
| --- | --- |
| "initialize" / 初始化 | `flywheel init posts.csv`; copy `skill/rubric.md` and `skill/templates/` into the project; ask for platform, niche, the metric that matters, posting cadence, and their typical views. |
| "score this <draft>" / 打分 | Read `rubric.md`, score each dimension 0-10 with one line of reasoning, give the weighted total. Do not give a gut-feel verdict without a score. |
| "predict" / 预测 | Ask for (or propose and confirm) a best guess for views at T+3, an 80% range, and the probability the post beats their median. Then run `flywheel predict posts.csv <id> --views N --low N --high N --score S --p-hit P`. Optionally write `log/<date>_<id>/prediction.md` with the one-sentence bet. |
| "shipped" / 发布了 | Note the link in the post's notes file. Remind them to come back in three days. |
| "retro" / 复盘 | `flywheel actual posts.csv <id> --views N [--likes N]`, then `flywheel report posts.csv`. Point out the direction of the miss and which rubric dimension most likely caused it. |
| "evolve the rubric" / 进化 | Needs at least 5 posts with real numbers. Propose the change, re-score every past post under it into a new column, run `flywheel gate`, and only then edit `rubric.md` and its changelog. |
| "status" / 状态 | `flywheel report posts.csv` and summarise: posts scored, typical miss, bias, band coverage, and whether the last 3 misses point the same way. |

## Reading the report

- **Spearman** near 1 means the predictions (or rubric scores) put posts in the
  right order; near 0 means no better than random.
- **Typical miss** is in log10 units: 0.30 means off by about 2x.
- **Bias** below zero means the creator over-predicts.
- **80% band**: a calibrated range contains about 80% of outcomes. Far fewer means
  the ranges are too narrow.
- **Three misses in a row in the same direction** is the cue to propose a rubric
  change, not before.
- With fewer than 10 posts every number is rough; say so.
