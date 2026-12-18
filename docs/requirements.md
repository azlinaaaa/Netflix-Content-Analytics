# Portfolio review | Business requirements

**Sponsor** Content strategy lead (simulated case). **Decision** Choose the next product discovery pilot using a historical catalogue snapshot. A purchase or renewal decision would additionally require cost, rights, availability and usage data.

## Workflow

Today a reviewer counts raw country strings, compares unmatched calendar periods and searches titles manually. The proposed workflow validates a pinned extract, assigns one key per title, checks bridge totals, compares equal windows, then routes model suggestions to editors for sign-off. The analyst owns exceptions. A product owner decides whether to test with viewers.

| ID and owner | User need | Acceptance check | Evidence |
|---|---|---|---|
| R1 · BI | Reconcile the snapshot | 8,807 unique IDs, 8,797 dated, zero missing durations | quality.csv and test_grain |
| R2 · Strategy | Evaluate additions fairly | 1,363 vs 1,498 at the same cutoff | comparable.csv and test_periods |
| R3 · Regional | Count co-productions | Every represented title contributes exactly one unit across countries | geography.csv and test_bridges |
| R4 · Product | Find related titles | Five distinct alternatives per seed, no self-match | neighbors.csv and test_retrieval |
| R5 · Editorial | Review possible tag omissions | Only untagged movies from the holdout enter the queue | editorial_review.csv |

## Acceptance walkthrough

Open Dashboard.html offline. Filter United States and verify 3,690. Reset and confirm 8,807. Select Undated and confirm ten titles with no annual bars. Search Unknown (2011) and verify the title remains searchable. A nonexistent title should clear results. Editors should record relevant, uncertain or unrelated against each suggestion before release. Automated checks cover data and selected interactions. Business acceptance remains pending.

## Pilot and alternatives

- First week. BI verifies time windows and missing countries. Investigate the 14 negative year gaps against season metadata.
- Second week. Editorial reviews 100 seed titles stratified by format and language after language metadata is available. Compare a blinded sample against the current search system. If references to people or locations dominate, test downweighting names.
- Third stage. Product randomises eligible accounts, records exposure and compares starts per exposed account. Set a minimum useful effect and early-exit tolerance before enrolment. Stop if the exit guardrail fails.
- If upper management prioritises licensing, obtain watch hours, availability days and rights costs first. A 10% or 20% increase in *review capacity* over a hypothetical 100-title queue means 10 or 20 additional reviews. No inferred revenue impact.
