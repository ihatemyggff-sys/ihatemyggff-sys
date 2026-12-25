# Freelance CRM

Junian Triajianto © 2026, MIT. Full original license in [LICENSE.donor](LICENSE.donor).

- Repository and pin: [junian/freelance-crm / d8284540210d7949699952d4e732e3bf89a661b6](https://github.com/junian/freelance-crm/tree/d8284540210d7949699952d4e732e3bf89a661b6)
- [src/lib/money.ts](https://github.com/junian/freelance-crm/blob/d8284540210d7949699952d4e732e3bf89a661b6/src/lib/money.ts), blob c18559ec70aa27e0eecc429a8492d53a80279f79
- Adapted isValidAmount, fromMinor and toMinor into money.js. Removed type syntax, fixed scale to RUB, added safe-integer validation and decimal half-away-from-zero conversion. Invalid values throw. Exact display uses integer division and remainder.
- Scope revision matching is implemented locally from the requested approval rule.
