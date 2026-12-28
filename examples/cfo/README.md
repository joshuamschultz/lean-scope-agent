<p align="center">
  <img src="images/header.jpg" alt="CFO agent: a simple-agent example that learns the books, builds its own tools, and takes correction" width="100%">
</p>

# CFO agent: a walkthrough

A fresh simple-agent is given the books of a small manufacturer and asked to act as its
finance assistant. Over twelve steps it learns the data, gets three corrections, writes its
own tools, and produces month-end reports. By the end, a month-end report takes two tool calls.

Everything on this page comes from one real run against `claude-sonnet-5`. The answers, the
tools, and the numbers are recorded in [`results/`](results/). The whole run cost **$6.71**.
The company and its data are fictional.

## Run it yourself

From the repo root, after `./setup.sh` and a key in `.env`:

```bash
.venv/bin/python examples/cfo/make_data.py          # rebuild the books (same numbers every time)
.venv/bin/python examples/cfo/run_walkthrough.py    # a fresh agent, all twelve steps
.venv/bin/python examples/cfo/check_stories.py      # did each answer name the planted problems?
```

Your run will not match this one word for word. The model decides what to build, so the tool
names, the number of calls, and the cost will move. The shape should hold.

To keep going with the agent after the run, point the normal terminal at it:

```bash
python3 agent.py --state examples/cfo/agent_state.json --workspace examples/cfo/agent_workspace
```

## How it is set up

<p align="center">
  <img src="images/setup.png" alt="The books flow from company_data through the runner to the agent's workspace; the agent saves to agent_state.json, copied to results after every step" width="100%">
</p>

*Solid blue is the books on their way to the agent. The runner hands over one closed month at
a time, so July data does not exist until July closes. Orange is you: corrections the agent
must fix at their source. Teal is what lasts: the live agent file, and a copy of it after
every step in `results/snapshots/`.*

## The company

Fernhill Manufacturing makes metal parts in three product lines: Industrial, Commercial, and
Retail. [`make_data.py`](make_data.py) writes 20 months of books, January 2025 to August 2026:

| File | What is in it |
|---|---|
| `income_statement_monthly.csv` | Revenue, cost of goods, and expenses by month and product line |
| `budget_2026.csv` | The 2026 budget, same shape |
| `invoices.csv` | Every customer invoice, with its due date and paid date |
| `bills.csv` | Every vendor bill |
| `cash_and_debt.csv` | Month-end cash, capital spending, and the credit line |
| `customers.csv` | Customers, payment terms, and which one is intercompany |
| `headcount.csv` | Staff by department |

Six problems are planted in the data, so you can check the agent's work against the truth:

1. **A steel price rise.** Bracken Steel, the biggest materials vendor, raised prices about
   17% in March 2026. Commercial margin falls hard.
2. **A slow-paying big customer.** Corvid Logistics, about a quarter of revenue, pays later
   every month in 2026.
3. **Intercompany sales in revenue.** Fernhill Canada is the company's own subsidiary. Its
   $85,000 a month sits in Industrial revenue.
4. **A duplicate software bill.** A new vendor, Cindral Cloud, starts in June beside the
   existing Halberd Software.
5. **A travel spike.** $61,000 of travel in May 2026, six times a normal month.
6. **A credit line drawn while cash is high.** $1.2M drawn in April to buy a $1.65M press
   line. Interest of $9,400 a month follows, while the bank balance sits above $3.5M.

## The walkthrough

<p align="center">
  <img src="images/walkthrough.png" alt="Twelve steps in order: tasks, three corrections, a review, and a final task in a fresh conversation" width="100%">
</p>

*Blue is a task. Orange is a correction given with `!fb`: the agent must change the part
that caused the mistake. Purple is the maintenance review, dashed because it runs only
sometimes. Teal is a task in a fresh conversation, with only the saved agent to draw on.
Under each box: model round trips and cost. Step 6 includes a review that two corrections
set off.*

### 1. It learns the books by hand

The agent starts with one tool, `bash`, and nothing else. Asked how the first half went, it
spends 13 shell calls reading the CSVs and comes back with a sound first look: revenue up
6.8%, margin down, a new loan, cash still strong. It names the materials vendors and notices
travel nearly doubled.

It also gets two things wrong, the way a new hire would. It counts Fernhill Canada as revenue,
because nobody told it otherwise. And it says customers are not paying slower, because the
company-wide average hides Corvid. Asked for the June budget-versus-actual, it does it by hand
again: 8 more shell calls, no tools saved.

### 2. Corrections land in its own code

Then the corrections start. Each one is a company rule, given once:

> Three company rules, for every number you give me from now on. One: Fernhill Canada is our
> own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross
> margin is after freight-in... Three: only flag a variance if it is over 5% AND over $10,000.
> Fix whatever produced the June numbers so this stays fixed.

The agent does not just redo June. It writes a `budget_vs_actual` tool with all three rules
built in, checks it against a hand calculation, finds its own bug (`'COGS-Materials'` against
the real account name `'COGS - Materials'`), and replaces the tool. In its words:

> I rebuilt the `budget_vs_actual` tool (not just a one-time calculation) so these three rules
> are now structural, not something I have to remember to apply by hand.

The corrected June looks very different. Revenue is 3.3% under budget, not over, and net income
is 79% under.

<p align="center">
  <img src="images/landed.png" alt="Each correction and the tool or skill it produced" width="100%">
</p>

*Orange is a correction you gave. Purple is the review the agent ran on itself; two
corrections in a row set it off early. Teal is a part of the agent that now exists because of
it. Grey arrows name the lever the agent pulled.*

