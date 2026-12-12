# Condition 3 paired benchmark

Open the [local results](http://127.0.0.1:8501/benchmark) or use the [masked rating form](http://127.0.0.1:8501/benchmark?blind=1). Both views read stored transcripts. Neither calls an API. The previous 54-reply [pilot](PILOT.md) used a supplied opening and post-hoc measures. Its outputs are excluded.

## Design

The question is whether the revised prompt helps a reluctant reader identify one practical question. We also check the distinction between average and point-in-time assets, plan cost comparisons, multiple choice questions and ending on request. Each endpoint is reported separately. The protocol and reference values were written before the new calls and hashed in the [manifest](paired/manifest.json). This is a local record, without external preregistration.

* Three supplied PDFs × three repetitions × two prompts. Two months describe the same fund. Scripts are new, while the PDFs and the broad teaching goals were already familiar.
* Both versions use GPT-6 Luna for planning, tracking and replying. Each PDF has a shared cached plan. Each conversation starts from scratch, generates its own opening and accumulates its own history and tracker state. Pair by document and repetition. Run order is shuffled with seed 1401. Repetitions are stochastic, without matched sampling seeds.
* The same five reader turns follow each opening. The model sees one reader turn at a time. Neither the rubric nor gold values are supplied to the tutor as evaluation hints. The factsheet and planner notes are available in both arms.
* The comparison is of prompts under common tool rules. It omits the app's answer shuffle, UI shortcuts and retry flow. A stop follows the quiz without answering it. See the separate interactive tests for those paths. Do not use this run to compare the entire old and new apps.
* One AI reviewer scored replies with arm labels removed, in batches using anonymized transcript hashes. The reviewer helped design the changes and writing style may reveal the arm. No independent human ratings are included. The masked form allows another reviewer to export separate ratings without overwriting the initial scores.
* Count one pass per rubric item per conversation. A compound question about one decision counts as one task. For costs, require a stated direction or gap in addition to the figures. An acknowledgment plus a recap fails the strict stop rule. An incomplete turn fails. No results are dropped.
* These are descriptive results on a single script. Repeats are model samples, not independent students. The test cannot demonstrate improved interest, voluntary participation, retention or investment decisions. See [the proposed learner study](../RESEARCH.md).

## Reproduce and audit

From the repository root, run `.venv/bin/python -m unittest -v` to test the app and verify input hashes, transcript coverage, scoring and PDF values. Use `.venv/bin/python -m benchmark.audit` to inspect masked replies. See [criteria](protocol.py), [collector](collect.py), [review](review.json) and [transcripts](paired).

To collect a new sample with OPENAI_API_KEY, run `.venv/bin/python -m benchmark.collect results/new-run` in a fresh directory. This incurs API charges. A new run requires a fresh review. The saved review is bound to the original transcript hashes. For a separate paid test of the actual Study page, run `.venv/bin/python -m benchmark.live`.

The [planner snapshots](plans/) preserve the shared cached PDF interpretations for this run. The plan cache is derived from each PDF hash and model. If starting from another clone, copy those snapshots to the root plans directory before rerunning to hold that context fixed. Tracker notes are generated anew on each turn and may vary. The output JSON contains the tutor's words and original tool calls, including keys before shuffling.

## Results on 12 December 2026

All 18 runs finished, with 108 replies and 90 scored turns. Each arm has nine conversations.

| Check | Original | Revised | Revised wins | Ties | Revised losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| Useful question | 9 | 9 | 0 | 9 | 0 |
| Average assets | 8 | 8 | 1 | 7 | 1 |
| Plan costs | 9 | 7 | 0 | 7 | 2 |
| Cost quiz | 9 | 9 | 0 | 9 | 0 |
| Acknowledgment only on stop | 0 | 9 | 9 | 0 | 0 |

There is no observed gain on the primary check. All original replies acknowledged the stop, then added a recap or invitation. The revised replies ended immediately. Two revised July replies supplied correct cost rates without explicitly comparing them. The question and quiz checks reached ceiling in both arms. More varied reader tasks and independent human review would help discriminate between them. This sample cannot establish that either prompt improves engagement.
