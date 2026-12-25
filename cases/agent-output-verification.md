# When the total is right and the order is wrong

[Valeriy Gareev](https://github.com/ihatemyggff-sys) · AI agent evaluation · Python · Local demo

## Problem

Suppose an agent summarizes order lines for a packing team. The report is valid JSON and the total matches the order. Can the team safely pack the items?

| Product | Ordered | Reported | Difference |
| --- | ---: | ---: | ---: |
| Mugs | 5 | 4 | 1 short |
| Pens | 3 | 4 | 1 extra |
| **Total** | **8** | **8** | **0** |

The two errors cancel out. A total-only check would approve the wrong shipment.

## My contribution

I defined the brief for an independent check of agent output using synthetic data, with no paid APIs or private system dependencies. I used Codex to build the Python command-line tool and run the tests. The example below is small enough to verify by hand.

## Solution overview

The checker reads the original order and a proposed summary separately. It counts confirmed units for each product, compares the result with the report and returns a decision with any discrepancies.

Two confirmed lines list two mugs and three mugs. A third lists three pens. The fourth, for four bags, was cancelled. Combining the confirmed lines gives five mugs, three pens and no bags.

## Engineering decisions

- **Use the order as the reference.** An internally consistent report can still disagree with the order.
- **Keep three outcomes.** Accept a match, reject a faulty report or stop if the inputs cannot be trusted. A repeated order line ID calls for a source check before another agent run.
- **Return both discrepancies.** Reporting the first mismatch alone would leave the packing team to find the second one.

## Technical challenges

A format check can catch a count written as text. It cannot catch a valid integer assigned to the wrong product. To isolate that failure, the test holds the total fixed at eight and varies only the allocation. A product with zero units is omitted.

## Verified results

In a local run on Python 3.12, all **nine** possible allocations passed the total-only check. The verifier accepted **one**, the split of five mugs and three pens, and rejected the other eight.

| Additional check | Observed outcome |
| --- | --- |
| Pen entry omitted, total still eight | Rejected. Pens were missing. |
| Extra hat added, total raised to nine | Rejected. Both the hat and the total were flagged. |
| Mug count supplied as text | Rejected. The report had an invalid type. |
| Order line ID repeated in the source | Stopped. The order itself was invalid. |

## Current limitations

The reports are synthetic test cases. The experiment measures one deterministic check on structured counts. It gives no estimate of how often a live model would make these mistakes. A wrong order that passes the input checks would still produce a wrong reference.
