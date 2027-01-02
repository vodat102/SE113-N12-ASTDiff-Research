# RQ3 | Post hoc amendment and audit

The archived protocol in docs/protocol.md remains unchanged. The original plan was a complete one-coder review of individual claims. After P1 collection we used AI-assisted screening followed by targeted review by one author. This change affects RQ3 alone. No generation, test outcomes or RQ1/RQ2 contrasts were altered. The review cannot establish independent agreement between raters or validate an external specification.

## Screening and coverage

The 342 D–F slots contained 338 complete rationales, three truncated and one missing. The screen extracted table rows, which may combine properties, contain corrections or overlook prose. For comparison and linkage it used observed After behavior, generated source and saved execution traces. Of 403 initially ambiguous rows, 307 were probed again in the earlier review. The second screen classified 220 as consistent, 29 as conflicting, 14 as proposed exclusions and 140 as unresolved. These are screening labels.

| Model | Rows | Consistent | Conflicting | Unknown | Exclude | Linked / conflicting in initial screen | Unlinked conflicts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Gemini | 658 | 578 | 61 | 17 | 2 | 31/61 (50.8%) | 30 |
| GPT-OSS | 1597 | 1243 | 219 | 123 | 12 | 38/219 (17.4%) | 181 |

Coverage here describes the screen before human decisions. The 211 initially unlinked conflicts and unresolved candidates cannot be treated as non-repetitions. The unequal coverage prevents a model ranking from these fractions.

## Review design

The author reviewed 69 candidate linked conflicts, eight ambiguous same-input rows, 32 stratified checks and six whole responses. Only the first 109 decisions are row decisions. The six responses can overlap the row sample. No extra rows were entered in the export. Suggested labels were hidden for the stratified checks. Prior access to labels was possible. One author resolved a punctuation error in H25 as consistent. The seven other priority ambiguities remained unresolved.

For the 32 checks, take four per model and category. When both sources are available take two from the 403 revisited rows and two from the other rows. Otherwise take four from the available source. Rank by ascending SHA-256 of UTF-8 '1203|' followed by the row ID. Whole responses were selected by the corresponding slot ranking, one per model and arm D, E or F among available texts.

| Changes to consistency label in the stratified checks | Gemini | GPT-OSS |
|---|---:|---:|
| Consistent, linked | 0/4 | 0/4 |
| Consistent, unlinked | 0/4 | 0/4 |
| Conflicting, unlinked | 0/4 | 0/4 |
| Unknown or proposed exclusion | 4/4 | 2/4 |

All 69 priority decisions retained the suggested conflict label, repetition decision and linked assertion. The six stratified label changes and one priority ambiguity did not add any confirmed linked conflicts. Several resolutions relied on reading source, interpreting underspecified columns or considering platform-specific behavior. They are stored separately from the screen and do not establish observed agreement on another platform. Full-response notes flag self-corrections in H13. Checking the saved arguments prevented a match based solely on the test name. These small checks cannot estimate overall classification accuracy.

## Counting and extended check

Match the target call within the same slot by input and tested property. Treat file contents and options as the effective inputs in H26, ignoring temporary paths. For H20 distinguish resolution from is_dash. Count each distinct prediction once per slot using the input, property and predicted value. At least one linked assertion must have an assessable expected value. A repetition occurs if any such expectation matches the conflicting prediction. Two H27 predictions for the same arguments propose different outputs and share an assertion. Only one repeats. Collapsing them by input and property instead would yield 33/37 on the original GPT-OSS review. Different expectations may also be incorrect. Reached checks include expected-exception checks. A source-only expectation is omitted in the reached-only analysis.

The follow-up compared normalized argument lists against calls in the same slot across 260 initially unlinked conflicting or unknown rows with usable inputs. One additional link emerged for groq-H16-r2-D#10. The Stage 1 prediction on line 14 and the expected value on test line 15 were both True for a UUID object. The assertion at line 25 ran and failed on both versions. An additional Linux check on Python 3.12.16 verified that After returned False for the object and True for its string representation. The documented parameter type is a string. This is a mismatch with observed runtime behavior and cannot establish a defect in the implementation. The original screen label stays M/U, and the additional author decision is M/Y. This raises the reviewed set to 70 links across the two models. The denominator excludes the six whole texts and other checks outside the linked-conflict set. The new match belongs to a different suite from all original GPT-OSS links. This audit does not identify every semantically equivalent call or recover unextracted claims.

## RQ3. Do assertions repeat a conflicting prediction?

| Model | Repeated / linked conflicts | Reached checks only | Suites with repetition / suites with a linked conflict |
|---|---:|---:|---:|
| Gemini 3.5 Flash-Lite | 26/31 (83.9%) | 19/24 (79.2%) | 19/22 |
| GPT-OSS 120B | 34/39 (87.2%) | 27/32 (84.4%) | 27/31 |

The two sets of predictions were selected for traceability. Their rates do not measure model-wide error prevalence or a difference in model quality. Seven expectations per model appeared only in source because an exception occurred before the check. All seven per model repeated the conflicting prediction.

The author confirmed the additional H16 link separately after the original 115 decisions. The H16 input was a UUID object, outside the documented string type. Omitting this one link leaves GPT-OSS at 33/38 (86.8%) overall and 26/31 (83.9%) for reached checks. We retain both analyses to show the effect of this decision.

## Recompute from labels

Run `python -B replay_rq3.py` from experiments/p1. The script verifies the freeze digest, joins the register to suite labels, checks counts and compares results against evidence/rq3_summary.json. It needs only standard Python libraries. It does not rerun tests or verify annotation semantics.

The register contains 2,255 screening rows plus six whole responses. Groups 0–4 denote outside the original review, linked conflicts, ambiguities, stratified checks and whole responses. The audit column flags the separately examined UUID row. K means consistent, M conflicting, ? unknown, X proposed exclusion, ALL whole response. Y means repeated, N different, U unlinked and - inapplicable. Empty author fields mean no author decision. The mode and assertion line refer to the audited links only. Claim keys distinguish predictions without publishing source, responses, reviewer notes or test inputs. The original evidence remains private.
