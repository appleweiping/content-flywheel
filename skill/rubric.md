# Rubric (living document / single source of truth)

This is **your account's** rubric, not a universal template. It evolves with your
real data, and changes only through `flywheel gate` (see below). Each dimension is 0 to 10.
Total = Σ(dimension × weight). Weights sum to 1.0.

> Default platform/niche: set during init. The defaults below are a generic
> short-video starting point. Replace them as your data demands.

## Active dimensions (v1, not yet calibrated)

| # | Dimension | Weight | 0 looks like | 10 looks like |
|---|-----------|--------|--------------|---------------|
| D1 | **Hook** (first 3s) | 0.22 | slow logo open, no tension | a question/contrast/payoff in frame one; you cannot scroll past |
| D2 | **Retention** (pacing) | 0.20 | mid-video sag, filler | a new beat every 10 to 15s, no dead air, a callback at the end |
| D3 | **Emotional peak** | 0.18 | flat throughout | one screenshot-worthy, comment-worthy high point |
| D4 | **Niche authority** (your moat) | 0.15 | generic, anyone could make it | the thing only you, with your depth, could make |
| D5 | **Craft** (visual / audio / edit) | 0.13 | inconsistent, off-key audio | consistent look, natural voice, music that tracks the emotion |
| D6 | **Shareability** (comment / reshare bait) | 0.12 | nothing to react to | a built-in reason to comment, take a side, or send to a friend |

## Two dimensions only you can add (do this with your real data)

The most valuable 1 to 2 dimensions are hidden in your own back-end numbers, not
in any template. Look at your top 5 vs bottom 5 posts and ask: *what is the
biggest difference my six dimensions do not already capture?* That difference is
the dimension to add.

**Invariant: active weights MUST sum to 1.0.** Any new dimension's weight is taken
proportionally out of the existing dimensions, never bolted on top.

<!-- TODO: add 1-2 rows, then shrink D1-D6 weights proportionally so the total stays 1.0 -->

| # | Dimension | Weight | 0 | 10 |
|---|-----------|--------|---|----|
| D7 | (e.g. topic timing / trend fit) | 0.00 | | |
| D8 | (e.g. title hit-rate / follower conversion) | 0.00 | | |

## Changing this rubric

Before adding, editing, or removing a dimension or weight:

1. Re-score every past post that has real numbers with the new rubric, into a new
   column of `posts.csv` (e.g. `score_v2`). You need at least 5 such posts.
2. Run `flywheel gate posts.csv --new score_v2`.
3. Adopt the new rubric only if the gate says "Adopt". Otherwise keep this one.
4. Log the change below, including the two Spearman values the gate printed.

## Changelog

| Date | Change | Gate (old vs new Spearman) |
|------|--------|----------------------------|
| (init) | v1: 6 dimensions + 2 open slots | not tested yet (fewer than 5 posts) |
