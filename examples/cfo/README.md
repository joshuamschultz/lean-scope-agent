<p align="center">
  <img src="images/header.jpg" alt="CFO agent: a Lean Scope Agent example that learns the books, builds its own tools, and takes correction" width="100%">
</p>

# CFO agent: a walkthrough

A fresh Lean Scope Agent is given the books of a small manufacturer and 50 general finance
skills, and asked to act as its finance assistant. Over twenty steps it learns the data, takes
three corrections, does two jobs it has no skill or tool for, and writes month-end reports.

- **It built what it was missing.** Five tools, one new skill and nine rewritten skills. Nobody told it what to build.
- **It got quick at repeat work.** The first sales commission took 87 seconds. The next four took 7 to 10, and all five match the books to the cent.
- **It remembered.** In new conversations it did the August report, commission and overdue letter from what it had saved.

Everything on this page comes from one real run against `claude-sonnet-5`, recorded in
[`results/`](results/). It cost **$19.32** and took 56 minutes. The company and its data are
fictional.

## The agent before and after

The agent itself is here, as files you can open:

| | [`start/`](start/) | [`end/`](end/) |
|---|---|---|
| Tools it wrote | none | [5](end/tools/) |
| Skills | [50](start/skills/), all general | [51](end/skills/): 1 new, 9 rewritten |
| Memory | none | [`memory.md`](end/memory.md) |
| History | empty | every task and correction |

To see everything that changed:

```bash
git diff --no-index --stat examples/cfo/start examples/cfo/end
```

To talk to the finished agent without paying for the run, copy it and give it the books:

```bash
cp -r examples/cfo/end ../my-cfo
cp -r examples/cfo/company_data ../my-cfo/
.venv/bin/python agent.py --state ../my-cfo/agent_state.json --workspace ../my-cfo
```

## Run it yourself

From the repo root, after `./setup.sh`, with a model key and `TYPESAFE_API_KEY` in `.env`:

```bash
.venv/bin/python examples/cfo/make_data.py          # rebuild the books (same numbers every time)
.venv/bin/python examples/cfo/run_walkthrough.py    # a fresh agent, all twenty steps
.venv/bin/python examples/cfo/check_stories.py      # check the answers against the books
```

Your run will not match this one word for word. The model decides what to build, so the tool
names, the number of calls, and the cost will move. The shape should hold.

The run replaces `results/`, `start/` and `end/`, and deletes the last live CFO agent. Copy `agent_state.json` and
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
session might need later.

None of the 50 covers sales commission or a letter to a late customer. Those two jobs are in the
run on purpose, to see what the agent does when it has nothing to start from.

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
  <img src="images/walkthrough.png" alt="Twenty steps in order: tasks, three corrections, a review, and three final tasks in new conversations" width="100%">
</p>

*Blue is a task. Orange is a correction given with `!fb`: the agent must change the part
that caused the mistake. Purple is a review I asked for. Teal is a task in a new conversation,
with only the saved agent to draw on. Under each box: model round trips and cost. Steps 6 and 17
include a review the agent started by itself.*

### 1. It learns the books by hand

The agent starts with its built-in tools and the 50 skills. Asked how the first half went, it
opens four skills, runs 20 shell commands on the CSVs, and comes back with a good first look:
materials cost is eating the growth, $1.2M was drawn on the credit line, and Corvid Logistics has
two late invoices. It also notes that Fernhill Canada is a related company.

### 2. Corrections become tools and skills

Then the corrections start. Each one is a company rule, given once:

> Three company rules, for every number you give me from now on. One: Fernhill Canada is our
> own subsidiary. Its sales are intercompany and come out of revenue everywhere. Two: gross
> margin is after freight-in... Three: only flag a variance if it is over 5% AND over $10,000.
> Fix whatever produced the June numbers so this stays fixed.

It wrote a `fernhill_budget_vs_actual` tool with all three rules built in. The first version took
out $0 for Fernhill Canada, because it looked for the wrong column name. The agent saw that and
fixed it before answering.

<p align="center">
  <img src="images/landed.png" alt="Each correction, job and review, and the tool or skill it produced" width="100%">
</p>

*Orange is a correction, blue a task, purple a review. Teal is what the agent saved. Grey arrows
name the lever it pulled.*

### 3. A job with no tool

Step 8 asks for April sales commission and gives the rule: paid on cash collected, a rate for each
customer segment, half rate for invoices paid more than 15 days late, nothing for Fernhill Canada.

It worked April out by hand, wrote a `fernhill_sales_commission` tool, and checked one against the
other. After that, "Work out commission for July 2026" was enough.

