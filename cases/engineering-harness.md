# Agent City in Engineering Harness V4

**When is a task actually done?** In a multi-agent workflow, a worker can finish while the reviewer is still checking the change. A successful check can also belong to an older version.

My role was to define what counts as an accepted result and how to verify it. Two cases matter in particular. A check can stop halfway through, or the source can change while it runs. A reviewer should be able to tell what ran, which revision it covered and what still needs attention.

Engineering Harness links requirements to checks and records the inputs used for each run. Agent City is its read-only view. A handoff moves work between offices. The review result comes from a separate check.

## See the failure-handling behavior

[**Watch / download the 63-second demo (WebM)**](media/harness-verification-demo.webm)

Recorded synthetic QA replay of Agent City and Command Center from December 16, edited with English captions. The interruption remains distinct from prior gate history; a failing check remains visible; loss of telemetry is distinct from inactivity. After event recovery the worker's completion does not imply acceptance.

On December 25, three focused receipt regressions were rerun in an isolated copy: invalid JSON / exit-code disagreement, source revision changing mid-check, and publication of valid FAIL/BLOCKED receipts. All three passed. This is a test of failure handling, not live production telemetry.

## Implementation and failure modes

The local system uses Python for contract checks, resource tracking, routing, telemetry and publishing check receipts. The Command Center uses JavaScript, HTML and CSS; browser regression scenarios run independently of the gate runner.

One concrete defect was that a reader could observe an empty or incomplete gate receipt while a check was writing it. A previous successful receipt could also be mistaken for a current result after a source change. The fix validates the payload and exit status, binds the result to the tested version, and publishes with atomic file replacement. Interrupted runs keep the previous receipt as history without presenting it as a new pass.

The local regression suite explicitly checks malformed JSON, exit-status mismatch, changing inputs while a check runs, stale receipts, injected publication faults and interrupted concurrent runs. These are engineering checks, not a measure of model accuracy.

For an independently runnable illustration of the verification principle, see the [public Agent Output Verification example](https://github.com/ihatemyggff-sys/agent-output-verification). It is a standalone synthetic demo, not the private Harness source.

![Agent City test scene with a central office, eight specialist offices and a road connecting them](media/agent-city.png)

*Original frame from a synthetic rendering test. The office map illustrates the interface. The checks below cover behavior.*

| Scenario | Evidence from the local review |
| --- | --- |
| A run ends early | The browser exercise distinguishes an interrupted run from a failure. |
| A worker hands off a task | Handoff and independent review have separate checks. |
| Source files change | The receipt tests cover stale results and changes during a run. |

**Status** · Local V4 candidate. The December 2026 lab record covers 46 regression tests and 12 synthetic browser states. A later source comparison matched all 279 recorded inputs. Live acceptance remains open.