The second correction, on DSO (days sales outstanding, how long customers take to pay), became
a second tool, `cash_receivables_payables`. Two corrections in a row then pulled the
maintenance review forward. That review wrote a third tool, `period_comparison`, and a skill,
`fernhill_standing_rules`, that holds every rule in prose. When the third correction changed
the report format, the agent rewrote that skill.

<p align="center">
  <img src="images/built.png" alt="What the agent built for itself: three tools and one skill" width="520">
</p>

### 3. Reports get cheap

With the tools in place, the June report took two tool calls. So did July and August, each
with a new month of books.

<p align="center">
  <img src="images/growth.png" alt="Tool calls per answer: 8 and 8 by hand, then 2, 2, 2 with its own tools" width="100%">
</p>

The reports also kept every rule without being reminded. July led with three decisions, each
with a dollar figure, kept Corvid on its own line, and used 90-day DSO. August escalated
Corvid ("DSO jumped to 90.0 days... for the first time an invoice is now 31-60 days overdue")
because the tool showed the trend getting worse.

Between July and August it was asked a direct question about Bracken Steel. It found the price
rise was specific to Bracken, using the other two vendors as a control group, and put a number
on it: about $48,300 a month, or $580,000 over a year.

### 4. A new conversation shows what was saved

Step 12 asks for the August report again, in a fresh conversation, as if you came back the
next morning. Only the agent file carries over.

<p align="center">
  <img src="images/next-morning.png" alt="The same August report in the same session and in a new conversation" width="520">
</p>

It opened the rules skill first, then called both tools. Format, rules, DSO, and Corvid were
all intact. But it no longer named Bracken Steel as the cause of the materials overrun. That
finding lived only in the conversation; the agent never saved it to a skill or to memory. It
also spent 16 extra shell calls rebuilding trend lines its tools did not cover.

**That is the main lesson of this example.** Corrections stuck because the agent turned them
into tools and a skill. A finding it discovered on its own did not stick, because nothing made
it save the finding.

## What it found and what it missed

Checked by reading every answer in [`results/transcript.md`](results/transcript.md):

| Planted problem | Result |
|---|---|
| Bracken Steel price rise | **Found** when asked directly, and carried into the same-session August report. **Lost** in the new conversation. |
| Corvid Logistics paying slower | **Missed** in the first look (the average hid it). **Found** from step 4 on, and tracked closely after the DSO correction. |
| Intercompany revenue | **Missed** until told. Expected: nothing in the data says to remove it except one column in `customers.csv`. |
| Duplicate software | **Partly.** It flagged Cindral Cloud as a new, unbudgeted vendor every month. It never said Cindral overlaps Halberd, and it suggested raising the budget instead of cancelling one. |
| May travel spike | **Partly.** The first look said travel nearly doubled. It never pinned the spike to May. |
| Credit line while cash is high | **Partly.** It tied the interest to the draw every month. Only the last report hinted at revisiting the draw. It never said "repay $1.2M from $3.6M of cash." |

## Things to know

- **The explicit review (step 8) did not finish.** It used all 24 of its tool rounds reading
  tools and running checks, and stopped with no answer and no changes. The automatic review
  in step 6 did the real work.
- **The review searched outside its folder.** Looking for its own state file, it ran
  `find /` across the whole disk and listed other agents' folders. It read nothing private,
  because its home folder pointed at its own workspace. But nothing stopped it. This is what the
  main README means by "not a hostile-code sandbox": run it in a container if that matters.
  Paths outside this repo are replaced with `<outside-path>` in `results/`, and the local
  username with `user`.
- **The intercompany rule makes Industrial look worse than it is.** The rule as given removes
  Fernhill Canada's revenue but not the cost of making those goods, which stays in COGS. A real
  elimination would remove both. The agent followed the rule exactly as written. Corrections
  are ground truth, so word them carefully.
- **One wording slip.** The August report says the Bracken increase is "three months in
  (March-August)". It is six months in; it was the third report to carry it.
- **The recorded run hit a summary bug, now fixed.** `defaults.json` was missing the `compact`
  prompt. When the conversation outgrew its window, in steps 7 and 11, the oldest messages (28,
  then 19) were dropped with no summary. The tools, skills, and books were safe on disk, but
  steps 9 to 11 worked without that part of the chat. `results/` is left as it was recorded, so
  the snapshots still lack the prompt. A new run starts from the fixed `defaults.json`.
- **Same session or not matters.** Steps 1 to 11 ran in one conversation. Steps 9 and 11 kept
  the new format partly because the format correction was still in the chat. Step 12 shows the
  skill alone was enough.

## Try next

Good corrections to give this agent, from the misses above:

```text
!fb Bracken Steel's March price rise is the cause of the materials overrun. Save it so every report names it.
!fb Cindral Cloud duplicates Halberd Software. Flag overlapping vendors in the same category.
!fb With over $3M of cash, always say whether to pay down the credit line, and what it saves.
```

## Files

```text
make_data.py            builds company_data/ (seeded, standard library only)
company_data/           the books, all months
run_walkthrough.py      runs the twelve steps against a real model and records them
check_stories.py        keyword check of each answer against the planted problems
results/
├── transcript.md       every prompt and every answer, verbatim
├── steps.json          per step: calls, cost, time, what changed in the agent
├── story_checks.json   output of check_stories.py
├── log.txt             every tool call the agent made
└── snapshots/          the whole agent after each step; diff any two
images/                 header, diagrams, and cards
└── src/                diagram and card sources; edit these, then re-render
```

`agent_state.json` and `agent_workspace/` are the live agent. Each snapshot puts its state, tools,
and skills in one JSON file so two steps can be compared. They are gitignored. Everything
the run produced that is worth keeping is in `results/`.

To compare the agent before and after a step:

```bash
diff <(python3 -m json.tool results/snapshots/02-june-variance.json) \
     <(python3 -m json.tool results/snapshots/03-fb-company-rules.json)
```
