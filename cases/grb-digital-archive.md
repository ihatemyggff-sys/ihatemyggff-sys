# GRB Digital Archive

**How do you keep a visual archive usable on a phone?** The desktop design uses drawers to explore a collection. On a smaller screen, precise taps on the artwork would make navigation difficult.

My brief was to keep all five destinations accessible on both layouts. I used the same checklist for each menu. Every destination needed a direct link, a way back and a heading that could receive focus.

The static prototype pairs a desktop scene with a compact mobile menu. Both link to the same panels. The script handles browser history, Escape and reduced motion.

### Navigation check

| Destination | Desktop link | Mobile link | Matching panel |
| --- | :---: | :---: | :---: |
| Drop | ✓ | ✓ | ✓ |
| Archive | ✓ | ✓ | ✓ |
| Logs | ✓ | ✓ | ✓ |
| About | ✓ | ✓ | ✓ |
| Access | ✓ | ✓ | ✓ |

*This comparison comes from the HTML. It shows link coverage without reproducing the underlying artwork.*

**Result** · All ten navigation links resolve to the intended five panels. Each panel includes a back control. The access form validates input locally and displays a prototype message. It does not submit or store requests. Visual behavior on a physical phone remains unverified.
