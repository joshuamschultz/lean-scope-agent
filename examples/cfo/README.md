<p align="center">
  <img src="images/header.jpg" alt="CFO agent: a Lean Scope Agent example that learns the books, builds its own tools, and takes correction" width="100%">
</p>

# CFO agent: a walkthrough

A fresh Lean Scope Agent is given the books of a small manufacturer and 50 general finance
skills, and asked to act as its finance assistant. Over twelve steps it learns the data, takes
three corrections, writes its own tools, and produces month-end reports.

- **It learned.** Three corrections became two new tools and four rewritten skills.
- **Reports got shorter to make.** By hand, an answer took 14 to 16 tool calls. With its own tools, a report took 3 to 5.
- **It stayed light.** In a new conversation, the first request was 5,881 tokens with 52 skills and tools on disk.

Everything on this page comes from one real run against `claude-sonnet-5`, recorded in
[`results/`](results/). It cost **$7.10** and took 37 minutes. The company and its data are
fictional.

## Run it yourself

From the repo root, after `./setup.sh`, with a model key and `TYPESAFE_API_KEY` in `.env`:

```bash
.venv/bin/python examples/cfo/make_data.py          # rebuild the books (same numbers every time)
.venv/bin/python examples/cfo/run_walkthrough.py    # a fresh agent, all twelve steps
.venv/bin/python examples/cfo/check_stories.py      # did each answer name the planted problems?
```

Your run will not match this one word for word. The model decides what to build, so the tool
names, the number of calls, and the cost will move. The shape should hold.

The run starts by deleting the last live CFO agent. Copy `agent_state.json` and
`agent_workspace/` first if you want to keep it.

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

## The 50 skills

[`skills/`](skills/) holds general finance know-how: `dso-analysis`, `vendor-price-increase`,
`covenant-check` and 47 more. None of them mentions this company, its rules, or the problems
planted in its books. The agent has to find those, or be told.

