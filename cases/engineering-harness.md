# Agent City in Engineering Harness V4

**When is a task actually done?** In a multi-agent workflow, a worker can finish while the reviewer is still checking the change. A successful check can also belong to an older version.

My role was to define what counts as an accepted result and how to verify it. Two cases matter in particular. A check can stop halfway through, or the source can change while it runs. A reviewer should be able to tell what ran, which revision it covered and what still needs attention.

Engineering Harness links requirements to checks and records the inputs used for each run. Agent City is its read-only view. A handoff moves work between offices. The review result comes from a separate check.

![Agent City test scene with a central office, eight specialist offices and a road connecting them](media/agent-city.png)

*Original frame from a synthetic rendering test. The office map illustrates the interface. The checks below cover behavior.*

| Scenario | Evidence from the local review |
| --- | --- |
| A run ends early | The browser exercise distinguishes an interrupted run from a failure. |
| A worker hands off a task | Handoff and independent review have separate checks. |
| Source files change | The receipt tests cover stale results and changes during a run. |

**Status** · Local V4 candidate. The December 2026 lab record covers 46 regression tests and 12 synthetic browser states. A later source comparison matched all 279 recorded inputs. Live acceptance remains open.
