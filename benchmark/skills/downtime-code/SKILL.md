---
name: downtime-code
description: "Use when a machine or line stopped and the stop has to be logged with a code. Covers cause group, line number and minutes."
---

# Downtime code

The code has three parts joined by dashes: CAUSE-LINE-MINUTES.
- CAUSE: MEC for mechanical, ELE for electrical or controls, OPR for operator, MAT for missing material.
- LINE: two digits, such as 04.
- MINUTES: round up to the next 15.
Example: an operator stop of 20 minutes on line 7 is OPR-07-30. Log it before the end of the shift.
