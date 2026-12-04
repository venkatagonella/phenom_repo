# Tab rules

Tabs are product structure, not decoration. Labels: Configuration, Advanced, User Interface (`CONFIGURATION` | `ADVANCED` | `USER_INTERFACE`).

Render the tab **bar** only when `tabs.length > 1`.

## Configuration

Always include if the activity has setup. Simple 1–2 fields → **this tab only** (no tab bar).

## User Interface

Include when the activity **shows or collects** something for the candidate (page copy, labels, placeholders, layout). Recruiter-only / system-only setup → omit.

Fuzzy → ask: “This shows a page to the candidate — add User Interface?”

User explicit “no UI / skip User Interface” → omit. Record in Assumptions.

## Advanced

Include when configuration has **extra knowledge** (capabilities, resume upload on/off, expert flags). Not a junk drawer for leftover fields.

Typical Advanced fields: side-effect flags (for example "also cancel pending tasks") and the outcome toggle from `components/22-branch-outcomes.md` (one branch vs separate Completed / Failed branches).

Fuzzy → ask. User explicit “no Advanced” → omit.

## Precedence

User explicit waive wins. Then these rules. Then ask if still unclear. Do not add all three tabs “to be complete.”
