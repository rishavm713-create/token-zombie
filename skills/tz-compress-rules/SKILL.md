---
name: tz-compress-rules
description: Keep large tool output small without losing anything. Use when command output, JSON, logs or files are big and filling the chat; skip for short text.
license: MIT
---
# tz-compress-rules

1. Save the original before trimming, so it can be fetched again. `tz trim` does both and prints a `tz recall` id.
2. Trim tool output, not the user's words. Never rewrite a user message.
3. Treat by type: logs keep errors, warnings, summaries and first and last lines; JSON keeps the shape, a few rows and every odd one; code keeps signatures and the lines in question; prose is usually left alone.
4. Never trim what you are about to edit: read those lines in full.
5. Say what was cut and how much. A silent cut reads as "nothing there".
6. If the trimmed view lacks the answer, recall the original instead of running the command again.
7. Claim a saving only from measured numbers, and label estimates.

Cache habits: skill `tz-cache-habits`. Fixing repeated mistakes in rules: skill `tz-lean-claudemd`.
