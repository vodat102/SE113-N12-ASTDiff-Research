# Paper to evidence map

Use paths relative to experiments/p1. The design, input hashes, generation order, scoring modules and original protocol retain the local freeze. This release adds audit data and post-collection analyses. These additions have a separate package checksum.

| Manuscript | Material | What to check |
|---|---|---|
| I–III, Tables I–II | engine/p1_arms.py, engine/delta_ast.py, design/exploratory.csv | A–F cross X, X+T, X+S with direct or predict-first generation. G adds a second call only for X. Table I illustrates source behavior. |
| IV, Tables III–V | docs/protocol.md, design/plan.jsonl, offline/src, evidence/events.csv | 19 changes × 3 runs × 7 arms × 2 models. Slot labels include failed generations. docs/DEVIATIONS.csv is the original blank form. Read the README and events file for actual deviations. |
| V.A–B, Table VI | evidence/p0_labels.csv and the P0 snapshot linked below | P0 arm letters differ from P1. The two studies use different benchmarks. |
| V.C–D, Figure 1 | evidence/witness_summary.csv, evidence/prompt_sizes.csv, design/power.csv | The 38 witness outcomes are eligibility checks. The 209 templates use placeholders where required. Compute C direct minus B direct in UTF-8 bytes. Run python -B tools/power.py and compare local/power.csv with design/power.csv. |
| V.E–G, Tables VII–VIII | evidence/paired_cases.csv, case_counts.csv, suite_labels.csv, effects.csv, primary.json, mcnemar.csv | Table VIII reports supplementary cluster bootstrap intervals. Use the project t interval in primary.json for inference on the prespecified Gemini contrast. |
| V.G, Table IX | evidence/stage_usage.csv, tokens.csv, two_call_subset.json | Input and output are provider-reported token counts. Blank usage is unknown. Output includes reported reasoning. Use within-model comparisons. |
| V.H, Table X | docs/RQ3.md, evidence/rq3_register.csv, rq3_summary.json | Count linked conflicting predictions once per slot, input, property and predicted value. Read the H16 amendment, source-only and reached-only analyses. |
| Appendix, Tables XI–XII | design/exploratory.csv, evidence/project_counts.csv, ../../tools/java-extractor | Rows use pool IDs and pinned revisions. The Java localization exercise is separate from the Python generation study. |

## From observed cases to suite outcomes

The rows in evidence/paired_cases.csv preserve the recorded Before and After statuses in the original within-slot order. Case indices replace test node names. The upstream match used a unique slot and pytest node ID. The public data allow recomputing strict hits and outcomes after the join. They cannot verify the original identities of the two tests. The stored case counts are 1,185 matched out of 1,185 After cases for Gemini and 1,192 matched out of 1,207 for GPT-OSS. No unmatched case is imputed. Slots without a usable match retain OTHER and unavailable hit status. The matched cases do not supply independent sample sizes for the statistical tests.

## Stage ledger and resource check

Each row in stage_usage.csv is an event keyed by slot, stage and attempt. Of 1,254 planned logical stages, four follow-ups were skipped. Five events were stopped locally. Four additional attempts offset the four skipped stages in the event count. There were 629 Gemini and 620 Groq API attempts. Usage is available for 625 and 616 respectively. No amount is imputed for a missing report. Output includes provider-reported reasoning where available. Local waits, credential changes and provider-side variation prevent time-based conclusions.

The D–G sensitivity check is post hoc. It selects blocks with completed generation and one recorded API attempt at each stage on each side with full usage. It does not require a passing test suite. The main paired comparison retains every slot. See evidence/tables.md for the two denominators. The study did not include a self-review arm for each diff representation.

## Provenance and limits

- The [P0 source](https://github.com/vodat102/SE113-N12-ASTDiff-Research/tree/83e6ed0a1e00117d1a6af7c8d1219faa4a6f624c) records the earlier study. The earlier audit replayed 135 pilot and 315 P0 suites and matched the reported outcomes. Timing and rendered charts were excluded from numerical equivalence. The P0 label subset here drops paths and has 315 rows. Its source CSV in the team cross-check archive had SHA-256 17209afa0fb0c56993ea6ff502a199f7f24d8bfee143b880f1895271cb357227.
- Two earlier offline P1 scoring runs agreed on the 11 output digests in evidence/replay_audit.json. Those digests refer to original private outputs. The release exposes data projections, not the full responses or generated tests. See docs/REPLAY.md for restricted replay. There is no public end-to-end execution claim.
- Another team member checked the arithmetic in Tables VII–VIII and Section V.G on Ubuntu 22.04, Python 3.10.12. This check excluded request usage, individual case matching, annotation and pytest execution. The consolidation separately checked the seven input digests in that report, the saved 11 scoring-output digests, the original per-test join keys, ledger and first-stage prompt lengths and hashes.
- RQ3 changed after data collection. AI-assisted screening and a targeted single-author review replaced exhaustive manual coding. Recomputing the register checks arithmetic and inclusion rules. It cannot reproduce the human judgments or establish independent agreement.
- The original source modules, private records and credentials are absent. Rebuilding input templates requires a local cache or access to the pinned upstream files. The three replay commands in the README work on saved evidence without calls to either model.
