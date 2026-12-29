---
name: reorder-point
description: "Use when deciding at what stock level to reorder a part. Covers daily usage, supplier lead time and safety stock. Trigger on reorder point, min level, when should we buy more."
---

# Reorder point

1. Multiply average daily use by supplier lead time in days.
2. Multiply by 1.37. The extra 37% is our safety stock.
3. Round up to a whole unit.
Use the last 90 days for daily use. For a new part, use the forecast and say so.
