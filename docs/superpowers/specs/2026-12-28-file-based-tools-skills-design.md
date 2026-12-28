# File-based tools and skills

**Why:** the next experiment needs real skills (folders) and real tools (Python files).
**Goal:** same agent, same actions. Only where tools and skills are stored changes.

## Must still work
- Every model step still gets the system prompt, the skill list, and the tool list.
- History (traces) still loads from `agent_state.json`.
- Feedback and review can still change tools, skills, prompts, methods, and specialists.
- `create_specialist` and `call_specialist` work as before. The specialist's config (identity,
  tools, skills, description) stays in JSON and is handed to the child agent object.
- Levers keep their names and arguments.

## Layout
| Path | Holds |
|---|---|
| `tools/<name>.py` | built-in tools, one function each, loaded onto the class |
| `settings.py` | caps shared by `agent.py` and `tools/` |
| `registry.py` | reads and writes the tool and skill files |
| `<workspace>/tools/<name>.py` | grown tools; module docstring is the description |
| `<workspace>/tools/builtin/<name>.py` | the agent's own rewrite of a built-in tool |
| `<workspace>/skills/<name>/SKILL.md` | frontmatter `name`, `description` (when to use); body |
| `<workspace>/skills/<name>/tools/*.py` | tools live after `read_skill`, until `new` |
| `agent_state.json` | prompts, method overrides, team, skill use counts, traces |

## Rules
- Files are the truth. The root rereads them before every model step, so hand edits and files
  the agent writes with bash take effect on the next step.
- A child sees only the slice it was handed. Its growth reaches disk when the root absorbs it.
  It still never replaces a tool the root already has.
- Each tool file runs in its own namespace, so imports and helpers work. One broken file does
  not stop the others. A broken file is reported, not hidden.
- A grown tool may not take a built-in's name. An added tool wins over a skill tool of the same name.
- Skill names are slugs, because they become folder names.
- An old state file is backed up to `*.before-files.bak`, then its tools and skills become files.
  A file that already exists is never overwritten by the migration.

## Approaches
1. **Private files in the workspace, built-ins in the repo (picked).** bash already works there.
2. One shared folder in git: simpler, but could publish private business rules.
3. Export files from JSON: two copies that drift.

## Tasks
- [x] 1. Move built-ins to `tools/`, caps to `settings.py`. No behaviour change.
- [x] 2. `registry.py` with tests.
- [x] 3. Wire the agent: refresh, growth, skill tools, sandbox, save, load, migration.
- [x] 4. Specialist, feedback, and review tests.
- [x] 5. Defaults, setup, CFO runner, README, diagrams.
- [x] 6. Migrate the live agent and verify it.
