# Dynamic tool and skill loading

**Why:** hundreds of tools and skills should not fill the context window on every step.
**Goal:** before each task, a decision model picks which tools and skills the main model sees.
**Later, not here:** the measured comparison with simple-agent-2.

## How it works
1. A task arrives. If the agent can see more than 20 tools and skills, the picker runs once.
2. The picker gets the request, the recent conversation, and each name with its description.
   Stored secret values are removed first.
3. Jev answers yes or no for each, in batches of 100 sent together. Every yes (0.4 or higher)
   is loaded. The rest are hidden from the lists, not deleted.
4. The system prompt says that more exist. `find_tools` searches them and loads matches.

## One list for the whole session
The first design rebuilt the lists for every task. Tools and system prompt sit in front of the
conversation, so each change made the provider reread all of it at full price: 81% more per task
in a 12-task chat. Now:
- The tool list and system prompt stay the same for the session. A tool is added only when a
  later task needs one that is not there, and none is taken away until `new`.
- The skills picked for a task are listed with that task's message, at the end.
- The first pick asks a second question per item: might this person ask for it next? Up to 10 at
  0.3 or higher are loaded too.
- Later picks see every earlier request of the session, not only the last messages.

## Rules
- Built-in tools and specialists are always listed. A specialist picks from its own set.
- Anything grown or written during a task is visible at once.
- A hidden tool called by name still runs, and a hidden skill can still be read.
- A review keeps the last pick. With no pick yet, it starts with everything hidden, because
  its inventory already lists every tool and skill.
- Each pick is saved in the history, so feedback and review can fix a description that misled it.

## Approaches
1. **Jev, one yes/no question per item (picked).** All items scored in parallel; input-only price.
   Pinned to `jev-1.16.0`, so the threshold keeps its meaning.
2. Haiku reading a catalog: slower, dearer, but can reason. Not needed first.
3. Embedding search: cheapest at thousands, weaker when a task needs several unlike tools.

If Jev fails or has no key, a plain word match picks instead, capped at 12 tools and 6 skills,
and the reason is shown.
`--picker auto|jev|words|off`; `off` loads everything, as before.
