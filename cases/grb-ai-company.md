# GRB AI Company

**Can an order jump straight from draft to shipped?** A small operation needs one answer across sales, stock and production. It also needs to keep the owner in control when an assistant suggests an action.

My role was to define where owner approval belongs and how to check failure cases. For example, a rejected status change must explain the problem and leave the previous record intact.

The local application connects orders, inventory and production. A shared set of transition rules determines which steps are allowed. The owner can review proposals before they change business records.

### Reading the order rules

| Starting point | Requested next step | Rule |
| --- | --- | --- |
| Draft | Awaiting payment | Allowed |
| Draft | Shipped | Blocked |
| Paid | In production | Allowed |
| Ready to ship | Shipped | Allowed |

*These examples come from a static check of the release candidate’s order rules. They contain no customer records.*

**Result** · The check found nine workflows and 133 explicit transitions. Every destination is a defined state in its own workflow. The release checklist also records a regression check for rejected changes. The project remains at v1.0.0-rc1 pending final owner acceptance.
