# P1 · Comparing change representations and behavioral rationales
Release P1-20261231-v1 · 31 December 2026 · frozen exploratory design · no P1 held-out generation at release.

## Scope and units

One selected change from each of 19 public Python projects, 3 repeated runs, 7 arms, 2 model IDs. One suite per slot. Each model has 399 scheduled suites, 57 per arm, and 627 planned stages. The 798 slots request 2,394 expanded pytest cases. Count actual collected cases separately. The 57 paired observations per contrast per model belong to 19 clusters. Neither runs nor individual tests are independent projects.

The Task 05 v2 snapshot and register retain their original OPEN, live_authorized=false and frozen=no fields as historical provenance. This release fixes its exploratory list via design/plan.jsonl and freeze.json. The 11 reserves stay sealed. No replacements. HMS P01–P15 and P0 are excluded, including the development examples P01/P10/P11 tested on both providers. Task 06 Java validates a separate extractor. It contributes no test outcomes to this study. This freeze is a local version record. It does not constitute public preregistration or approval by an instructor.

The sample favors small reproducible changes with focused witnesses, including 15 bug fixes and four other changes. Inspect design/exploratory.csv for paths, revisions, parent evidence, labels and licenses. Use the kind field for descriptive stratification. Do not generalize to whole applications, requirements revisions, Java or business correctness. Held-out means excluded from this team's model development. Pretraining overlap and recognizable source comments remain possible. Simulated power for a 10 pp effect at share 0.25 is 29.24% at discordance 0.20 and 17.06% at 0.40 (20,000 simulations per setting, design/power.csv). A null result cannot establish equivalence.

## Inputs and contrasts

X is the target entry and complete Before/After modules. T is a unified diff with three context lines. S is a structural slice without the pair header. engine/p1_arms.py specifies the common test and style rules. The versioned structural outputs in design/templates.json avoid platform-dependent rerendering. All 209 templates are checked, with a marker in place of intermediate text. Actual prompts are hashed separately. Metadata, witnesses, labels, execution logs, project IDs and commit messages are never added to prompts. Original comments and license notices can identify an upstream project.

| Arm | Context | Procedure |
|---|---|---|
| A | X | direct |
| B | X + T | direct |
| C | X + S | direct |
| D | X | behavioral claims then guided tests |
| E | X + T | behavioral claims then guided tests |
| F | X + S | behavioral claims then guided tests |
| G | X | independent A-style draft then review and final tests |

At stage two, repeat that arm's context and use its own previous response. Score only the final response. No answer lookup, execution feedback, sharing, regeneration or best-of selection. The intermediate claims are model predictions.

* RQ1 compares C−A, C−B, F−D, F−E and the two interactions (F−D)−(C−A) and (F−E)−(C−B). Text effects are B−A, E−D. D−A, E−B and F−C also vary call count.
* RQ2 uses Gemini D−G as the primary contrast. Compare claims first with draft and review at a common two-stage ceiling for X. Repeat descriptively on GPT-OSS. Real token consumption and latency can differ. Do not transfer P0 arm names to P1.
* RQ3 measures overlap between incorrect predictions and assertions. Copy claims.csv into a coding sheet. Expand one row per claim–assertion link, add unmatched claims, code consistent, conflicting or unknown against observed After behavior, and report traceability coverage. Divide unique conflicting traceable claims repeated in an assertion by all conflicting traceable claims, or report NA for a zero denominator. Count affected suites separately. Unknowns remain unknown. One coder, no inter-rater reliability or causal inference. Specification validity requires separate evidence.

## Execution

Use the scheduled order as authoritative. A single random.Random(1203) shuffles the ordered CSV anew per run, then A–G per change. Each block repeats that order for Google then Groq. If a provider pauses, preserve within-provider ordering. Record timestamps and time gaps. No model substitution. Gemini 3.5 Flash-Lite uses minimal thinking. Groq serves openai/gpt-oss-120b at low effort. Temperature 0, 2,048 output tokens per stage, UTF-8 input guard 16,384 bytes, timeout 90 s, at most 3 attempts including retries. Hosted aliases may drift without an ID change. A reported version mismatch blocks the run.

One local ledger on one PC. Check Free Tier / Free Plan and rights to transmit the selected public modules before sending. Confirmation is local. No access to billing. Source downloads are hash checked. Keep upstream notices, including H25. Avoid redistribution before reviewing terms. The usage table stores undiscounted reference USD estimates per million tokens (Gemini 0.30/2.50 and GPT-OSS 0.33/0.71), no cache discounts. Missing amounts are NA. Do not double count reasoning. Report actual usage, D/G differences and missingness separately from planned allowance. Reference rates are not invoices.

Limit each provider locally to 55 attempts in rolling 24 hours. Groq additionally uses 175,000 tokens per rolling day. Use provider usage when complete or reserve 18,688 tokens. Local spacing is 6 seconds for Google and 22 for Groq, plus a rolling 61-second check. The minute soft thresholds are 220,000 and 7,600 respectively. Use prompt bytes + 256 as an input proxy and allow 2,048 more on Groq. A large single request may proceed alone in a clear minute. Tokenization and external account traffic are unknown. Server-side limits prevail.

Commit each attempt before transport. Pause on HTTP errors. Allow operator-initiated retries of explicit 400/401/403/404/429/500/502/503/504 responses within the cap, with the same study configuration. Never automatically retry uncertain delivery. Closing a lost response is irreversible and counts as OTHER. Wrong format, truncation and guard violations consume the slot. Record a protocol deviation for outages, lost attempts or provider changes. Keep reasons and timestamps. Preserve all scheduled slots. Freeze changes require a separate release and a documented decision before further generation.

## Outcome and analysis

Use offline/score.py in a disposable, network-disabled Linux environment without secrets. Pair pytest node IDs including parameters. A strict hit requires assertion failure or unmet expected exception on Before and pass on After. A runtime error followed by pass is not a hit. Missing generation, unusable reports, collection failure, timeouts or unmatched node IDs give OTHER. Among matched suites any failure/error on After gives BROKEN. All pass on After with a strict hit gives DETECT. All pass on both gives NEUTRAL. Remaining suites give OTHER. Report any-hit even on BROKEN. Retain known wrong sizes, flag size_ok=0. In sensitivity comparisons omit paired blocks containing an explicitly wrong size in a compared arm, retain unknown sizes, average remaining runs per change and report support. Count smell flags per function and type.

For each model separately, use the mean paired DETECT difference across three runs per change. Average equally across changes in percentage points. For Gemini D−G report a two-sided project-cluster robust t interval and test against zero, alpha .05, K−1 df, K/(K−1) variance correction. Suppress inference for fewer than 10 projects or zero estimated variance. Report effect estimates by project, leave-one-project-out and hierarchical percentile intervals (10,000 draws, seed 1203, sample projects then changes with replacement, keeping all runs). Supplement with D−G exact two-sided McNemar tests by run and Holm over three runs within each model. Report all contrasts as exploratory. Do not inspect comparative outcomes to adjust prompts or sampling.

## Reference pages
- https://ai.google.dev/gemini-api/docs/rate-limits
- https://ai.google.dev/gemini-api/docs/pricing
- https://console.groq.com/docs/rate-limits
- https://console.groq.com/docs/model/openai/gpt-oss-120b
