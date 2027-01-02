# Disentangling Code Changes and Behavioral Rationales in LLM-Based Regression Test Generation

## Scope

P1 uses one change per public Python project, 19 projects, three runs, seven arms and two models. These are exploratory measurements of differential discrimination. Each contrast uses the same change and run within a model. A hit does not certify that the updated program implements the intended requirements. P0 and P1 use different arm definitions. See the [evidence map](docs/TRACEABILITY.md) and the [result tables](evidence/tables.md). Consult docs/protocol.md for P1 and the operational notes below.

## Verify the reported numbers without keys or model calls

Run from this directory on Python 3.12.16 with the pinned packages in design/requirements.txt, including SciPy 1.17.0. Use a fresh virtual environment. No project source is needed to recompute statistics from the suite labels.

```sh
python -B replay_evidence.py
python -B replay_labels.py
python -B replay_rq3.py
```

The first command checks the P0 counts, paired case outcomes, stage usage, witness summary and the two-call subset. The last one checks RQ3 counts from the annotation register. Only the middle command needs the scientific packages. Run with assertions enabled. The middle command reuses the frozen analysis modules, compares the summary, all 12 contrasts and their project subsets, the primary test, stratification, McNemar tests and sensitivity tables against evidence/. It creates temporary files only. The line about zero requests and pending claims in this statistical check refers to intentionally empty temporary inputs. Full pytest replay requires the private response archive. There are no prompts containing complete project modules or generated tests in the public package.

## Evidence guide

- arms.csv gives all four suite outcomes and test-smell flags. Hit includes hits in BROKEN suites. The denominator is always the scheduled number of slots.
- primary.json is the Gemini D minus G cluster t analysis. effects.csv also contains supplementary bootstrap bounds. The GPT-OSS result is descriptive. mcnemar.csv uses Holm correction within each model. paired.csv reports the paired counts behind those tests.
- tokens.csv gives actual attempts, input guards and known usage. Reference USD uses the frozen rates, without discounts. Missing usage remains unknown. timing.csv reports successful attempts only. Runner boundaries use recorded console checkpoints. The one long S3 interval is retained.
- events.csv lists retries, failed generations and the long interval. replay_audit.json records checksums of private replay outputs. Labels and aggregate tables omit response text and precise session times.
- RQ3 uses a targeted author review after AI screening. See [the post hoc amendment](docs/RQ3.md) and [results](evidence/tables.md). Run `python -B replay_rq3.py` to verify counts from the released register. The original protocol remains frozen. The H16 supplement records one additional author decision for GPT-OSS after the original 115 checks.

## Frozen source restoration and authorized offline replay

The release is P1-20261231-v1. Keep files byte-for-byte unchanged. To avoid redistributing third-party source fragments, design/templates.json is reconstructed locally from pinned upstream source and template_digests.json. This recreates the exact hash in freeze.json without rewriting the freeze. Sources and licenses remain in ignored local/pairs. Verify the upstream licenses before use. The original split snapshot and verification notes describe earlier preparation stages.

```sh
python -B rebuild_inputs.py --fetch
python -B p1.py check
```

Omit --fetch if the source cache is already present. Source acquisition is the only step above that requires network access. For authorized full replay, read docs/REPLAY.md first. Use a fresh offline, disposable Linux environment with no secrets. Mount the final archive read-only outside the repository. Never run generated tests on the machine holding API keys. Use the original offline/score.py twice and compare all files. Then regenerate the additional summaries in a fresh directory.

```sh
python -B summarize.py /out/results /out/new_summary
```

The tools/probes.py illustration assumes a clean, read-only release mounted at /release in the isolated environment. It runs three external inputs only. The provided Dockerfile remains a reference. The reported replays used isolated Linux namespaces.

## Collection and deviations

The original within-provider order and frozen prompts were retained. S3 adjusted local pacing after 70 slots. S4 established connections before sending and separated network waits from the request timer after 381 slots. Time groups are inferred from the first 110 and 600 ledger records. Quota pauses, network disruptions and changes of access credentials occurred. No account identifiers or keys are distributed. Treat timing as descriptive. Successful GPT-OSS records show 51 distinct system fingerprints under one model ID. No model substitution is inferred from those identifiers. The team inspected a complete Gemini stratum during GPT-OSS collection. The final replay used all scheduled positions, including missing generations. A local freeze does not imply public preregistration.

The original launchers are included for provenance. Do not start a new generation run to reproduce the existing statistics.
