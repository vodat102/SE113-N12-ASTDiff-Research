# Response to the review • Team 12

## Scope of this revision

The paper reports a pilot with 135 suites. The seven-arm comparison is specified before generation. No P0 execution outcome is claimed. The pilot’s statistical tests compare complete configurations on 15 repeated development pairs.

| Item | Change and location | Evidence still required |
|---|---|---|
| A01 · fair baseline | I.D, II.C, III.C, IV.D and Fig. 2. B and D see identical Before and After code. D additionally receives ΔAST. C adds a three-line-context diff instead. A is a fresh reference. | Generate and score B, C and D on the same planned pairs and runs. Report D−B even if negative or inconclusive. |
| A02 · component study | III.B–C and IV.D. E adds a shared rationale, F reduces context, G drops the style instructions. Request three cases throughout. | Report all eight contrasts, actual suite sizes, missed generations and costs. E−D changes call count and length. F−E removes multiple inputs. |
| A03 · claims | Title, abstract, I, IV.C, V–VII and README. The main failure mode was failing on After. NEUTRAL is an observed outcome. | Addressed for the pilot. Retain this distinction when P0 evidence is added. |
| A04 · broader benchmark | IV.A, VI.B and VII. All pairs were written by the authors. Only three earlier decisions are documented. | Mine and validate real, traceable commits from multiple projects. |
| A05 · held-out changes | IV.A and VI. The 15 changes informed prompt tuning. | Freeze prompts before selecting and evaluating an unseen set. |
| A06 · coverage and mutation | VII. These are proposed next metrics. | Specify target branches and mutants, exclusions and denominators before running. |
| A07 · oracle validity | IV.A, VI.C and VII. Observed probe outputs are execution evidence. | Two independent reviewers must derive expected results from requirements before seeing executions. Record disagreements and unresolvable cases. |
| A08 · language | VI.B and VII. The current evidence covers Python and pytest only. | Port extraction and harness to Java or C# and validate edits and outcomes. |
| A09 · specification changes | III.B, IV.A and VII. The LLM infers intent from code. Requirements guide construction. | Link actual specification revisions to code and evaluate that extra signal. |
| A10 · adaptive repair | VII.C. Initial generation and repair are separate treatments. | Budget and evaluate a feedback loop using execution, coverage and mutation results. |

## Pilot evidence and statistical interpretation

Tables V–VII report outcomes, exact paired tests and detector flags. Of 45 suites per method, the baseline reached DETECT in 29 and each pipeline in 37. All six pilot comparisons have p ≥ 0.125. The three runs reuse the same 15 changes. There is no independent 45-pair sample. The post hoc strict-hit audit found hits in 12/13 BROKEN baseline suites, 5/7 for v1 and 1/6 for v2. One baseline suite was unobservable. Four runtime-error-to-pass transitions are excluded. No historical outcome was relabeled.

In P0, a missed expected exception counts as a failed check. This change was specified before generation. Keep both studies separate. Report primary D−B run-wise discordance, exact and Holm-adjusted p-values, and the paired cluster interval. The interval is descriptive for selected changes. Report assigned versus observed denominators and all size deviations. There is no claim that lower flag counts establish maintainability.