The model does not see all 50. Before each task, [Jev](https://docs.typesafe.ai) picks the ones
that fit. For "How did the first half of 2026 go?" it picked `flux-analysis`, plus ten the
session might need later. For the Bracken Steel question it picked five, and the agent opened
three: `scenario-planning`, `vendor-price-increase` and `pricing-review`.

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

The agent starts with its built-in tools and the 50 skills. It has no finance tools. Asked how
the first half went, it opens four skills, spends 20 shell calls on the CSVs, and comes back
with a strong first look. It names the Bracken Steel price rise, the May travel spike, the new
credit line, Corvid's two late invoices, and the sales to the company's own subsidiary.

Asked for June against budget, it works by hand again: 16 tool calls, nothing saved. It leaves
the subsidiary's sales in revenue, because nobody has told it the company's rule.

### 2. Corrections land in its own files

Then the corrections start. Each one is a company rule, given once:

> Three company rules, for every number you give me from now on. One: Fernhill Canada is our
> own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross
> margin is after freight-in... Three: only flag a variance if it is over 5% AND over $10,000.
> Fix whatever produced the June numbers so this stays fixed.

The agent does not just redo June. It writes a `budget_vs_actual` tool with all three rules
built in, then rewrites the `budget-vs-actual` skill to state the rules and point at the tool.

<p align="center">
  <img src="images/landed.png" alt="Each correction and the tools and skills it produced or rewrote" width="100%">
</p>

*Orange is a correction you gave. Teal is a part of the agent that is new or rewritten because
of it. Grey arrows name the lever the agent pulled.*

The second correction, on DSO (days sales outstanding, how long customers take to pay), became
a second tool, `cash_ar_ap_position`, and two rewritten skills. The third changed the report
format, so the agent rewrote `month-end-report`.

It added the rules to skills it already had, so the general advice and the company's own rules
now sit in one place.

<p align="center">
  <img src="images/built.png" alt="What the agent built for itself: two tools and four rewritten skills" width="520">
</p>

### 3. Reports take fewer calls

With the tools in place, the June report took five tool calls, July three and August five.

<p align="center">
  <img src="images/growth.png" alt="Tool calls per answer: 16 and 14 by hand, then 5, 3 and 5 with its own tools" width="100%">
</p>

Fewer calls did not always mean cheaper. All of this is one long conversation, and by August
each request carried about 78,000 tokens of it. The August report cost $0.45, more than the
June variance it worked out by hand.

The reports kept the number rules without being reminded. July led with three decisions, each
with a dollar figure. August escalated Corvid: $901,328 owed, a 90-day DSO, and the first
invoice more than 30 days late.

Between July and August it was asked a direct question about Bracken Steel. It found the rise
was specific to Bracken, using the other two materials vendors as a control group, and put it
at about $48,300 a month, or $580,000 over a year.

### 4. A new conversation shows what was saved

Step 12 asks for the August report again, in a fresh conversation, as if you came back the
next morning. Only the agent's files carry over.

<p align="center">
  <img src="images/next-morning.png" alt="The same August report in the same session and in a new conversation" width="520">
</p>

Jev picked both grown tools and the right skills. The agent opened `month-end-report` first,
then called both tools. The first request was 5,881 tokens, against 77,915 in the long
conversation. The number rules and the section order were all intact.

But it no longer named Bracken Steel as the cause of the materials overrun, and suggested an
investigation instead. That finding lived only in the conversation. The agent never saved it.

**That is the main lesson of this example.** Corrections stuck because the agent turned them
into tools and skills. A finding it discovered on its own did not stick, because nothing made
it save the finding.

## What it found and what it missed

I read every answer in [`results/transcript.md`](results/transcript.md) and worked out the main
report figures from the books separately. Revenue, gross profit, operating income, cash,
receivables, payables and DSO matched in all four reports.

| Planted problem | Result |
|---|---|
| Bracken Steel price rise | **Found** in the first look and sized when asked. **Lost** in the new conversation. |
| Corvid Logistics paying slower | **Found** in the first look as two late invoices, and tracked closely from step 4 on. |
| Intercompany revenue | **Noticed** in the first look, but left in the numbers until the correction. |
| Duplicate software | **Partly.** It flagged Cindral Cloud as new and unbudgeted, on top of Halberd. It never said the two might do the same job. |
| May travel spike | **Found** in the first look: $52,000 more than a normal month. |
| Credit line while cash is high | **Partly.** It tied the interest to the draw. It never suggested paying down $1.2M from $3.6M of cash. |

### Mistakes in the wording

The totals were right. Some of the sentences around them were not:

- July says Cindral Cloud has run three months, and August says four. It started in June, so they were months two and three.
- August gives Commercial's June materials overrun as $41,000. It was $25,350. The $41,126 was the gross profit miss.
- The new conversation says Cindral started in July and that Halberd's cost went up. Neither is true.
- After the first correction, it said its earlier margin had left out freight. It had not.
- The Bracken answer tops out at $850,000 a year. Its own vendor bills support about $580,000.

A tool computes the totals the same way every time. The model writes the story around them, so
check the story.

## Things to know

- **Neither review changed anything.** One ran by itself in step 6, after two corrections, and I asked for the other in step 8. Each used all 24 of its tool rounds reading files and checking numbers, then stopped. Together with the work around them, those two steps cost $2.19. Everything the agent learned came from the corrections.
- **It looked outside its folder.** Twice it ran `find /` across the disk, once in step 3 and once in a review. One found nothing and the other timed out. Nothing stopped it, so run it in a container if that matters.
- **The one-page rule did not hold.** You asked for one page. The later reports run from 580 to 876 words, plus tables.
- **The intercompany rule makes Industrial look worse than it is.** The rule as given removes Fernhill Canada's revenue but not the cost of making those goods. A real elimination would remove both. The agent followed the rule as written, so word corrections carefully.
- **This is one run.** Another run will build different tools and make different mistakes.
- **The local username is replaced** with `user` in `results/`.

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
skills/                 the 50 finance skills the agent starts with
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
