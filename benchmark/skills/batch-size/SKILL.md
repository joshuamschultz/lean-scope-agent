---
name: batch-size
description: "Use when choosing how many pieces to run per setup on a machine. Covers setup time against cycle time."
---

# Minimum batch size

Setup must cost no more than 10% of a piece's run time.
1. Take 10% of the cycle time in minutes.
2. Divide the setup time in minutes by it.
3. Round up to a whole piece.
If the batch is more than 60 days of demand, work on the setup time and do not run the batch.
