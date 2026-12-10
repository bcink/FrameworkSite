---
title: "Agent cost by model, weeks three and four"
shelf: "6 Numbers"
row: "Agent cost by model, by day"
source: "agent_tokens_w3_out (output of the review's token script, week three); agent_tokens_w4_out (output of the review's token script, week four)"
source_set: "review session script output"
method: "Scripted scrubbing pass. The script's printed output taken directly as it was."
---
## Week three, one block per lead session transcript

```text
## [ID]
138 agent transcripts; total $775 over 2 UTC days = $387 a day
  claude-sonnet-5-5: n=101 median $2.67 p75 $3.85 max $10 total $304 (39%)
  claude-opus-5-5: n=23 median $11.90 p75 $16.81 max $34 total $284 (37%)
  claude-fable-5-2: n=14 median $8.47 p75 $17.01 max $32 total $186 (24%)
## [ID]
227 agent transcripts; total $2728 over 5 UTC days = $546 a day
  claude-opus-5-5: n=46 median $29.99 p75 $44.30 max $204 total $1587 (58%)
  claude-sonnet-5-5: n=156 median $3.55 p75 $6.72 max $22 total $805 (30%)
  claude-fable-5-2: n=25 median $12.94 p75 $16.70 max $33 total $336 (12%)
## [ID]
167 agent transcripts; total $773 over 2 UTC days = $386 a day
  claude-fable-5-2: n=23 median $15.28 p75 $19.45 max $25 total $350 (45%)
  claude-sonnet-5-5: n=128 median $2.00 p75 $3.34 max $8 total $312 (40%)
  claude-opus-5-5: n=16 median $6.46 p75 $9.44 max $13 total $111 (14%)
```


## Week four

```text
608 agent transcripts; total $2847 over 8 UTC days = $356 a day
  claude-sonnet-5-5: n=485 median $2.60 p75 $3.79 max $15 total $1438 (51%)
  claude-fable-5-2: n=71 median $8.45 p75 $17.11 max $56 total $884 (31%)
  claude-opus-5-5: n=52 median $7.28 p75 $15.52 max $32 total $525 (18%)
```
