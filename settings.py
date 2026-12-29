"""Every number the harness enforces, shared by agent.py and tools/."""

# ---------------- caps & knobs ----------------
# Every number the harness enforces. Nothing here is a workflow: they are
# ceilings (tokens, iterations, window), timeouts, and cadences (how often
# to review). The judgment — what to build, what to remember, what to drop —
# is the model's.

MAX_TOKENS = 50000         # a cap, not a charge — only real output tokens bill
MAX_TOOL_ITERS = 24
WINDOW_MESSAGES = 120     # hard window ceiling. The agent manages its own
                          # context with the compact lever; past this the
                          # oldest exchange compacts itself whether it asked
                          # to or not. A last resort at the edge of the
                          # window, not a threshold policy.
WINDOW_CHARS = 480_000    # second last resort: the same, measured in
                          # characters — for a few long tool results with
                          # the message count still below the ceiling.
COMPACT_RESULT_CHARS = 400 # of a tool result, how much the compactor gets to read
CODE_OUTPUT_CHARS = 4000   # of what bash prints, what may enter the window.
                           # Past this the whole output goes to a file and comes
                           # back as a path — the point of running code is to
                           # keep the data out here, not to move the flood.
TOOL_SUMMARY_CHARS = 220   # of a grown tool's docstring, what rides in every turn
MAX_SPAWN_DEPTH = 2
REVIEW_EVERY = 5                # review often; patterns hide in the gaps
REVIEW_WINDOW = 50              # but always look back further than you review
CORRECTIONS_BEFORE_REVIEW = 2   # or sooner, when the user has had to correct you
SANDBOX_TIMEOUT = 30
DRAFT_FAILURE_LIMIT = 2  # consecutive failed grow_tool drafts before the harness
                         # tells the model to stop retrying the same description
MAX_QUESTIONS_PER_TASK = 3  # steering, not an interview. Past this it decides
                            # for itself and says what it assumed.
PICK_ABOVE = 20            # with this many tools and skills or fewer, load them all.
                           # Past it, picker.py chooses for each task.
PICK_THRESHOLD = 0.4       # a yes. Every tool and skill at or over it is loaded. Tested
                           # on 150 labelled requests it was not tuned on, over 194
                           # skills: the right one loaded 144 times, with a median
                           # of 6 loaded.
LATER_THRESHOLD = 0.3      # at the start of a session, what it is likely to need later
LATER_LIMIT = 10           # is loaded too, at most this many
WORDS_TOOLS = 12           # word matching says yes too easily, so when it decides
WORDS_SKILLS = 6           # only this many of the best are loaded
PICK_CONTEXT_CHARS = 4000  # of the request, and of the recent conversation, what
                           # the picker reads. A tenth of it per description.
FIND_LIMIT = 8             # what one find_tools call may load
TRACES_IN_STATE = 200      # older traces live in the append-only log, not state
SURVEY_CHUNK = 400000      # characters handed to one reader ~= 100k tokens. Small
                           # enough for a 200k window, a rounding error in a 1M
                           # one. Sized so that splitting is the rare case: one
                           # reader that sees everything beats five that don't.

# Every harness-owned failure string starts with this. A tool result either
# begins with FAILED: or it worked — that is the whole outcome contract, and
# it is why traces can record success without parsing anything.
FAILED = "FAILED: "
