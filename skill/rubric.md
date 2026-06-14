# Rubric (living document / single source of truth)

This is **your account's** rubric, not a universal template. It evolves with your
real data through the validation gate (see law 2). Each dimension is 0 to 10.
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

## The validation gate (rule for changing this rubric)

Before adding, editing, or removing any dimension or weight, run this. Otherwise
reject the change.

1. Take every historical sample that has real outcome data (need ≥5).
2. Re-score them with the **new** rubric to produce a predicted ranking.
3. Compare to the actual-outcome ranking (e.g. by retention or save rate).
4. New rubric agrees with reality on ≥4 of 5 samples → accept and ship.
   Otherwise → reject, keep the old rubric.
5. On accept, log one line below and save one durable cross-sample note to memory.

## Changelog

| Date | Change | Gate result (x/5) | By |
|------|--------|-------------------|----|
| (init) | v1 (6 dims + 2 open slots) | not calibrated (samples < 5) | content-flywheel |
