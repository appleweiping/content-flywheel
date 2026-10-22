# content-flywheel

A small command-line tool for creators who want to know whether their gut feel for a post is any good: write down a prediction before publishing, add the real numbers three days later, and `flywheel report` measures how well calibrated you are.

```text
$ flywheel init posts.csv
Created posts.csv. Next: flywheel predict posts.csv <post-id> --views N --low N --high N
$ flywheel predict posts.csv ep12 --views 20000 --low 8000 --high 50000 --score 6.4 --p-hit 0.6
Logged prediction for ep12. Add the real numbers later with `flywheel actual`.
$ flywheel actual posts.csv ep12 --views 31000
ep12: predicted 20000, got 31000 views (under-predicted, log10 error +0.19)
```

After a few dozen posts the report looks like this (on the synthetic example log in this repo, see below):

```text
$ flywheel report examples/synthetic_posts.csv --png docs/calibration.png
synthetic_posts.csv: 30 posts, 30 with real views, 0 waiting for numbers

Ranking (1 = perfect order, 0 = no better than random)
  your predicted views vs actual     Spearman +0.68
  rubric score vs actual views       Spearman +0.58

Size of the miss (log10 of views; 0.30 means off by 2x)
  typical miss   0.26  (x1.8)
  bias           -0.17  (you over-predict by x1.5 on average)
  80% band       14 of 30 posts inside (47%; a calibrated band holds about 80%)
  hit bets       Brier 0.167 over 29 posts (0 is perfect, always saying 50% scores 0.250)

Over time
  posts     typical miss   bias    in band
    1-6     0.40 (x2.5)     -0.30   1/6
    7-12    0.29 (x1.9)     -0.29   2/6
   13-18    0.21 (x1.6)     +0.06   3/6
   19-24    0.15 (x1.4)     -0.12   5/6
   25-30    0.25 (x1.8)     -0.22   3/6

The last post was over-predicted; not a pattern yet (3 in a row is).
Chart saved to docs/calibration.png
```

![Predicted vs actual views and the miss per post, synthetic example](docs/calibration.png)

## Install

```bash
pip install "content-flywheel[plot] @ git+https://github.com/appleweiping/content-flywheel"
```

Python 3.10+. The core has no dependencies; the `[plot]` extra adds Matplotlib for `--png`.

## The loop

1. **Before publishing**, `flywheel predict` records your best guess for views at three days, a range you are 80% sure about, your rubric score, and the probability that the post beats the median of your earlier posts. The log refuses to change a prediction once it is written, so hindsight cannot creep in.
2. **Three days later**, `flywheel actual` adds the real views (and likes, if you track them).
3. **Any time**, `flywheel report` tells you:
   - whether your predictions and your rubric put posts in the right order (Spearman rank correlation),
   - how far off you typically are, and in which direction (in log10 units, because views are spread over orders of magnitude and being off by 2x matters the same at 1,000 and at 100,000),
   - whether your 80% ranges really contain about 80% of outcomes,
   - how good your "will it beat my median?" probabilities are (Brier score),
   - how all of that changes over time, and whether your last misses all point the same way.
4. **When you want to change the rubric**, re-score your past posts with the new version into a new column and run `flywheel gate`. It compares both rubrics against what actually happened and only says "adopt" if the new one wins in at least 80% of bootstrap resamples, so one lucky post cannot carry a change:

```text
$ flywheel gate examples/synthetic_posts.csv --new score_v2
30 posts with both scores and real views
  score        Spearman +0.58   pairs in the right order 72%
  score_v2     Spearman +0.83   pairs in the right order 82%
  score_v2 ranks better in 97% of 2000 bootstrap resamples of these posts
Adopt score_v2: it orders your past posts better, and not just by luck of a few posts.
```

The log is a plain CSV (`post_id, platform, title, predicted_at, score, pred_views, views_low, views_high, p_hit, pred_likes, actual_at, actual_views, actual_likes, notes`), so you can also fill it in a spreadsheet. Extra columns such as `score_v2` are kept.

## The example data is synthetic

`examples/synthetic_posts.csv` is made up by `examples/make_synthetic.py`: a simulated creator who posts weekly for 30 weeks, starts out over-optimistic with ranges that are too narrow, and is built to slowly get better (with only 30 posts the noise hides part of that, as it would with real data). `score_v2` is the same posts re-scored by a deliberately better rubric. None of it is real channel data; it exists so you can see the report and the gate work before you have 30 posts of your own.

## With a coding agent

`SKILL.md` and `skill/` turn the same loop into instructions for Claude Code, Codex or similar agents: the agent scores a draft against your rubric (`skill/rubric.md`), asks for your prediction and logs it with `flywheel predict`, runs the retro at T+3, and proposes rubric changes only through `flywheel gate`. Copy `SKILL.md` and `skill/` into your project, or:

```bash
npx skills add https://github.com/appleweiping/content-flywheel
```

`examples/three-body-bilibili.md` shows how the generic rubric can be specialised for one channel.

## Why not just look at the analytics dashboard?

Dashboards show what happened. They cannot tell you whether you *knew* it would happen, and that is the skill that decides what you make next. Writing the prediction down first is the only way to measure it. A spreadsheet works too; this tool just does the bookkeeping (locked predictions, log-scale errors, band coverage, the rubric comparison) so you do not have to rebuild it.

## Limits

- Three-day numbers only tell you about the first wave. If your posts grow for weeks, log later numbers instead and keep the delay consistent.
- With fewer than about 10 posts every number in the report is rough, and the report says so.
- The tool measures your calibration, not the quality of your posts; a well-calibrated creator can still make posts nobody watches.

## Credits

The score / blind-predict / retro / evolve loop comes from [XBuilderLAB/cheat-on-content](https://github.com/XBuilderLAB/cheat-on-content), which is the fuller version of the agent workflow. The idea of accepting a change only if it beats past results is borrowed from the validation gate in [microsoft/SkillOpt](https://github.com/microsoft/SkillOpt). What this repository adds is the command-line tool that does the measuring.

## Development

```bash
pip install -e ".[test]"
python -m pytest
python examples/make_synthetic.py   # regenerates the example log (CI checks it is unchanged)
```

## License

MIT, see [LICENSE](LICENSE).
