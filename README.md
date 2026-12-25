# Valeriy Gareev

**Applied AI & Automation Engineer**

I'm Valeriy (GRB). I focus on AI agent infrastructure, especially the point where a model's answer triggers an action. How do you catch a plausible mistake before it reaches a customer?

## Selected Engineering Projects

### [When the total is right and the order is wrong](https://github.com/ihatemyggff-sys/ihatemyggff-sys/blob/main/cases/agent-output-verification.md)

A sample order calls for **5 mugs and 3 pens**. The proposed summary says **4 mugs and 4 pens**. A check on the total would let the wrong order through.

In this Python demo, all nine ways to split eight units between two products pass a total-only check. Comparing each product with the order catches all eight incorrect splits.

## Engineering Experience

In this project, I set the scope for a local verification tool and used Codex to implement and test it. The tool distinguishes a bad report from bad source data. If an order line appears twice, rerunning the agent won't fix the input.

## Verified Technical Skills

The demo covers three areas.

- **AI evaluation** · Constructing counterexamples and checking structured outputs against source data.
- **Python and JSON** · Validating types, reconciling quantities and returning machine-readable decisions.
- **Test design** · Using a known-good result, deliberate errors and an exhaustive test over a small input space.

## Engineering Philosophy

I like failure reports that tell someone what to do next. If a quantity is wrong, show the item, the expected count and the reported count. If the source is unreliable, stop and say why.

## Selected projects

| Project | What I worked on | Stage |
| --- | --- | --- |
| [Engineering Harness and Agent City](cases/engineering-harness.md) | Separating an agent handoff from a verified result | Local V4 candidate |
| [GRB AI Company](cases/grb-ai-company.md) | Keeping order and inventory decisions under owner control | Release candidate |
| [GRB Digital Archive](cases/grb-digital-archive.md) | Giving desktop and mobile visitors the same five destinations | Static prototype |

**Open to remote work and relocation** for applied AI, automation and product engineering roles.
