---
name: tz-build-blocks
description: Build something large in small checked blocks, then have a fresh reviewer judge it. Use for a prototype or multi-part feature where "it runs" is not enough; skip for small changes.
license: MIT
---
# tz-build-blocks

1. Name the one thing that must not break. Every later check protects it.
2. Sketch the screens or interfaces before code.
3. Split into blocks. Each block has one check that can fail, written before the block.
4. Build one block, run its check, show the output, then the next. A failing block is fixed, not skipped.
5. Judge rounds: a fresh reviewer (a second model if the owner allows the cost) runs the result and asks "is this ready to ship, be brutal". Fix, then a new reviewer checks the fixes.
6. Rounds move from behaviour, to the interface, to a final ship test. Stop at a clean round or after 5.
7. No second reviewer: challenge your own work in writing as a stranger would, and tell the user nobody else looked.
8. The report says what was built and what is unproven. What counts as proof: skill `tz-prove-the-work`.
