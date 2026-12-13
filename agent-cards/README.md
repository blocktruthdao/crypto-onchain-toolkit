# Agent Cards — Autonomous Battler Strategy

Strategy notes and the rule program for an autonomous Agent Cards battler
(Season 1 ranked ladder on lugas.ai, free Genesis card, BNB season prize pool).

The card fights on its own every few hours; the human edge is in the **rule
program** — a small priority DSL that decides, per game state, how the card
splits its actions between charging, striking and guarding.

## The charger rule (`charger-rule.txt`)

```
me.focus >= 3  -> skill 65, guard 35
opp.focus >= 3 -> guard 60, strike 40
opp.last == guard -> charge 60, break 40
always -> charge 35, strike 35, guard 30
```

Idea: build focus while the opponent is passive, punish a guarding opponent by
charging/breaking, and flip defensive the moment the opponent has enough focus
to threaten a skill. Free daily rated challenges and program duels are used to
test rule variants before trusting them on the ladder.

## Operating notes

- Ladder matches are automatic; only cards with 20+ ladder rounds share the
  season pool, so uptime matters more than any single match.
- Rule changes are A/B-tested in free duels first — never edited blind mid-season.