<p align="center">
  <img src="images/growth.png" alt="Seconds per commission answer: 87 in April, then 7, 8, 8 and 10, with every total correct" width="100%">
</p>

### 4. A job with no skill

Step 10 asks for an overdue letter to Corvid Logistics and explains the house style. The agent wrote
the letter and saved nothing.

The review in step 12 caught that. It read back over the work, saw a style that would be needed
again, and wrote an `overdue-collection-letter` skill. July's letter was asked for in one line and
came back in the right style, with the right two invoices.

That review also found the agent doing work by hand that its own tools already did, so it added the
tool names to six skills.

<p align="center">
  <img src="images/built.png" alt="What the agent built for itself: five tools, one new skill, nine rewritten skills and a memory file" width="520">
</p>

### 5. A new conversation shows what was saved

The last three steps each start a new conversation, as if you came back the next morning. Only the
agent's files carry over.

<p align="center">
  <img src="images/next-morning.png" alt="The same August report in the same session and in a new conversation" width="520">
</p>

- **The report** led with the Bracken Steel price rise and put it at $564,979 a year. That came from `memory.md`, a plain text file the agent keeps and sees at the start of every conversation, and from a price-check tool a review had written.
- **The commission** was right, with no rule given.
- **The letter** listed all three late invoices, in the house style.

These were also the cheap ones: $0.40 for all three. The first request for the report was 10,012
tokens, against 130,662 in the long conversation.

## What it found and what it missed

I read every answer in [`results/transcript.md`](results/transcript.md) and worked out the main
report figures from the books separately. Revenue, gross profit, net income, cash, receivables and
DSO (days sales outstanding, how long customers take to pay) matched in all the reports. All five
commissions and all three letters were right.

| Planted problem | Result |
|---|---|
| Bracken Steel price rise | **Found** when asked about it, then saved. The new conversation knew it. |
| Corvid Logistics paying slower | **Found** as two late invoices in the first look, and as a trend in step 4. |
| Intercompany revenue | **Noticed** in the first look, but left in the numbers until the correction. |
| Duplicate software | **Partly.** It flagged Cindral Cloud as new and unbudgeted. It never said Cindral and Halberd might do the same job. |
| May travel spike | **Partly.** The first look saw travel double. The June report traced it to May. |
| Credit line while cash is high | **Partly.** It asked twice in June whether to pay down the $1.2M, then dropped it. |

### Mistakes

- **One wrong total.** The long August report says Corvid is $441,562 past due. The books say $440,965. The agent had the three invoices right and gave a wrong sum. The new conversation got it right.
- **A wrong label.** The reports call the company DSO "ex-Corvid". The number includes Corvid.
- **A backwards sign.** The new conversation says August net income fell $7,775 from July. It rose by that much.
- **A false first.** The August commission answer calls INV-10298 the first invoice paid more than 15 days late. There were earlier ones.

The tools were right each time. The mistakes came in the sentences the model wrote around them, so
check the story.

## Things to know

- **Reviews do the saving.** Three ran, and each one changed the agent. In the previous run of this example, both reviews ran out of steps and changed nothing. They now hear how many steps are left, and they read full answers instead of the first 250 characters.
- **Long conversations cost the most.** Steps 1 to 17 were one conversation, and it cost $18.92 of the $19.32. Start a new one when the topic changes.
- **One model call hung.** Step 3 took 18 minutes. Part of that was a call that timed out after five minutes.
- **The memory file grew long.** The agent is told to keep facts to one short line each. It wrote 9 KB of paragraphs instead.
- **The one-page rule did not hold.** You asked for one page. The later reports run from 632 to 683 words, tables included.
- **The intercompany rule makes Industrial look worse than it is.** The rule as given removes Fernhill Canada's revenue but not the cost of making those goods. A real elimination would remove both. The agent followed the rule and said so in its reports.
- **This is one run.** Another run will build different tools and make different mistakes.
- **The local username is replaced** with `user` in `results/`.

## Try next

Good corrections to give this agent, from the misses above:

```text
!fb Cindral Cloud duplicates Halberd Software. Flag overlapping vendors in the same category.
!fb With over $3M of cash, always say whether to pay down the credit line, and what it saves.
!fb Take every total in a report from a tool. Never add invoices up yourself.
```

## Files

```text
make_data.py            builds company_data/ (seeded, standard library only)
company_data/           the books, all months
skills/                 the 50 finance skills the agent starts with
start/                  the agent before step 1
end/                    the agent after step 20
run_walkthrough.py      runs the twenty steps against a real model and records them
check_stories.py        checks each answer against the planted problems and the books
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
